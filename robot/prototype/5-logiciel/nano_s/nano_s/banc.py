"""On the bench, before Nano is assembled: some motors on one adapter, no emergency stop, no calibration, a Mac or the Raspberry
Pi. `nano-check --banc` says who answers. `nano-bouge` turns them one by one, stops them dead on their way, or drives the base
alone on the floor, without an arm (E11 of the plan)."""

import argparse
import time

from .broches import sur_le_pi
from .commande import COMMANDES
from .config import ACCEL_BASE, AXES, CADENCE, CHAUD, COURANT_ROUES, NOMS, POSES, PROTEGE, ROUES, ROULE, ROULE_PART, SERVOS, VITESSE_ROUE
from .diagnostic import BROUILLE, MOTEURS, PANNES, STS, Defaut, _modele, _protections, _sante, cartes, lisible, presents
from .garde import SansGarde
from .geometrie import vers_roues
from .moteurs import Moteurs, NanoErreur, ouvrir
from .origine import Fichier, calibrer
from .outils import Lire, mettre_sous_tension, proprement, reconnus
from .pilote import PAS_S, ROUE_LIMITE, reglages

TOUS = {**AXES, **ROUES}
DEGRE = 4096 / 360  # encoder steps
COURTS = {"roue_avg": "avant gauche", "roue_avd": "avant droite", "roue_arg": "arrière gauche", "roue_ard": "arrière droite"}
TROP_HAUT = 14.0  # V: the small servos let go there


def chaines(noms: list[str]) -> tuple[list[str], dict[str, dict[str, int]]]:
    """The motors expected, and {port: {name: model number}} of those that answer. Nobody named: the whole arm, or the four
    wheels, as soon as one of them answers."""
    noms_des_ids, trouves = {a.id: n for n, a in TOUS.items()}, {}
    for p in cartes():
        try:
            lien = ouvrir(p, dict.fromkeys(range(1, 12), STS), 0.02)
            if vus := presents(lien, range(1, 12)):
                trouves[p] = {noms_des_ids[i]: modele for i, modele in vus.items()}
            lien.close()
        except NanoErreur:
            raise
        except PANNES:
            continue
    la = {n for vus in trouves.values() for n in vus}
    return noms or [n for axes in MOTEURS.values() if la & axes.keys() for n in axes], trouves


def regarder(noms: list[str], dire=print) -> int:
    """One line per motor, then the count, always last."""
    attendus, trouves = chaines(noms)
    vus, faux = set(), 0
    for port, la in trouves.items():
        b = Moteurs(port, {n: TOUS[n] for n in la}).ouvrir()
        try:
            for n, modele in la.items():
                vus.add(n)
                e = lisible(b._connected_bus, TOUS[n].id) if modele != BROUILLE else None
                if e is None:
                    d = [Defaut(f"{NOMS[n]} répond de travers : deux moteurs portent le numéro {TOUS[n].id} ?", f"n’en laisse qu’un branché, lance nano-ids {n}")]
                else:
                    d = _modele(n, TOUS[n].modele, modele) + _sante(n, e) + _protections(b, n)
                    dire(f"{'✗' if d else '✓'} {NOMS[n]}, numéro {TOUS[n].id} : {e.tension:.1f} V, {e.temperature} °C".replace(".", ",", 1))
                for x in d:
                    dire(f"  {x}")
                faux += len(d)
        finally:
            b.disconnect(disable_torque=False)
    if not trouves:
        dire(Defaut("aucun moteur ne répond", "regarde le 12 V, puis le câble USB de la carte" if cartes() else "aucune carte de servos n’est branchée en USB"))
    for n in (manquent := [n for n in attendus if n not in vus]) if trouves else []:
        dire(Defaut(f"{NOMS[n]} ne répond pas (numéro {TOUS[n].id})", f"le câble qui arrive à lui ; s’il est neuf : nano-ids {n}"))
    if trouves and (autres := [NOMS[n] for n in vus if n not in attendus]):
        dire(f"! aussi branchés : {', '.join(autres)}")
    combien = len(vus & set(attendus))
    dire(f"{combien} moteur{'s' * (combien > 1)} vu{'s' * (combien > 1)} sur {len(attendus) or '?'} attendu{'s' * (len(attendus) != 1)}.")
    return int(bool(faux or not trouves or manquent))


def proteger(b: Moteurs, nom: str) -> None:
    """Both protections back on, whoever took them off."""
    condition, seuil = b.lis("Unloading_Condition", nom), b.lis("Protection_Current", nom)
    b.regler(nom, {"Unloading_Condition": condition | PROTEGE} | ({} if seuil else {"Protection_Current": 511}))


class Essai:
    """The motors that turn together, and the worst their servos have read."""

    def __init__(self, b: Moteurs, noms: list[str], garde, dire):
        self.b, self.noms, self.garde, self.dire = b, noms, garde, dire
        self.volts = self.amperes = 0.0
        self.pic, self.crete = dict.fromkeys(noms, 0), dict.fromkeys(noms, 0.0)  # steps/s, A: the worst of each
        self.etats, self.rates = {}, 0

    def regarder(self) -> None:
        """One reading, which the wheels' guardian takes for a sign of life. Five in a row without an answer: a wire is off."""
        self.garde.battre()
        try:
            self.etats, self.rates = self.b.etats(1), 0
        except PANNES as e:
            self.rates += 1
            if self.rates < 5:
                return
            raise NanoErreur(f"✗ {', '.join(NOMS[n] for n in self.noms)} : plus de réponse ({e}) → son câble, puis le 12 V") from e
        self.amperes = max(self.amperes, sum(abs(self.etats[n].courant) for n in self.noms))
        for n in self.noms:
            e = self.etats[n]
            self.volts = max(self.volts, e.tension)
            self.pic[n], self.crete[n] = max(self.pic[n], abs(e.vitesse)), max(self.crete[n], abs(e.courant))
            if e.alarme:
                raise NanoErreur(str(Defaut(f"{NOMS[n]} signale : {e.alarme}", "coupe le 12 V, cherche ce qui le bloque")))

    def suivre(self, duree: float, fini=lambda e: False) -> bool:
        """Watch them for a while, or until `fini`. The wheels' guardian hears that this program is alive."""
        fin = time.monotonic() + duree
        while time.monotonic() < fin:
            self.regarder()
            if self.etats and fini(self.etats):
                return True
            time.sleep(0.01)
        return False

    def conclure(self, quoi: str) -> None:
        """The worst seen, beside what is allowed: the wheels share COURANT_ROUES, a joint has its own ceiling."""
        permis = AXES[self.noms[0]].ampere if self.noms[0] in AXES else COURANT_ROUES * len(self.noms) / len(ROUES)
        faire = " → n’augmente plus la vitesse" if self.volts >= TROP_HAUT else " → coupe le 12 V, cherche ce qui freine" if self.amperes > permis else ""
        ensemble = " ensemble" * (len(self.noms) > 1)
        self.dire(f"{'✗' if faire else '✓'} {quoi} : {self.volts:.1f} V (moins de {TROP_HAUT:.0f}) et {self.amperes:.1f} A{ensemble} ({permis:.1f} au plus)".replace(".", ",") + faire)


def _axe(t: Essai, j: str, allure: float, degres: float, fois: int, lire: Lire) -> None:
    """To one side, to the other, back: each time stopped dead half way. For motors that are not mounted: it knows nothing of the rest of Nano."""
    b, a = t.b, AXES[j]
    lire(f"{NOMS[j]} : il va tourner de {degres:.0f}° dans chaque sens. Tiens ce qu’il porte sans le freiner, dégage autour, puis Entrée : ")
    b.disable_torque(j, num_retry=2)
    libre = {"Min_Position_Limit": 0, "Max_Position_Limit": 0 if a.multitour else 4095}  # in the middle of the encoder, no stop: nano-calibrer writes the true ones
    b.regler(j, reglages(j, calibrer(a, 0, 1)) | libre | {"Homing_Offset": max(-2047, b.lis_brut(j) - 2048)})
    b.oublier_tours(j)
    ici, k = b.lis("Present_Position", j), a.reduction * DEGRE
    b.ecris("Torque_Limit", j, a.limite), b.ecris("Acceleration", j, 254)
    b.ecris("Goal_Velocity", j, round(allure * a.vitesse * k)), b.ecris("Goal_Position", j, ici)
    b.enable_torque(j, num_retry=2)
    for _ in range(fois):
        for but in (ici + degres * k, ici - degres * k, ici):
            loin = abs(but - b.lis("Present_Position", j)) / k
            b.ecris("Goal_Position", j, round(but))
            t.suivre(loin / (allure * a.vitesse) / 2)
            b.ecris("Goal_Position", j, b.lis("Present_Position", j))  # dead stop: this is what makes the voltage rise
            t.suivre(0.4)
            b.ecris("Goal_Position", j, round(but))
            if not t.suivre(2 * loin / (allure * a.vitesse) + 2, lambda e, but=but: abs(e[j].pas - but) < 2 * k):
                reste = abs(t.b.lis("Present_Position", j) - but) / k
                raise NanoErreur(str(Defaut(f"{NOMS[j]} s’arrête à {reste:.0f}° de son but", "il tient encore : soutiens-le, coupe le 12 V, cherche ce qui le bloque")))
    t.conclure(f"{NOMS[j]}, {degres:.0f}° dans chaque sens, arrêts nets")
    lire("  Il va se relâcher : soutiens ce qu’il porte, puis Entrée : ")
    b.disable_torque(j, num_retry=2)


def _preparer(t: Essai) -> dict[str, int]:
    """The wheels turn at a speed asked, from zero. Returns -1 for those the calibration found mounted the other way round."""
    cal = Fichier().lire()
    for r in t.noms:
        t.b.regler(r, {"Operating_Mode": 1, "Phase": 12, "Max_Torque_Limit": ROUE_LIMITE})
        t.b.ecris("Goal_Velocity", r, 0), t.b.ecris("Acceleration", r, 254), t.b.ecris("Torque_Limit", r, ROUE_LIMITE)
        t.b.enable_torque(r, num_retry=2)
    return {r: -1 if r in cal and cal[r].drive_mode else 1 for r in t.noms}


def _lancer(t: Essai, pas: dict[str, float]) -> None:
    """Steps/s. Turning eats the voltage, and is given it back: blocked, the four of them stay under COURANT_ROUES, 3.8 A."""
    t.b.sync_write("Goal_Velocity", {r: round(v) for r, v in pas.items()}, normalize=False)
    elan = {r: abs(t.etats[r].vitesse) / PAS_S / SERVOS["sts3215"].a_vide * 1000 if r in t.etats else 0 for r in pas}
    t.b.sync_write("Torque_Limit", {r: min(1000, round(ROUE_LIMITE + e)) for r, e in elan.items()}, normalize=False)


def _roues(t: Essai, allure: float, fois: int, lire: Lire) -> None:
    """Three seconds forwards, a dead stop, three backwards."""
    b = t.b
    lire(f"{', '.join(NOMS[r] for r in t.noms)} : roues en l’air, rien autour, puis Entrée : ")
    sens = _preparer(t)
    v = allure * VITESSE_ROUE * PAS_S
    try:
        for _ in range(fois):
            for s in (1, -1):
                fin = time.monotonic() + 3
                while time.monotonic() < fin:
                    _lancer(t, {r: s * ROUES[r].sens * sens[r] * v for r in t.noms})
                    t.regarder()
                b.sync_write("Goal_Velocity", dict.fromkeys(t.noms, 0), normalize=False)
                t.suivre(1)
    finally:
        for r in t.noms:
            b.ecris("Goal_Velocity", r, 0)
        t.garde.dormir()
    if lentes := [NOMS[r] for r in t.noms if t.pic[r] < v / 2]:
        raise NanoErreur(str(Defaut(f"{', '.join(lentes)} : ne tourne pas comme demandé", "cherche ce qui frotte, puis le câble")))
    t.conclure(f"{', '.join(NOMS[r] for r in t.noms)}, dans les deux sens, arrêts nets")
    b.disable_torque(t.noms, num_retry=2)


def duree(s: float) -> str:
    return "{} min {:02}".format(*divmod(round(s), 60))


def conduire(t: Essai, commande, dire=print) -> None:
    """The base alone: three directions, with the pilot's own ramp and its own ceiling. Says what each wheel takes. After ROULE
    seconds on the road, a whole rest: 90 s, then 3 min 30. Somebody may be looking at a wheel: it only starts again once let go."""
    commande.ouvrir()
    dire("\n  Le socle seul : flèches pour avancer, reculer, tourner ; v et b pour glisser. Espace : arrêter. x : finir." if isinstance(commande, COMMANDES["clavier"]) else "\n  Le socle seul, au stick gauche ; A tenu : il glisse de côté. B : arrêter. Back : finir.")
    sens, base, dit, dt, fini = _preparer(t), [0.0, 0.0, 0.0], 0.0, 1 / CADENCE, False
    rampe = [ACCEL_BASE * dt, ACCEL_BASE * dt, 4 * ACCEL_BASE * dt]
    gagne = ROULE_PART / (1 - ROULE_PART)  # s of road earned by a second of rest
    reserve, pause, bloque, vu = ROULE, False, False, time.monotonic()
    try:
        while not fini or any(base):  # it brakes before it leaves
            commande.commandes.clear()
            voulu = commande.lire(POSES["repos"], dt)[1]
            fini = fini or "x" in commande.commandes
            avant, vu = vu, time.monotonic()
            reserve = min(ROULE, reserve + (vu - avant) * (-1 if any(base) else gagne))
            if reserve <= 0 and not pause:
                pause = True
                dire(f"\n  Pause : les roues refroidissent {duree(ROULE / gagne)}. Elles restent sous tension, n’y mets pas les doigts.")
            if pause and reserve >= ROULE:
                pause = False
                dire("\n  Elles peuvent repartir : lâche tout, puis reprends.")
            bloque = pause or (bloque and any(voulu))
            if bloque or fini or " " in commande.commandes:
                voulu = (0.0, 0.0, 0.0)
            base = [b + min(p, max(-p, v - b)) for b, v, p in zip(base, voulu, rampe, strict=True)]
            _lancer(t, {r: w * sens[r] * PAS_S for r, w in vers_roues(*base).items()})
            t.regarder()
            if any(base) and time.monotonic() - dit > 1 and t.etats:
                dit = time.monotonic()
                courants = [abs(t.etats[r].courant) for r in t.noms]
                dire("\r  " + "  ".join(f"{COURTS[r]} {a:.2f} A" for r, a in zip(t.noms, courants, strict=True)).replace(".", ",") + f"   ensemble {sum(courants):.1f} A   {max(e.temperature for e in t.etats.values())} °C".replace(".", ","))
            if pause and not any(base) and time.monotonic() - dit > 10 and t.etats:
                dit = time.monotonic()
                dire(f"\r  encore {duree((ROULE - reserve) / gagne)}   {max(e.temperature for e in t.etats.values())} °C")
            if t.etats and (chaud := max(t.noms, key=lambda r: t.etats[r].temperature)) and t.etats[chaud].temperature >= CHAUD:
                raise NanoErreur(f"✗ {NOMS[chaud]} est à {t.etats[chaud].temperature} °C → laisse les roues refroidir dix minutes")
            time.sleep(dt / 2)
    finally:
        commande.fermer()
        for r in t.noms:
            t.b.ecris("Goal_Velocity", r, 0)
        t.garde.dormir()
    t.suivre(0.3)
    dire("\n  Au plus fort : " + ", ".join(f"{COURTS[r]} {a:.2f} A" for r, a in t.crete.items()).replace(".", ","))
    if (reste := (ROULE - reserve) / gagne) > 1:
        dire(f"  Avant de relancer, laisse les roues refroidir {duree(reste)} : la commande ne s’en souvient pas.")
    t.b.disable_torque(t.noms, num_retry=2)


def bouger(argv: list[str] | None = None, lire: Lire = input) -> None:
    a = argparse.ArgumentParser(description="Fait tourner des moteurs l’un après l’autre, sans calibration : dans un sens, dans l’autre, avec un arrêt net au milieu.")
    a.add_argument("moteurs", nargs="+", metavar="moteur", help="j1 à j7, roue_avg, roue_avd, roue_arg, roue_ard ; « roues » : les quatre ensemble")
    a.add_argument("--allure", type=float, default=0.3, help="part de la vitesse de l’axe ou de la roue, de 0.1 à 0.6 ; 0.3 si tu ne dis rien")
    a.add_argument("--degres", type=float, default=15, help="de chaque côté, 45 au plus ; 15 si tu ne dis rien")
    a.add_argument("--fois", type=int, default=1, help="combien de fois ; une fois dure 8 s pour une roue")
    a.add_argument("--commande", choices=("clavier", "manette"), help="avec « roues » : tu conduis le socle seul, au sol, dans les trois directions ; le courant de chaque roue s’affiche")
    args = a.parse_args(argv)
    with proprement(lambda: "Arrêté. Le dernier axe tient encore : soutiens-le, puis coupe le 12 V."):
        ensemble = "roues" in [m.lower() for m in args.moteurs]
        noms = reconnus([m for m in args.moteurs if m.lower() != "roues"])
        groupes = [[n] for n in noms] + [list(ROUES)] * ensemble
        if not (0.1 <= args.allure <= 0.6 and 1 <= args.degres <= 45):
            raise NanoErreur("✗ de 0.1 à 0.6 pour --allure, de 1 à 45 pour --degres")
        if args.commande and groupes != [list(ROUES)]:
            raise NanoErreur(f"✗ --commande conduit le socle → nano-bouge roues --commande {args.commande}")
        voulus, garde = {n for g in groupes for n in g}, SansGarde()
        if voulus & AXES.keys() & Fichier().lire().keys():
            raise NanoErreur("✗ cet axe est calibré, donc monté : nano-bouge ne voit pas le reste de Nano, la main le toucherait → pour bouger Nano : nano-s")
        if voulus & ROUES.keys() and sur_le_pi():
            garde, *_ = mettre_sous_tension(lire, bras=False)  # there, the wheels sit behind their relay: it closes with the button pressed
        try:
            _, trouves = chaines([])
            if muets := [NOMS[n] for n in TOUS if n in voulus and not any(n in la for la in trouves.values())]:
                raise NanoErreur(str(Defaut(f"{', '.join(muets)} : pas de réponse", "lance nano-check --banc")))
            for g in groupes:
                b = Moteurs(next(p for p, la in trouves.items() if g[0] in la), {n: TOUS[n] for n in g}).ouvrir()
                try:
                    if d := [x for n in g for x in _protections(b, n)]:
                        raise NanoErreur(str(d[0]))
                    t = Essai(b, g, garde, print)
                    if args.commande:
                        conduire(t, COMMANDES[args.commande]())
                    elif g[0] in AXES:
                        _axe(t, g[0], args.allure, args.degres, args.fois, lire)
                    else:
                        _roues(t, args.allure, args.fois, lire)
                finally:
                    b.disconnect(disable_torque=False)
        finally:
            garde.couper()
