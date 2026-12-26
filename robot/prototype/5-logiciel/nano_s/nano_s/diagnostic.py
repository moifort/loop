"""What is wrong with Nano, one line per fault: what is seen, then what to do about it."""

import re
import subprocess
import time
from dataclasses import dataclass

import rustypot

from .broches import dev
from .config import AXES, COURANT_LU, NOMS, PROTEGE, ROUES, SERVOS, TENSION_MINI, TIEDE
from .moteurs import DEBIT, PANNES, Etat, Moteurs, NanoErreur, lire_bloc, ouvrir, signe

MOTEURS = {"bras": AXES, "roues": ROUES}
VIDE = "soutiens le S et le bras, enfonce l’arrêt d’urgence, replie Nano à la main, mets-le en charge"
MUETS = "arrêt d’urgence relevé ? Alors regarde le gros fusible près de la batterie (F1), puis le relais"
# Motors that fall silent together share a fuse or a wire (05-electricite/v2/schema): the arm's board sits at the top of the
# S, J2 then J1 hang on one of its sockets, J3 to J7 on the other.
ENSEMBLE = {
    ("j1", "j2"): "la voie 1 du porte-fusibles, puis le fil blanc qui va de la carte du bras à J2",
    ("j1",): "les trois bornes à levier de J1, puis sa prise",
    ("j3", "j4", "j5", "j6", "j7"): "la prise de J3 à J7 sur la carte du bras, en haut du S",
    ("j4", "j5", "j6", "j7"): "le manchon du fil blanc de J3",
    ("j5", "j6", "j7"): "le fusible de l’avant-bras, puis la prise de J5",
    ("j6", "j7"): "le câble entre J5 et J6, ses deux prises",
    ("j7",): "le câble entre J6 et J7, ses deux prises",
    tuple(AXES): "en haut du S, le fil noir et les deux prises de la carte du bras",
    ("roue_avg", "roue_avd"): "la prise de la roue avant droite sur la carte des roues",
    ("roue_avg",): "le câble entre les deux roues avant",
    ("roue_arg", "roue_ard"): "la prise de la roue arrière droite sur la carte des roues",
    ("roue_arg",): "le câble entre les deux roues arrière",
    tuple(ROUES): "la voie 3 du porte-fusibles, puis le petit relais",
}
STS = rustypot.find_model("sts3215")[1]
V_MAX = max(s.v_max for s in SERVOS.values()) + 0.4  # the sheets say 12.6 V; the reading is good to 0.1 V


@dataclass(frozen=True)
class Defaut:
    quoi: str
    faire: str
    grave: bool = True  # False: worth knowing, Nano still moves

    def __str__(self) -> str:
        return f"{'✗' if self.grave else '!'} {self.quoi} → {self.faire}"


def ports_usb() -> list[str]:
    """Every USB serial adapter plugged in, once, by its telling name when the system gives one."""
    vus = {}
    for motif in ("serial/by-id/*", "ttyACM*", "ttyUSB*", "cu.usb*"):
        for p in sorted(dev().glob(motif)):
            vus.setdefault(p.resolve(), str(p))
    return list(vus.values())


def cartes() -> list[str]:
    """Those that may lead to servos: all but the LiDAR's, a CP2102."""
    return [p for p in ports_usb() if "CP210" not in p]


BROUILLE = -1


def presents(lien, ids, essais: int = 2) -> dict[int, int]:
    """{id: model number} of the servos that answer, BROUILLE for those whose answer is garbage: two servos talking at
    once, or a bad wire. rustypot's own `scan` cannot tell, and needs a rate, which a virtual port has not."""
    vus = {}
    for i in ids:
        try:
            vus[i] = signe(*lire_bloc(lien, [i], 3, 2, essais)[0])
        except PANNES as e:
            if "Checksum" in str(e) or "Parsing" in str(e):
                vus[i] = BROUILLE
            elif "timed out" not in str(e):
                raise  # the port itself is gone
    return vus


def lisible(lien, i: int) -> Etat | None:
    """Its state, or None when half of six readings are garbage or missing."""
    etat, rates = None, 0
    for _ in range(6):
        try:
            etat = Etat.lire(lien, [i])[0]
        except PANNES:
            rates += 1
    return etat if rates < 3 else None


def reconnaitre(port: str) -> str | None:
    """What an adapter holds: "bras", "roues", "leader" (an SO-101: its motor 1 is an STS3215, Nano's is not), or nothing."""
    try:
        lien = ouvrir(port, dict.fromkeys(range(1, 12), STS), 0.02)
        vus = presents(lien, range(1, 12))
        lien.close()
    except NanoErreur:  # another program holds it
        raise
    except PANNES:
        return None
    if vus.get(1) == SERVOS["sts3215"].numero:
        return "leader"
    return next((nom for nom, axes in MOTEURS.items() if vus.keys() & {a.id for a in axes.values()}), None)


def chercher_ports() -> tuple[dict[str, str], list[Defaut]]:
    """The adapter of the arm and the one of the wheels, told apart by the motors that answer, and what is missing."""
    trouves, muettes = {}, 0
    for p in cartes():
        if quoi := reconnaitre(p):
            trouves[quoi] = p
        else:
            muettes += 1
    d = []
    if not trouves.keys() & MOTEURS.keys() and muettes == 2:
        d.append(Defaut("aucun moteur ne répond", MUETS))
    elif "bras" not in trouves and muettes:
        d.append(Defaut("aucun moteur du bras ne répond", ENSEMBLE[tuple(AXES)]))
    elif "bras" not in trouves:
        ou = "le câble USB du hub à la carte du bras" if cameras() else "la voie 2 du porte-fusibles, la lampe du hub en haut du S, puis le câble USB qui y monte"
        d.append(Defaut("la carte du bras n’est pas vue", ou))
    if "roues" not in trouves and not (d and muettes == 2):
        d.append(Defaut("aucune roue ne répond", ENSEMBLE[tuple(ROUES)]) if muettes else Defaut("la carte des roues n’est pas vue", "son câble USB, dans le socle"))
    return {nom: trouves[nom] for nom in MOTEURS if nom in trouves}, d


def trouver_ports(roues: bool = True) -> dict[str, str]:
    ports, defauts = chercher_ports()
    if defauts and (roues or "bras" not in ports):
        raise NanoErreur("\n".join(map(str, defauts)))
    return ports


def trouver_leader() -> str | None:
    return next((p for p in cartes() if reconnaitre(p) == "leader"), None)


def ouvrir_bus(ports: dict[str, str]) -> dict[str, Moteurs]:
    bus = {}
    for nom, port in ports.items():
        try:
            bus[nom] = Moteurs(port, MOTEURS[nom]).ouvrir()
        except NanoErreur:
            raise
        except PANNES as e:
            for b in bus.values():
                b.disconnect(disable_torque=False)
            raise NanoErreur(str(Defaut(f"la carte de « {nom} » ne s’ouvre pas ({port})", "rebranche son câble USB, ferme les autres programmes"))) from e
    return bus


def examiner(bus: Moteurs) -> list[Defaut]:
    """Every motor there, alone on its id, of the right model, well fed and cool."""
    axes, lien = bus.motors, bus._connected_bus
    try:
        vus = presents(lien, bus.ids)
    except PANNES:
        return [Defaut(f"la carte USB de {NOMS[next(iter(axes))]} a disparu", "rebranche son câble USB")]
    muets = [nom for nom, m in axes.items() if m.id not in vus]
    if len(muets) == len(axes):
        return [Defaut(f"aucun moteur ne répond, de {NOMS[muets[0]]} à {NOMS[muets[-1]]}", ENSEMBLE.get(tuple(muets), "sa prise, et le 12 V"))]
    defauts, brouilles, volts = [], [], {}
    for nom in axes:
        if nom in muets:
            continue
        etat = lisible(lien, axes[nom].id) if vus[axes[nom].id] != BROUILLE else None
        if etat is None:
            brouilles.append(nom)
        else:
            volts[nom] = etat.tension
            defauts += _modele(nom, axes[nom].model, vus[axes[nom].id]) + _sante(nom, etat) + _protections(bus, nom)
    defauts = _basse(volts) + defauts
    if brouilles and muets:
        manque = ", ".join(str(axes[m].id) for m in muets)
        for nom in brouilles:
            defauts.append(Defaut(f"deux moteurs répondent au numéro {axes[nom].id}, et personne au {manque}", f"débranche {NOMS[nom]}, puis lance nano-ids {muets[0]}"))
        return defauts
    defauts += [Defaut(f"{NOMS[nom]} répond de travers", "renfonce ses deux prises, puis change son câble") for nom in brouilles]
    if len(muets) > 1 and tuple(muets) in ENSEMBLE:
        return [*defauts, Defaut(f"{', '.join(NOMS[m] for m in muets)} ne répondent pas", ENSEMBLE[tuple(muets)])]
    return defauts + [Defaut(f"{NOMS[m]} ne répond pas (numéro {axes[m].id})", ENSEMBLE.get((m,), "ses prises et ses bornes") + f" ; s’il est neuf : nano-ids {m}") for m in muets]


def _modele(nom: str, modele: str, lu: int) -> list[Defaut]:
    connus = {s.numero: m for m, s in SERVOS.items() if s.numero}
    if lu == SERVOS[modele].numero or (SERVOS[modele].numero is None and lu not in connus):
        return []
    return [Defaut(f"{NOMS[nom]} est un {connus.get(lu, f'modèle {lu}')}, il faut un {modele}", "échange les deux moteurs")]


def bon_modele(demande: str, lu: int) -> None:
    """One servo alone on the bench: is it the one the test is about?"""
    connus = {s.numero: m for m, s in SERVOS.items() if s.numero}
    if (la := connus.get(lu)) != demande and (la or SERVOS[demande].numero):
        raise NanoErreur(f"✗ ce servo est un {la or f'modèle {lu}'}, l’essai demande un {demande} → branche le bon")


def _sante(nom: str, e: Etat) -> list[Defaut]:
    d = []
    if e.tension > V_MAX:
        d.append(Defaut(f"{NOMS[nom]} reçoit {e.tension:.1f} V".replace(".", ","), "coupe tout : seul un chargeur et une batterie Li-ion 12,6 V vont sur Nano"))
    if e.temperature >= TIEDE:
        d.append(Defaut(f"{NOMS[nom]} est à {e.temperature} °C", "laisse-le refroidir dix minutes", grave=False))
    if e.alarme:
        d.append(Defaut(f"{NOMS[nom]} signale : {e.alarme}", "coupe et remets le courant ; si cela revient, il force ou il est abîmé"))
    return d


def _basse(volts: dict[str, float]) -> list[Defaut]:
    """All low together: the battery, in one line, the same for both adapters. One or two alone: their plugs."""
    basses = [nom for nom, v in volts.items() if v < TENSION_MINI]
    if 2 * len(basses) > len(volts):
        return [Defaut(f"batterie vide : moins de {TENSION_MINI:.1f} V aux moteurs".replace(".", ","), VIDE)]
    return [Defaut(f"{NOMS[nom]} n’a que {volts[nom]:.1f} V, les autres ont plus".replace(".", ","), "renfonce ses deux prises") for nom in basses]


def _protections(bus: Moteurs, nom: str) -> list[Defaut]:
    """A servo that is blocked must let go by itself: the AWG 22 wires of J2 to J4 count on it. The current at which it does is
    not judged: Feetech does not publish it for the ST-3200."""
    try:
        condition, seuil = bus.lis("Unloading_Condition", nom), bus.lis("Protection_Current", nom)
    except PANNES:
        return []  # it stopped answering in between: the next look will tell
    if condition & PROTEGE == PROTEGE and seuil > 0:
        return []
    return [Defaut(f"{NOMS[nom]} n’est plus protégé contre la surintensité ou la surcharge", f"ne le fais pas bouger. Débranche les autres, lance nano-ids {nom} : elle remet sa protection")]


def tout_examiner(bus: dict[str, Moteurs]) -> list[Defaut]:
    """Both adapters, and what they say alike said once."""
    return list(dict.fromkeys(d for b in bus.values() for d in examiner(b)))


def echelle(modele: str, ampere: float, couple: float) -> str:
    """The current a servo announces, against the sheet's for the torque it is known to hold. "" when within half."""
    s = SERVOS[modele]
    fois = ampere * COURANT_LU[modele] / (abs(couple) / s.calage * s.courant)
    if 0.5 <= fois / COURANT_LU[modele] <= 1.5:
        return ""
    if fois < 0.1:  # 0.0 in COURANT_LU would divide by zero, and nothing would watch this motor's current
        return str(Defaut(f"le {modele} n’annonce presque aucun courant : {ampere:.2f} A".replace(".", ","), "n’écris rien dans config.py. Regarde l’alimentation : au-dessus de 0,5 A, ce servo ne dit pas ce qu’il prend, garde-le et envoie le journal avant d’en monter d’autres", grave=False))
    return str(Defaut(f"le {modele} annonce {fois:.1f} fois le courant de sa fiche", f"écris {fois:.1f} pour {modele} dans COURANT_LU, dans config.py", grave=False))


LECTURES, RATEES = 10_000, 10  # of the bus with every motor turning, and how many may fail (15-essais, E10)


def compter(bus: dict[str, Moteurs], dire=print) -> list[Defaut]:
    """Before the assembly, motors loose on a table: all turn to and fro, since it is the current next door that spoils a reading."""
    avant = {nom: b._connected_bus.ratees for nom, b in bus.items()}
    faites, sens, t = 0, 1, 0.0

    def ratees() -> dict[str, int]:
        return {nom: b._connected_bus.ratees - avant[nom] for nom, b in bus.items()}

    try:
        for b in bus.values():
            for m in b.motors:
                b.regler(m, {"Operating_Mode": 1, "Phase": 12})  # as a wheel: no stop to hit, and nano-calibrer sets it back
                b.ecris("Acceleration", m, 50), b.ecris("Torque_Limit", m, 300), b.ecris("Goal_Velocity", m, 0)
            b.enable_torque(num_retry=2)
        avant = {nom: b._connected_bus.ratees for nom, b in bus.items()}
        while faites < LECTURES and sum(ratees().values()) < 20 * RATEES:  # a cable that is out would take ten minutes
            if time.monotonic() - t > 1:
                sens, t = -sens, time.monotonic()
                for b in bus.values():
                    b.sync_write("Goal_Velocity", dict.fromkeys(b.motors, sens * 1000), normalize=False)
            for b in bus.values():
                faites += 1
                if faites % 2500 == 0:
                    dire(f"  {faites} lectures, {(k := sum(ratees().values()))} ratée{'s' * (k > 1)}")
                try:
                    b.etats(0)
                except PANNES:
                    pass  # counted by the link itself
    finally:
        rates = ratees()
        for b in bus.values():
            for m in b.motors:
                b.ecris("Goal_Velocity", m, 0)
            b.disable_torque(num_retry=5)
    if (n := sum(rates.values())) <= RATEES * faites / 10_000:
        dire(f"✓ {faites} lectures du bus, moteurs en marche : {n} ratée{'s' * (n > 1)}")
        return []
    pire = max(rates, key=rates.get)
    return [Defaut(f"{n} lectures du bus ratées sur {faites}, dont {rates[pire]} sur la carte de « {pire} »", f"refais ses prises et son fil noir, un par un ; si cela revient, écris DEBIT = {DEBIT // 2} dans moteurs.py, puis nano-ids")]


def autour() -> list[Defaut]:
    """What is not a motor: LiDAR, cameras, the computer's own supply. Nano moves without them."""
    d = []
    if not any("CP210" in p for p in ports_usb()):
        d.append(Defaut("le LiDAR n’est pas vu", "rebranche son câble USB, dans le socle", grave=False))
    if len(vues := cameras()) < 2:
        d.append(Defaut(f"{len(vues)} caméra sur 2", "rebranche au hub, en haut du S, celle qui manque : tête en prise 1, main en prise 2", grave=False))
    return d + ordinateur()


def ordinateur() -> list[Defaut]:
    """What installe.sh has set on the Raspberry Pi. Nothing to say on another computer."""

    def lis(*commande: str) -> str:
        try:
            return subprocess.run(commande, capture_output=True, text=True, timeout=2).stdout.strip().partition("=")[2]  # noqa: S603
        except (OSError, subprocess.SubprocessError):
            return ""

    if not (etat := lis("vcgencmd", "get_throttled")):
        return []
    d = []
    if int(etat, 16) & 0x10001:
        d.append(Defaut("le Raspberry Pi manque de tension", "renfonce sa prise USB-C, puis mesure 5,05 à 5,25 V à cette prise", grave=False))
    if lis("systemctl", "show", "-p", "RuntimeWatchdogUSec") in ("", "0", "infinity"):
        d.append(Defaut("le chien de garde du Raspberry Pi est éteint : figé, il laisserait rouler les roues", "relance ./installe.sh"))
    if lis("vcgencmd", "get_config", "usb_max_current_enable") != "1":
        d.append(Defaut("le Raspberry Pi bride ses prises USB à 0,6 A : le LiDAR ou le hub peuvent lâcher", "relance ./installe.sh"))
    return d


def cameras() -> dict[str, str]:
    """LeKiwi's names, by the hub's sockets: head camera in the first ("front"), hand camera in the second ("main"). One
    camera may show several streams: the first of each is taken."""
    vues = {}
    for p in sorted(dev().glob("v4l/by-path/*index0")):
        if prise := re.search(r"-usb\w*-\d+:([\d.]+):", p.name):
            vues.setdefault(prise[1], str(p))
    return dict(zip(("front", "main"), vues.values(), strict=False))
