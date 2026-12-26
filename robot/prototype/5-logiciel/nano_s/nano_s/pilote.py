"""The driver. One thread, fifty times a second: read the servos, decide, write. Everyone else only leaves an order.

Two states. Running: the arm follows its target, slowly at first. Stopped (`arret` says why): the wheels are at zero, the
arm holds, nothing more is written to it until `reprendre()`, which takes the joints where they are and jumps nowhere.
"""

import math
import threading
import time
import traceback
from collections import deque

import numpy as np

from .config import (
    ACCEL_BASE,
    ALLURE,
    ALLURE_LENTE,
    ARRIVEE,
    AXES,
    BRIDE_MIN,
    CADENCE,
    CHARGE,
    CHARGE_MAX,
    CHAUD,
    COUPLE_REVEIL,
    COURANT_BRAS,
    COURANT_MAX,
    COURANT_REPOS,
    COURANT_ROUES,
    EFFORT,
    ELAN,
    FLECHE,
    FROTTE,
    HEURT,
    JEU_J2,
    LOURD,
    MARGE_SOI,
    NOMS,
    PINCE_TIENT,
    RAMPE,
    RAYON_ROUE,
    RECUL,
    RENDEMENT,
    RETARD_LIBRE,
    RETARD_MAX,
    ROUES,
    ROULE,
    ROULE_PART,
    SERVOS,
    SILENCE,
    TENSION_CHARGE,
    TENSION_LENTE,
    TENSION_MINI,
    TIEDE,
    TRAJET,
)
from .broches import Bouton
from .diagnostic import Defaut, cartes, ouvrir_bus, reconnaitre, tout_examiner, trouver_ports
from .fleche import correction, couples
from .garde import Garde, SansGarde
from .geometrie import jeu, vers_base, vers_roues
from .moteurs import PANNES, Etat, NanoErreur
from .origine import CONNUES, Echelle, Fichier, au_plus_pres, loin

PAS_S = 4096 / math.tau  # encoder steps per radian
LIMITES, LIBRE = (np.array([f(j, a) for j, a in AXES.items()], float) for f in (lambda j, a: a.limite, lambda j, a: RETARD_LIBRE[j]))
FORCE = np.array([SERVOS[a.modele].calage * a.reduction * (RENDEMENT if a.multitour else 1) for a in AXES.values()])  # N·m at the joint, blocked
FROTTEMENTS = FROTTE * FORCE
COUPLES = np.array([a.couple for a in AXES.values()])
BLOCS, STRICTS = (np.array([getattr(a, k) for a in AXES.values()]) for k in ("multitour", "strict"))
PLAFONDS = np.where(STRICTS, LIMITES, 790)  # thousandths, never more, moving or not. The others: under 800, the firmware's overload threshold
A_VIDE = np.array([math.degrees(SERVOS[a.modele].a_vide) / a.reduction for a in AXES.values()])  # °/s at the joint, 12 V, no load
ROUE_LIMITE = int(1000 * COURANT_ROUES / len(ROUES) / SERVOS["sts3215"].courant)  # 351
HUB = 10.0  # s, for the hub to come back once the emergency stop is released, and the arm's adapter with it
VITESSES = np.array([a.vitesse for a in AXES.values()])
MINI, MAXI, AMPERES = (np.array([getattr(a, k) for a in AXES.values()], float) for k in ("mini", "maxi", "ampere"))
ACCEL_ROUES = round(ACCEL_BASE / RAYON_ROUE * PAS_S / 100)  # the wheels brake by themselves at the same rate


def reglages(nom: str, cal) -> dict[str, int]:
    """What the EEPROM of a servo must hold. Written only where it differs."""
    commun = {"Return_Delay_Time": 0, "Homing_Offset": cal.homing_offset, "Max_Torque_Limit": COUPLE_REVEIL}
    if nom in ROUES:
        return {**commun, "Operating_Mode": 1, "Phase": 12, "Max_Torque_Limit": ROUE_LIMITE}
    a = AXES[nom]
    butees = (0, 0) if a.multitour else (max(0, cal.range_min), min(4095, cal.range_max))
    r = {**commun, "Operating_Mode": 0, "Phase": 28 if a.multitour else 12, "Min_Position_Limit": butees[0], "Max_Position_Limit": butees[1]}
    if nom == "j7":  # LeRobot's own guard for a gripper that squeezes: beyond 25 % for 2 s, the servo falls back to 20 %
        r |= {"Overload_Torque": 25, "Protection_Current": 250}
    return r


def charge(volts: float) -> int:
    """% left in the battery, from its voltage at rest."""
    v, pct = zip(*sorted(CHARGE.items()), strict=True)
    return round(float(np.interp(volts, v, pct)))


A_LA_MAIN = "soutiens le S et le bras, enfonce l’arrêt d’urgence. Range le bras dans son pli, main vers le pied du S, puis couche le S vers la droite de Nano, jusqu’en bas. Relance nano-s et réponds 1"
URGENCE = "l’arrêt d’urgence est enfoncé → replie Nano à la main s’il est tombé, relève le bouton, puis reprends"
RELAIS_COLLE = "l’arrêt d’urgence est lu enfoncé, mais les moteurs ont encore du courant : roues coupées, bras tenu → bouton relevé ? Renfonce ses deux fils (GPIO 23, patte 16, et la masse, patte 14), puis reprends. Bouton enfoncé ? Relais collé : une personne tient le bras et le S, l’autre tire F1 vers l’arrière. Il n’y a plus de frein, tout tombe d’un coup. Puis change le relais"
SANS_ROUES = "les roues n’ont plus de courant, le bras marche → replie Nano et relance. Ou soutiens le S et le bras, enfonce l’arrêt d’urgence, Entrée, relève-le, Entrée"


class Pilote:
    """`choisir(poses) -> pose or None`: asks a person which of the two known poses Nano is in, after a power cut. `garde`: holds the wheels'
    relay, closed while the emergency stop was pressed (outils.mettre_sous_tension). Without it, only the arm moves."""

    def __init__(self, ports: dict[str, str] | None = None, fichier: Fichier | None = None, choisir=None, garde: Garde | None = None):
        self.ports, self.fichier, self.choisir = ports, fichier or Fichier(), choisir
        self.verrou = threading.RLock()
        self.bus, self.garde, self.fil = {}, garde or SansGarde(), None
        self.arret = ""  # why Nano has stopped; empty while it runs
        self.alerte = ""  # what holds it back right now
        self.etats: dict[str, Etat] = {}
        self.mesure = np.zeros(7)
        self.base_mesuree = (0.0, 0.0, 0.0)
        self.leve = np.zeros(7)  # degrees added against the bending of Nano
        self.fleche = FLECHE
        self.repos = 0.0  # V, battery at rest; 0 before the first reading
        self.oublies: set[str] = set()  # joints whose turns are in doubt
        self.reserve, self.pause = ROULE, False  # s the wheels may still turn; they are cooling down
        self.faible = False  # the voltage gives way under load

    # ---- opening, resuming, closing
    def connecter(self) -> "Pilote":
        self.cal = self.fichier.lire()
        if manque := [NOMS[m] for m in (*AXES, *ROUES) if m not in self.cal]:
            raise NanoErreur(str(Defaut(f"pas encore calibré : {', '.join(manque)}", "lance nano-calibrer")))
        self.echelles = {j: Echelle(a, self.cal[j]) for j, a in AXES.items()}
        self.bouton = Bouton()
        if not self.garde.battre(b"s"):
            self.garde = SansGarde()
        try:
            if self.bouton.enfonce:
                raise NanoErreur(URGENCE)
            self._ouvrir()
            self._reveiller()
        except BaseException:
            self._fermer_bus()
            self.garde.couper()
            self.bouton.fermer()
            raise
        self._fin = threading.Event()
        self.fil = threading.Thread(target=self._boucle, daemon=True)
        self.fil.start()
        return self

    def reprendre(self) -> None:
        """After a stop: look at every motor again, take the arm where it is, start slowly."""
        with self.verrou:
            if not self.arret:
                return
            tient = self.garde.battre(b"s") and not isinstance(self.garde, SansGarde)
            if self.bouton.enfonce:
                if tient or self.arret == RELAIS_COLLE or any(reconnaitre(p) == "bras" for p in cartes()):
                    raise NanoErreur(self.arret if self.arret == RELAIS_COLLE else URGENCE)
                self.garde = Garde()  # the motors are dead: now, and only now, the wheels' relay may close
                raise NanoErreur("les roues sont prêtes → soutiens toujours le S et le bras, relâche l’arrêt d’urgence, puis reprends")
            if not tient:
                self.garde = SansGarde()
            if not self._repond():
                self._fermer_bus()
                self._ouvrir(HUB)
            self._reveiller()

    def fermer(self) -> None:
        """The wheels stop, the arm keeps holding: letting go is `relacher`'s job, with the arm folded."""
        if self.fil:
            self._fin.set()
            self.fil.join(2)
            if self.bus:
                self._essayer(self._ecrire_roues, 0, 0, 0)
                if not self.arret:
                    self._essayer(self._ecrire_bras, False)
            self.garde.couper()
            self.bouton.fermer()
            self._essayer(self._noter)
            self.fil = None
        self._fermer_bus()

    def relacher(self) -> None:
        with self.verrou:
            self.arret = "Nano a relâché ses moteurs"
            for b in self.bus.values():
                b.disable_torque(num_retry=2)

    def __enter__(self) -> "Pilote":
        return self.connecter()

    def __exit__(self, *_) -> None:
        self.fermer()

    def _ouvrir(self, patience: float = 2.0) -> None:
        roues, fin = not isinstance(self.garde, SansGarde), time.monotonic() + patience
        while True:
            try:
                ports = self.ports or trouver_ports(roues)
                self.bus = ouvrir_bus({nom: p for nom, p in ports.items() if roues or nom == "bras"})
                if graves := [str(d) for d in tout_examiner(self.bus) if d.grave]:
                    raise NanoErreur("\n".join(graves))
                return
            except NanoErreur:
                self._fermer_bus()
                if time.monotonic() > fin:
                    self.garde.couper()
                    raise
                time.sleep(0.2)

    def _fermer_bus(self) -> None:
        for b in self.bus.values():
            if b.is_connected:
                self._essayer(b.disconnect, disable_torque=False)
        self.bus = {}

    def _repond(self) -> bool:
        try:
            return len(self.bus) == 1 + (not isinstance(self.garde, SansGarde)) and all(b.etats(2) for b in self.bus.values())
        except PANNES:
            return False

    @staticmethod
    def _essayer(f, *a, **k):
        try:
            return f(*a, **k)
        except PANNES:
            return None

    def _reveiller(self) -> None:
        """Settings, turns, then torque, joint by joint, each one asked to stay exactly where it is."""
        bras, roues = self.bus["bras"], self.bus.get("roues")
        presents = [*AXES, *(ROUES if roues else ())]
        for nom in presents:
            b = bras if nom in AXES else roues
            voulu = reglages(nom, self.cal[nom])
            faux = b.ecarts(nom, voulu)
            if nom in AXES and "Homing_Offset" in faux:
                raise NanoErreur(str(Defaut(f"{NOMS[nom]} n’a plus sa calibration : moteur changé ?", f"lance nano-calibrer {nom}")))
            if faux and nom in AXES and b.lis("Torque_Enable", nom):  # writing them would let go of the arm
                raise NanoErreur(str(Defaut(f"{NOMS[nom]} porte le bras avec d’anciens réglages", "soutiens le S et le bras, enfonce l’arrêt d’urgence, relance nano-s")))
            b.regler(nom, faux)
        self.tours = self._retrouver_tours()
        for j, a in AXES.items():
            tient = bras.lis("Torque_Enable", j)  # still holding: the computer restarted, not the servo
            if not tient and not a.multitour:
                bras.oublier_tours(j)
            bras.ecris("Goal_Velocity", j, round(math.radians(1.2 * a.vitesse * a.reduction) * PAS_S))  # whatever is asked, no faster
            bras.ecris("Acceleration", j, 254)
            bras.ecris("Torque_Limit", j, a.limite)  # blocked at full torque, J1 to J3 would give 81 N·m and break the S
            if bras.lis("Torque_Limit", j) != a.limite:
                raise NanoErreur(str(Defaut(f"{NOMS[j]} n’a pas pris sa limite de couple", "coupe et remets le courant ; si cela revient, change ce moteur")))
            ici = bras.lis("Present_Position", j)
            if not tient or (j != "j7" and abs(bras.lis("Goal_Position", j) - ici) > abs(self.echelles[j].k) * 3):
                bras.ecris("Goal_Position", j, ici)
            bras.enable_torque(j, num_retry=2)
        if roues:
            for r in ROUES:
                roues.ecris("Goal_Velocity", r, 0)
                roues.ecris("Acceleration", r, ACCEL_ROUES)
            roues.enable_torque(num_retry=2)
        self.accels = {n: (bras if n in AXES else roues).lis("Acceleration", n) for n in presents}
        self.amperes, self.bride = np.zeros(7), np.ones(7)  # A of each joint, over 0.3 s; share of its torque it is left
        ordre = np.array([e.degres(bras.lis("Goal_Position", j)) + self._ajout(j) for j, e in self.echelles.items()])
        self.consigne, self.base, self.leve, self.appui = ordre, np.zeros(3), np.zeros(7), np.zeros(7)
        for _ in range(4):  # the pose whose lifted angles are the ones the servos hold now: nothing moves
            self.leve = self._lever(self.consigne)
            self.consigne = ordre - self.leve
        self._mesurer()
        self.cible = self.consigne.copy()
        self.vitesse, self.allure, self.base_cible, self.base_demandee = np.zeros(7), np.zeros(2), np.zeros(3), np.zeros(3)
        self.lent, self.libre, self.rates, self.retard, self.vu = True, False, 0, np.zeros(7), 0.0
        self.serre = 0.0  # s, the gripper against something
        self.lance, self.heurt = np.zeros(7, bool), np.zeros(7)  # moving; s of being held back
        self.dernier = 0.0
        self.pire, self.pire_effort = np.zeros(7), np.zeros(7)  # the worst seen on a path, °, N·m
        self.trace = deque([self.consigne], maxlen=round(RECUL * CADENCE))
        self.but_j2, self.calme, self.recul = self.cible[1], 0.0, False  # last order, for how long, given backwards
        self.lisse = np.array([(e.temperature, e.tension) for e in self.etats.values()], float)
        self.courant = self.courant_bras = 0.0
        self.repos = self.repos or self.lisse[:, 1].max()
        self.sursis = self.lisse[: len(AXES), 0].max() >= CHAUD  # too hot already: just enough speed to fold
        self.oublies = set()
        try:
            self._noter()
        except NanoErreur:  # card full: Nano may still move, and fold, if its turns are already written
            if self.fichier.etat().get("tours") != self.tours:
                raise
        self._note, self._ecrit = self.mesure.copy(), time.monotonic()
        self.arret = self.alerte = ""

    def _noter(self) -> bool:
        self.fichier.noter({j: t for j, t in self.tours.items() if j not in self.oublies}, self.pose)
        return True

    def _retrouver_tours(self) -> dict[str, int]:
        """Turns written down, and a torque limit that is no longer the one of a waking servo: this says the servo has not lost its power since, so its turns are still right."""
        bras, connu = self.bus["bras"], self.fichier.etat()
        ici = {j: e.degres(bras.lis("Present_Position", j)) for j, e in self.echelles.items()}
        surs = {j for j, a in AXES.items() if a.multitour and j in connu.get("tours", {}) and bras.lis("Torque_Limit", j) != COUPLE_REVEIL}
        tours = {j: connu["tours"][j] if j in surs else 0 for j, a in AXES.items() if a.multitour}
        if len(surs) == len(tours):
            return tours
        lus = {j: ici[j] + tours.get(j, 0) * 360 / AXES[j].reduction for j in AXES}
        pose = self.choisir([au_plus_pres(nom, lus, surs) for nom in CONNUES]) if self.choisir else None
        if pose is None:
            raise NanoErreur(str(Defaut("Nano a perdu le courant : il ne sait plus à quel tour est chaque axe du S", A_LA_MAIN if self.choisir else "lance nano-s et dis-lui dans quelle pose il est")))
        if faux := loin(pose):
            raise NanoErreur(str(Defaut(f"Nano n’est pas dans cette pose : {faux}", A_LA_MAIN)))
        return {j: round((pose[j] - ici[j]) * AXES[j].reduction / 360) for j in tours}

    # ---- orders
    @property
    def pose(self) -> dict[str, float]:
        return dict(zip(AXES, map(float, self.mesure), strict=True))

    def viser(self, angles: dict[str, float] | None = None, base: tuple[float, float, float] | None = None) -> None:
        """Leave an order: joint angles in degrees, base speed in m/s, m/s, rad/s. To be repeated: it is stale after half a
        second. J1 is not taken: tilting the S is for `suivre`, along a path checked beforehand."""
        with self.verrou:
            if self.arret:
                raise NanoErreur(self.arret)
            if not np.isfinite([*(angles or {}).values(), *(base or ())]).all():
                raise ValueError("ordre refusé : une valeur n’est pas un nombre")
            cible = self.cible.copy()
            for i, j in enumerate(AXES):
                if j != "j1" and j in (angles or {}):
                    cible[i] = min(MAXI[i], max(MINI[i], float(angles[j])))
            self.cible, self.libre, self.vu = cible, False, time.monotonic()
            if base is not None:
                self.base_demandee = np.array(base, float)

    def suivre(self, trajet: list[dict[str, float]]) -> None:
        """Go through poses checked on the exact solids, slowly, and wait. Interrupted: Nano stays where it is."""
        try:
            for point in trajet:
                with self.verrou:
                    if self.arret:
                        raise NanoErreur(self.arret)
                    self.cible, self.libre, self.lent, self.vu = np.array([point[j] for j in AXES], float), True, False, math.inf
                while not self.arret and abs(self.consigne - self.cible).max() > 0.01:
                    time.sleep(0.02)
                fin = time.monotonic() + 5
                while not self.arret and (reste := abs(self.mesure - self.cible)[:6]).max() > ARRIVEE:  # no jaw: it may hold something
                    if time.monotonic() > fin:
                        j = list(AXES)[int(reste.argmax())]
                        raise NanoErreur(str(Defaut(f"{NOMS[j]} s’arrête à {reste.max():.0f}° de sa place : je ne vais pas plus loin", "dégage le bras, puis recommence")))
                    time.sleep(0.02)
                if self.arret:
                    raise NanoErreur(self.arret)
        finally:
            with self.verrou:
                self.cible, self.libre, self.vu = self.consigne.copy(), False, 0.0

    # ---- the loop
    def _boucle(self) -> None:
        horloge = time.monotonic()
        while not self._fin.is_set():
            with self.verrou:
                if not self.arret and not self.garde.battre():
                    self._arreter("la garde des roues s’est arrêtée → reprends")
                try:
                    self._tour(1 / CADENCE)
                except Exception as e:  # a bug, whatever it is: the loop must go on, and say it
                    traceback.print_exc()
                    self._arreter(f"erreur du programme ({e!r}) → reprends ; si cela revient, envoie les lignes au-dessus")
            horloge = max(horloge + 1 / CADENCE, time.monotonic() - 1 / CADENCE)
            time.sleep(max(0.0, horloge - time.monotonic()))

    def _mesurer(self) -> None:
        etats = self.bus["bras"].etats(1)
        if "roues" in self.bus:
            etats |= self.bus["roues"].etats(1)
        self.etats = etats
        self.mesure = np.array([e.degres(self.etats[j].pas) + self._ajout(j) for j, e in self.echelles.items()]) - self.leve
        self.base_mesuree = vers_base({r: etats[r].vitesse * self._sens(r) / PAS_S if r in etats else 0.0 for r in ROUES})

    def _ajout(self, j: str) -> float:
        """Degrees of the turns the servo has forgotten."""
        return self.tours.get(j, 0) * 360 / AXES[j].reduction

    def _lever(self, pose: np.ndarray) -> np.ndarray:
        return np.array(list(correction(dict(zip(AXES, pose, strict=True)), self.fleche).values()))

    def _sens(self, r: str) -> int:
        return -1 if self.cal[r].drive_mode else 1

    def _tour(self, dt: float) -> None:
        if self.bouton.enfonce:
            return self._urgence()
        if not self.bus:  # a failed `reprendre` closed the ports
            return
        avant = self.mesure + self.leve
        try:
            self._mesurer()
            self.rates = 0
        except PANNES:
            self.rates += 1
            if self.rates == 3 and not self.arret:
                self._arreter("les moteurs ne répondent plus", tenir=False)
                if "roues" in self.bus and not self._essayer(self.bus["roues"].etats, 1):
                    self.garde.couper()  # nobody can tell the wheels to stop any more
                self.arret = self._qui_manque()  # takes a second or two: only once the wheels are stopped
            return
        if self.arret:
            return self._essayer(self._ecrire_roues, 0, 0, 0)
        sautes = [j for j, d in zip(AXES, abs(self.mesure + self.leve - avant), strict=True) if d > 20]  # within one turn of the loop
        perdus = [n for n, e in self.etats.items() if e.accel != self.accels[n]]
        if sautes or perdus:
            self.oublies |= {*sautes, *perdus}
            su = self._essayer(self._noter)
            for j in set(perdus) & AXES.keys():  # it restarted, and holds nothing: held where it is, at full torque if its lost turns are written down
                ici = self._essayer(self.bus["bras"].lis, "Present_Position", j)  # read twice more: a servo that wakes up may not have counted yet, and would run to a wrong place
                self._essayer(self.bus["bras"].ecris, "Goal_Position", j, self.etats[j].pas if ici is None else ici)
                self._essayer(self.bus["bras"].ecris, "Torque_Limit", j, AXES[j].limite if su else COUPLE_REVEIL)
            if perdus:
                return self._arreter(f"{NOMS[perdus[0]]} a perdu le courant un instant → renfonce sa prise, puis reprends", tenir=False)
            return self._arreter(f"{NOMS[sautes[0]]} : sa position a sauté d’un coup, il tient toujours → soutiens le bras, lance nano-check", tenir=False)
        self._surveiller(dt)
        if not self.arret:
            try:
                self._avancer(dt)
            except PANNES:
                pass  # the next reading will tell whether the bus is gone
            self.alerte = self._alerte  # whole: others read it at any time
        if abs(self.mesure - self._note).max() > 2 and time.monotonic() - self._ecrit > 2:  # spares the SD card
            self._note, self._ecrit = self.mesure.copy(), time.monotonic()
            self._essayer(self._noter)  # card full: the turns are already in, the pose only helps to guess

    def _urgence(self) -> None:
        """The button cuts the power by itself. When motors still answer after half a second, a wire is off or the relay is
        stuck, and nothing here can tell which: the wheels lose their power, the arm is held. Only the button lets it go."""
        if self.arret not in (URGENCE, RELAIS_COLLE):
            self._essayer(self._ecrire_roues, 0, 0, 0)
            self.garde.dormir()
            self.arret, self.alerte, self._presse = URGENCE, "", time.monotonic()
        elif self.arret == URGENCE and self.bus and time.monotonic() - self._presse > 0.5:
            if any(self._essayer(b.etats, 1) for b in self.bus.values()):
                self._essayer(self._mesurer)
                self._arreter(RELAIS_COLLE, tenir=all(self.etats[j].accel == self.accels[j] for j in AXES))
                self.garde.couper()
            self._fermer_bus()

    def _surveiller(self, dt: float) -> None:
        self._alerte = ""
        # In the way: far behind its order for half a second, or a little behind and not moving at all for a quarter.
        ecart = abs(self.consigne - self.mesure)
        tourne = np.array([abs(self.etats[j].vitesse / e.k) for j, e in self.echelles.items()])
        cale = (ecart > 2.5) & (abs(self.vitesse) > 2) & (tourne < 0.2 * abs(self.vitesse))
        self.retard = np.where(ecart > RETARD_MAX, self.retard + dt, np.where(cale, self.retard + 2 * dt, 0))
        self.retard[6] = 0  # the gripper is meant to be stopped by what it holds
        if self.libre:
            self._heurt(ecart, tourne, dt)
            if self.arret:
                return
        if self.retard.max() > 0.5:
            j = list(AXES)[int(self.retard.argmax())]
            return self._arreter(f"{NOMS[j]} n’arrive plus à suivre → regarde ce qui le bloque ou allège la main, puis reprends")
        for nom, e in self.etats.items():
            if e.alarmes & ~32 or (e.alarmes and nom != "j7"):
                return self._arreter(f"{NOMS[nom]} signale : {e.alarme} → soutiens le bras, lance nano-check")
        lu = np.array([(e.temperature, e.tension) for e in self.etats.values()], float)
        self.lisse = self.lisse + (lu - self.lisse) * dt  # over a second: a lone reading may be wrong
        noms, v = list(self.etats), self.lisse[:, 1].min()  # the arm first, then the wheels
        t, t_roues = self.lisse[: len(AXES), 0].max(), self.lisse[len(AXES) :, 0].max(initial=0)
        chaud = f"{NOMS[noms[self.lisse[: len(AXES), 0].argmax()]]} est à {t:.0f} °C"
        if t >= CHAUD and not self.sursis:
            return self._arreter(f"{chaud} → pose ce que Nano tient, reprends et replie-le : il ira au pas, puis laisse-le refroidir")
        self.sursis = self.sursis and t > TIEDE
        lus = np.array([abs(e.courant) for e in self.etats.values()])
        self.amperes += (lus[:7] - self.amperes) * dt / 0.3
        self.courant += (lus.sum() - self.courant) * dt / 0.3
        self.courant_bras = self.amperes.sum()
        # Too much current in a joint: less torque, never none, or the arm would fall. It gets it back in two seconds.
        self.bride = np.clip(self.bride + dt * np.clip(3 * (1 - self.amperes / AMPERES), -3, 0.5), BRIDE_MIN, 1)
        if self.courant < COURANT_REPOS:
            self.repos += (max(e.tension for e in self.etats.values()) - self.repos) * dt / 2
        part = float(np.clip((CHAUD - t) / (CHAUD - TIEDE), 0.2, 1))
        if part < 1:
            self._alerte = f"{chaud} : Nano ralentit"
        if self.repos < TENSION_LENTE:
            part = min(part, 0.5)
            self._alerte = f"batterie à {charge(self.repos)} % : " + ("replie Nano et mets-le en charge" if self.repos < TENSION_CHARGE else "Nano va deux fois moins vite")
        self.plafond, self.base_cible = ALLURE * part, self.base_demandee * part
        self.reserve = min(ROULE, self.reserve + dt * (-1 if self.base.any() else ROULE_PART / (1 - ROULE_PART)))
        self.pause = t_roues >= CHAUD or self.reserve <= 0 or (self.pause and (t_roues > TIEDE or self.reserve < ROULE / 6))
        if self.pause:
            self.base_cible = np.zeros(3)
            reste = (ROULE / 6 - self.reserve) * (1 - ROULE_PART) / ROULE_PART
            fin = f"à {TIEDE} °C, elles sont à {t_roues:.0f}" if t_roues > TIEDE else f"dans {max(1, reste):.0f} s"
            self._alerte = f"les roues se reposent, elles repartent {fin} : le bras, lui, peut bouger"
        if "roues" not in self.bus:
            self.base_cible = np.zeros(3)
            self._alerte = SANS_ROUES
        if self.courant_bras > COURANT_BRAS:
            self.base_cible = np.zeros(3)
            self._alerte = f"le bras force ({self.courant_bras:.0f} A) : les roues attendent"
        self.faible = v < TENSION_MINI + 0.3 * self.faible  # the voltage rises as soon as it stops forcing: no to and fro
        if self.faible or self.courant > COURANT_MAX:
            self.plafond, self.base_cible = min(self.plafond, ALLURE_LENTE), np.zeros(3)
            seul = f" à {NOMS[noms[self.lisse[:, 1].argmin()]]}" if np.median(self.lisse[:, 1]) - v > 0.5 else ""  # its plug, not the battery
            quoi = f"{v:.1f} V{seul}" if self.faible else f"{self.courant:.0f} A"
            self._alerte = f"{quoi} : Nano force, ses roues s’arrêtent. Soulage le bras, regarde ce qui le bloque".replace(".", ",", 1)
            if self.faible and not seul and self.repos < TENSION_LENTE:
                self._alerte = "batterie vide : replie Nano tout de suite, puis mets-le en charge"

    def _heurt(self, ecart: np.ndarray, tourne: np.ndarray, dt: float) -> None:
        """On a checked path nothing pushes back: the least hindrance may be somebody. The arm returns to where it was just
        before, which also takes the weight of the S off what stopped it."""
        va, t = abs(self.vitesse) > 2, time.monotonic()
        if t - self.dernier > 0.06:  # the computer was late: the servos had reached their order and stopped there
            self.lance, self.heurt = np.zeros(7, bool), np.zeros(7)
        self.dernier = t
        self.lance = va & (self.lance | (tourne > 0.8 * abs(self.vitesse)))
        sens, volts = np.sign(self.vitesse), self.lisse[:7, 1] / 12
        fourni = np.array([(self.etats[j].charge * v - self.etats[j].vitesse / PAS_S / SERVOS[a.modele].a_vide) * np.sign(self.echelles[j].k) for (j, a), v in zip(AXES.items(), volts, strict=True)]) * FORCE
        effort = np.where(self.lance, (fourni + self._poids()) * sens - FROTTEMENTS, 0)  # what neither the weight nor the friction explains
        cale = self.lance & (tourne < 0.5 * abs(self.vitesse)) & (ecart > 0.4 * LIBRE * max(1, 2 * ALLURE))  # slow because held back, not because it is already there
        effort[1:], cale[1:] = 0, False  # J1 lifts the S. The others are given too little to crush: their lag is enough
        self.heurt = np.where((ecart > LIBRE * max(1, 2 * ALLURE)) | (effort > EFFORT) | cale, self.heurt + dt, 0)
        self.pire = np.maximum(self.pire, ecart)
        self.pire_effort = np.maximum(self.pire_effort, effort)
        if self.heurt[:6].max() > HEURT:
            i = int(self.heurt[:6].argmax())
            j = list(AXES)[i]
            tige = "sa tige de 4 mm est-elle encore dans son trou ? Sinon " if i < 2 and abs(self.mesure[i]) < 3 else ""
            self._arreter(f"{NOMS[j]} a buté sur quelque chose ({ecart[i]:.1f}° de retard, {effort[i]:.0f} N·m de trop) → {tige}dégage-le, puis reprends".replace(".", ",", 1), recul=True)

    def _poids(self, pose: np.ndarray | None = None, charge: float = 0.0) -> np.ndarray:
        """N·m that the weight puts on each joint, at the order unless said otherwise. `charge`: kg held."""
        return np.array([*couples(dict(zip(AXES, self.consigne if pose is None else pose, strict=True)), charge).values(), 0, 0])

    def _possible(self, reste: np.ndarray) -> np.ndarray:
        """°/s that a strict joint may reach on its way: turning eats the same voltage as the torque, and both together stay under
        the ceiling. The heavier the lift, the slower. The gripper closed on something: counted as 500 g."""
        poids = self._poids(charge=CHARGE_MAX if self.serre > 0.5 else 0.0)
        contre = np.maximum(0, -poids * np.sign(reste)) + FROTTEMENTS
        libre = LIMITES * self.bride / 1000 * self.lisse[:7, 1] / 12 - 1.1 * contre / FORCE
        return np.where(STRICTS, np.maximum(libre * A_VIDE, 1), VITESSES)

    def _trajet(self) -> np.ndarray:
        """Thousandths of its torque each joint needs on the path, a quarter more. An object left in the hand weighs on J3 to J5:
        they keep the floor of `bride`. J1 and J2 have none: they are the ones that can crush."""
        poids = self._poids()
        aide = poids * self.vitesse > 0  # going down, the weight does the work and the motor holds back
        utile = np.where(aide, np.maximum(abs(poids), FROTTEMENTS), abs(poids) + FROTTEMENTS)
        utile = np.maximum(TRAJET * utile, utile + ELAN) / FORCE
        utile *= 12 / np.clip(self.lisse[:7, 1], 9, 13)  # a share of the battery's voltage, not of 12 V
        return np.where(np.arange(7) < 2, utile, np.maximum(utile, BRIDE_MIN * LIMITES / 1000)) * 1000

    def _avancer(self, dt: float) -> None:
        muet = time.monotonic() - self.vu > SILENCE
        if muet:  # nobody speaks any more: stop where we are
            self.cible, self.base_demandee, self.base_cible = self.consigne.copy(), np.zeros(3), np.zeros(3)
        allure = min(self.plafond, ALLURE_LENTE) if self.lent else self.plafond
        if self.libre and self.consigne[3] > -90 and abs(self.cible[0] - self.consigne[0]) > 0.01:
            allure = min(allure, 0.5)  # J1 with the arm out: what S1 stands (02-structure)
        cible = self.cible.copy()
        cible[1] += self._rattraper(dt)
        suite, vitesse = self.consigne.copy(), np.zeros(7)
        rapides = np.minimum(VITESSES, self._possible(cible - self.consigne) / allure)
        # On a checked path all joints arrive together. Otherwise the gripper goes at its own pace.
        for g, s in enumerate([slice(0, 7)] if self.libre else [slice(0, 6), slice(6, 7)]):
            reste = cible[s] - self.consigne[s]
            duree = (abs(reste) / rapides[s]).max()  # s at top speed
            if duree < 1e-4:
                suite[s], self.allure[g] = cible[s], 0
                continue
            self.allure[g] = min(allure, self.allure[g] + dt / RAMPE, math.sqrt(1.5 * duree / RAMPE), duree / dt)  # brakes at 3/4 of what the ramp allows: no overshoot
            bride = VITESSES[s] * dt / RAMPE
            vitesse[s] = self.vitesse[s] + np.clip(reste / duree * self.allure[g] - self.vitesse[s], -bride, bride)
            suite[s] = self.consigne[s] + vitesse[s] * dt
        if not self.libre and (suite != self.consigne).any():
            place, (qui, contre) = jeu(dict(zip(AXES, suite, strict=True)))
            if place < MARGE_SOI and place < jeu(dict(zip(AXES, self.consigne, strict=True)))[0]:
                self._alerte = f"{qui.replace('_', '-')} trop près de {contre} : Nano n’avance plus par là"
                suite, vitesse, self.allure = self.consigne.copy(), np.zeros(7), np.zeros(2)
            porte = LOURD * abs(self._poids(suite, CHARGE_MAX))
            trop = BLOCS & (porte > COUPLES) & (porte > LOURD * abs(self._poids(charge=CHARGE_MAX)) + 1e-6)
            if trop.any():
                i = int(trop.argmax())
                self._alerte = f"le bras va trop loin : avec 500 g, {NOMS[list(AXES)[i]]} porterait plus de {COUPLES[i]:.0f} N·m. Plie le coude, Nano n’avance plus par là"
                suite, vitesse, self.allure = self.consigne.copy(), np.zeros(7), np.zeros(2)
        if self.lent and not self.libre and not muet and abs(self.cible - suite).max() < 2:
            self.lent = False
        self.trace.append(self.consigne)
        self.consigne, self.vitesse = suite, vitesse
        self.leve = self._lever(suite)
        # A servo without load feedback stops short of its order by up to 2°, more when loaded: add what is missing, at rest only.
        manque = suite - self.mesure
        manque[(abs(manque) < 0.15) | (abs(vitesse) > 2) | (abs(manque) > RETARD_MAX)] = 0
        manque[6] = 0
        borne = 5 if self.libre else 2  # driven by hand, someone may be holding the arm back: let go, it must not leap
        self.appui = np.clip(self.appui + np.clip(manque, -2, 2) * dt / 0.5, -borne, borne)
        self.serre = self.serre + dt if self.mesure[6] - suite[6] > 3 else 0.0
        self._ecrire_bras()
        bride = np.array([ACCEL_BASE, ACCEL_BASE, 4 * ACCEL_BASE]) * dt
        self.base = self.base + np.clip(self.base_cible - self.base, -bride, bride)
        self._ecrire_roues(*self.base)

    def _rattraper(self, dt: float) -> float:
        """J2 has play and no weight to take it up. After a move backwards, once the order rests, go a little too far and
        come back: every move ends forwards, on the same side of the teeth."""
        but, avant, self.but_j2 = self.cible[1], self.but_j2, self.cible[1]
        if self.libre or abs(but - avant) > 0.01:
            self.recul, self.calme = but < avant, 0.0
            return 0.0
        self.calme += dt
        if self.recul and self.consigne[1] <= but - JEU_J2 + 0.05:
            self.recul = False
        return -JEU_J2 if self.recul and self.calme > 0.4 else 0.0

    def _ecrire_bras(self, lance: bool = True) -> None:
        ordre = np.clip(self.consigne + self.leve + self.appui, MINI, MAXI)
        pas = {j: e.pas(ordre[i] - self._ajout(j)) for i, (j, e) in enumerate(self.echelles.items())}
        self.bus["bras"].sync_write("Goal_Position", pas, normalize=False)
        # The servo's "torque limit" caps its voltage, and turning eats voltage too: give back what the measured speed eats,
        # so that the torque alone is limited. Blocked, a joint loses its speed, and the extra with it, within two turns of
        # this loop. A strict joint has no such extra above its ceiling: for those two turns it would break its part.
        elan = {j: lance * abs(self.etats[j].vitesse) / PAS_S / SERVOS[a.modele].a_vide * 1000 for j, a in AXES.items()}
        permis = np.minimum(LIMITES * self.bride, self._trajet() if self.libre else 1000)
        limites = {j: min(int(PLAFONDS[i]), round(permis[i] + elan[j])) for i, j in enumerate(AXES)}
        if self.serre > 0.5:
            limites["j7"] = PINCE_TIENT
        self.bus["bras"].sync_write("Torque_Limit", limites, normalize=False)

    def _ecrire_roues(self, vx: float, vy: float, wz: float) -> None:
        if "roues" not in self.bus:
            return
        w = vers_roues(vx, vy, wz)
        self.bus["roues"].sync_write("Goal_Velocity", {r: round(v * self._sens(r) * PAS_S) for r, v in w.items()}, normalize=False)
        # Same as for the arm: turning eats voltage, and is given it back. Blocked, the four of them stay under COURANT_ROUES.
        elan = {r: abs(self.etats[r].vitesse) / PAS_S / SERVOS[ROUES[r].modele].a_vide * 1000 if r in self.etats else 0 for r in ROUES}
        self.bus["roues"].sync_write("Torque_Limit", {r: min(1000, round(ROUE_LIMITE + e)) for r, e in elan.items()}, normalize=False)

    def _arreter(self, raison: str, tenir: bool = True, recul: bool = False) -> None:
        """`tenir`: ask the joints to stay where they are now, so that they stop pushing. Not when their count is in doubt.
        `recul`: where they were a moment ago instead."""
        self.arret = raison
        self._essayer(self._ecrire_roues, 0, 0, 0)
        self.garde.dormir()
        if tenir:
            serre = self.consigne[6]
            self.appui[self.retard > 0] = 0  # what was blocked is no longer pushed
            self.consigne = self.trace[0].copy() if recul else self.mesure.copy()
            self.vitesse = np.zeros(7)
            self.consigne[6] = serre  # what the hand holds stays held
            self._essayer(self._ecrire_bras, False)  # nothing is written any more after this: no extra left for a speed that is gone

    def _qui_manque(self) -> str:
        defauts = [d for d in tout_examiner(self.bus) if d.grave]
        return "\n".join(map(str, defauts)) or "le bus a sauté un instant → reprends"
