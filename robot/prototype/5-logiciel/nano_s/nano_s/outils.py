"""The commands typed at the terminal. Everything they say is in French, one fault per line, with what to do."""

import argparse
import contextlib
import math
import os
import re
import select
import sys
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
from lerobot.motors import MotorCalibration

from .broches import Bouton
from .config import AXES, CADENCE, DEPLIAGE, EFFORT, FLECHE, MARGE_SOI, NOMS, POSES, REPERES, RETARD_LIBRE, ROUES, SERVOS, SOL_MAX, SORTIE, TENSION_CHARGE, ZERO
from .diagnostic import (
    BROUILLE,
    MOTEURS,
    PANNES,
    STS,
    Defaut,
    _modele,
    autour,
    cameras,
    cartes,
    chercher_ports,
    compter,
    echelle,
    examiner,
    lisible,
    ouvrir_bus,
    presents,
    reconnaitre,
    tout_examiner,
)
from .fleche import couples, fleche
from .garde import Garde, SansGarde
from .geometrie import FOND_PINCE, jeu, reperes
from .moteurs import DEBIT, Moteurs, NanoErreur, ouvrir
from .origine import CONNUES, Echelle, Fichier, calibrer
from .pilote import A_LA_MAIN, HUB, PAS_S, RELAIS_COLLE, Pilote, charge, reglages

DEBITS = (DEBIT, *{1_000_000, 500_000} - {DEBIT}, 250_000, 128_000, 115_200, 76_800, 57_600, 38_400)
Lire = Callable[[str], str]


TENU = "Arrêté. Le bras tient toujours sa position : relance nano-s, puis x, pour le replier."


@contextlib.contextmanager
def proprement(coupure: Callable[[], str] = lambda: "Arrêté.") -> Iterator[None]:
    """A fault is a sentence, not a stack trace. `coupure`: what Ctrl-C leaves behind, and what to do about it."""
    try:
        yield
    except NanoErreur as e:
        sys.exit(str(e))
    except PANNES as e:
        sys.exit(f"✗ un moteur n’a pas répondu ({e}) → lance nano-check")
    except KeyboardInterrupt:
        sys.exit("\n" + coupure())


def choix(question: str, reponses: str, lire: Lire = input) -> str:
    while (r := lire(question).strip().lower()) not in list(reponses):
        print(f"  réponds par {', '.join(reponses)}")
    return r


def reconnus(saisis: list[str]) -> list[str]:
    """J4 or j4: the papers write one, the software the other."""
    noms = [n.lower() for n in saisis]
    if inconnus := [n for n, m in zip(saisis, noms, strict=True) if m not in NOMS]:
        raise NanoErreur(f"✗ je ne connais pas « {inconnus[0]} » → choisis parmi {', '.join(NOMS)}")
    return noms


# ---- nano-ids
def seul(ports: list[str]) -> tuple[str, int, int, int]:
    """The one servo plugged in: port, rate, id, model number. Two new servos of one model answer with one voice, and
    would both take the new number: their positions differ, so reading those tells them apart."""
    vus = []
    for port in ports:
        for debit in DEBITS:
            try:
                lien = ouvrir(port, dict.fromkeys(range(21), STS), 0.02, debit)
            except OSError:
                break
            try:
                for i, modele in presents(lien, range(21), 0).items():
                    vus.append((port, debit, i, modele if modele == BROUILLE or lisible(lien, i) else BROUILLE))
            finally:
                lien.close()
            if vus:
                break
    if not vus:
        raise NanoErreur(str(Defaut("aucun moteur ne répond", "regarde sa prise et le 12 V")))
    if len(vus) > 1 or vus[0][3] == BROUILLE:
        raise NanoErreur(str(Defaut("plusieurs moteurs sont branchés", "laisse seulement celui que je demande")))
    return vus[0]


def donner_id(nom: str, ports: list[str], dire=print) -> None:
    from .banc import proteger

    moteur = {**AXES, **ROUES}[nom]
    port, debit, ancien, numero = seul(ports)
    if d := _modele(nom, moteur.modele, numero):
        raise NanoErreur(str(d[0]))
    lien = ouvrir(port, {ancien: STS, moteur.id: STS}, 0.05, debit)
    try:
        if ancien != moteur.id:
            lien.change_id(STS, ancien, moteur.id)
        if debit != DEBIT:
            lien.change_baudrate(STS, moteur.id, DEBIT)
    finally:
        lien.close()
    if seul([port])[1:3] != (DEBIT, moteur.id):
        raise NanoErreur(str(Defaut(f"{NOMS[nom]} n’a pas gardé son numéro", "recommence")))
    b = Moteurs(port, {nom: moteur}).ouvrir()
    try:
        proteger(b, nom)
    finally:
        b.disconnect(disable_torque=False)
    dire(f"  {NOMS[nom]} porte le numéro {moteur.id}." + ("" if SERVOS[moteur.modele].numero else f" Modèle lu : {numero}, à noter sur sa boîte : ses frères doivent dire pareil."))


def ids(argv: list[str] | None = None, lire: Lire = input) -> None:
    a = argparse.ArgumentParser(description="Donne son numéro à chaque moteur. Un seul moteur branché à la fois.")
    a.add_argument("moteurs", nargs="*", metavar="moteur", help="j1 à j7, roue_avg, roue_avd, roue_arg, roue_ard ; rien = tous")
    args = a.parse_args(argv)
    with proprement(lambda: "Arrêté. Les moteurs déjà faits gardent leur numéro : relance nano-ids avec le nom des autres."):
        for nom in reconnus(args.moteurs) or [*AXES, *ROUES]:
            question = f"\nBranche {NOMS[nom]}, et {'elle seule' if nom in ROUES else 'lui seul'}, sur une carte. Entrée quand c’est fait, s pour sauter : "
            while lire(question).strip().lower() != "s":
                try:
                    donner_id(nom, cartes())
                    break
                except NanoErreur as e:
                    print(e)
        print("\nRebranche toute la chaîne, puis lance nano-check.")


# ---- the start of every command that needs the whole robot
def mettre_sous_tension(lire: Lire = input, bras: bool = True) -> tuple[Garde | SansGarde, dict[str, str], list[Defaut]]:
    """The emergency stop is tried first, every time. The wheels' relay closes while it is pressed: it then switches no
    current. Returns that relay's guardian, the ports, and what is missing. When the arm already holds itself up (the
    program was started again), pressing would drop it: all this is skipped, and the wheels stay without power. `bras`: False
    when only the wheels are wanted, on a base that may have no arm yet."""
    bouton = Bouton()
    try:
        garde = _essayer_l_arret(bouton, lire)
    finally:
        bouton.fermer()
    fin = time.monotonic() + HUB
    while True:
        ports, defauts = chercher_ports()
        if isinstance(garde, SansGarde) and "bras" in ports:
            return garde, {"bras": ports["bras"]}, []
        if not defauts or time.monotonic() > fin or (not bras and "roues" in ports):
            return garde, ports, defauts
        time.sleep(0.3)


PRET = "Nano replié, ou debout avec ses deux tiges de 4 mm et le bras soutenu, ou sur la table"


def _essayer_l_arret(bouton: Bouton, lire: Lire) -> Garde | SansGarde:
    if (deja := bouton.enfonce) or not _bras_tenu():
        lire(f"L’arrêt d’urgence est déjà enfoncé. {PRET} ? Remets ce qui manque, puis Entrée : " if deja else f"{PRET} : enfonce l’arrêt d’urgence, puis Entrée : ")
        if not bouton.enfonce:
            raise NanoErreur(str(Defaut("le Raspberry Pi ne voit pas l’arrêt d’urgence", "renfonce ses deux fils : GPIO 23 (patte 16), et la masse à côté (patte 14)")))
        time.sleep(0.7)
        if any(reconnaitre(p) in ("bras", "roues") for p in cartes()):  # before the wheels' relay: a wire off GPIO 23 reads like a pressed button
            raise NanoErreur("✗ " + RELAIS_COLLE)
        garde = Garde()
        lire("L’arrêt d’urgence coupe bien tout. Écarte les mains du S, relève le bouton, puis Entrée : ")
        if bouton.enfonce:
            garde.couper()
            raise NanoErreur("✗ le bouton est encore enfoncé → tourne-le pour qu’il remonte, puis relance")
        return garde
    return SansGarde()


def _bras_tenu() -> bool:
    for p in cartes():
        if reconnaitre(p) == "bras":
            b = Moteurs(p, AXES).ouvrir()
            try:
                return any(b.lis("Torque_Enable", j) for j in AXES)
            except PANNES:
                return False
            finally:
                b.disconnect(disable_torque=False)
    return False


# ---- nano-check
def check(argv: list[str] | None = None, lire: Lire = input) -> int:
    a = argparse.ArgumentParser(description="Regarde Nano sans le faire bouger : une ligne par défaut, et quoi faire.")
    a.add_argument("moteurs", nargs="*", metavar="moteur", help="avec --banc, ceux que tu attends : j1 à j7, roue_avg, roue_avd, roue_arg, roue_ard ; rien = le bras, ou les roues")
    a.add_argument("--banc", action="store_true", help="avant le montage, sur la carte du banc : ni arrêt d’urgence, ni Raspberry Pi, marche aussi sur le Mac")
    a.add_argument("--table", action="store_true", help="avant le montage, moteurs libres sur la table : ils tournent pendant 10 000 lectures (essai E10)")
    a.add_argument("--virtuel", action="store_true", help="un faux Nano, pour apprendre sans risque")
    args = a.parse_args(argv)
    with proprement():
        if args.banc:
            from .banc import regarder

            return regarder(reconnus(args.moteurs))
        if args.moteurs:
            raise NanoErreur("✗ des noms de moteurs, sans --banc → nano-check regarde tout Nano ; pour quelques moteurs : nano-check --banc " + " ".join(args.moteurs))
        with virtuel() if args.virtuel else contextlib.nullcontext(lire) as lire:
            return _tout_regarder(args.table, lire)


def _tout_regarder(table: bool, lire: Lire) -> int:
    if table and Fichier().lire():
        raise NanoErreur("✗ Nano est calibré, donc monté → cet essai se fait avant, moteurs libres sur la table")
    garde, ports, defauts = mettre_sous_tension(lire)
    etats, cal, vus = {}, Fichier().lire(), 0
    attendus = len(AXES) + len(ROUES) * (not isinstance(garde, SansGarde))
    try:
        for nom, port in ports.items():
            b = Moteurs(port, MOTEURS[nom]).ouvrir()
            try:
                defauts += (trouves := examiner(b))
                with contextlib.suppress(PANNES):
                    vus += len(presents(b._connected_bus, b.ids))
                if not any(d.grave for d in trouves):
                    etats |= b.etats(2)
            finally:
                b.disconnect(disable_torque=False)
        if table and not any(d.grave for d in defauts):
            lire("Les onze moteurs sont posés à plat, rien sur leurs arbres. Ils vont tourner deux minutes au plus. Entrée : ")
            bus = ouvrir_bus(ports)
            try:
                defauts += compter(bus)
            finally:
                for b in bus.values():
                    b.disconnect(disable_torque=False)
    finally:
        garde.couper()
    if "bras" not in ports and not cal.keys() & AXES.keys():  # the base is built first
        defauts = [Defaut("aucun moteur du bras vu", f"normal tant que le bras n’est pas branché. Il l’est ? Regarde {d.faire}", grave=False) if "bras" in d.quoi else d for d in defauts]
    if isinstance(garde, SansGarde):
        defauts.append(Defaut("le bras est tenu : je n’ai regardé ni les roues, ni l’arrêt d’urgence", "replie Nano avec nano-s, puis relance", grave=False))
    if not table and (manque := pas_calibres(cal)):
        defauts.append(Defaut("Nano n’est pas encore calibré" if len(manque) == len(NOMS) else f"la calibration n’est pas finie : {', '.join(NOMS[m] for m in manque)}", "c’est l’étape d’après : nano-calibrer", grave=False))
    defauts += autour()
    if etats and max(e.tension for e in etats.values()) < TENSION_CHARGE:
        defauts.append(Defaut(f"batterie à {charge(max(e.tension for e in etats.values()))} %", "mets-la en charge avant de t’en servir"))
    for d in dict.fromkeys(defauts):
        print(d)
    if grave := any(d.grave for d in defauts):
        print("Corrige dans cet ordre, puis relance nano-check.")
    else:
        print(f"{'Nano' if 'bras' in ports else 'Le socle'} va bien : {bilan(etats)}")
    print(f"{vus} moteurs vus sur {attendus} attendus.")
    return int(grave)


def pas_calibres(cal: dict) -> list[str]:
    return [m for m in NOMS if m not in cal]


def bilan(etats: dict) -> str:
    v, t = max(e.tension for e in etats.values()), max(e.temperature for e in etats.values())
    return f"{len(etats)} moteurs, batterie à {charge(v)} % ({v:.1f} V), {t} °C au plus.".replace(".", ",", 1)


# ---- nano-calibrer
def calibrer_axes(argv: list[str] | None = None, lire: Lire = input) -> None:
    a = argparse.ArgumentParser(description="Apprend à Nano où est le zéro de chaque axe, et dans quel sens il tourne.")
    a.add_argument("moteurs", nargs="*", metavar="moteur", help="j1 à j7, roue_avg… ; rien = tous, dans l’ordre")
    a.add_argument("--verifier", action="store_true", help="une fois par mois : les repères tombent-ils toujours juste, le S a-t-il fléchi ?")
    a.add_argument("--virtuel", action="store_true", help="un faux Nano, pour répéter sans risque : il dit ce que tu verrais")
    args = a.parse_args(argv)
    with proprement(_calibration_coupee), virtuel(calibre=args.verifier) if args.virtuel else contextlib.nullcontext(lire) as lire:
        verifier(lire) if args.verifier else _calibrer(reconnus(args.moteurs), lire)


REPRENDRE = "remets les deux tiges de 4 mm en J1 et J2, soutiens le S et le bras, enfonce l’arrêt d’urgence, relance nano-calibrer : elle reprendra à "


def _calibration_coupee() -> str:
    if manque := pas_calibres(Fichier().lire()):
        return f"Arrêté. Ce qui est fini est gardé. Pour continuer : {REPRENDRE}{NOMS[manque[0]]}."
    return TENU


def _calibrer(noms: list[str], lire: Lire) -> None:
    fichier = Fichier()
    manque = pas_calibres(fichier.lire())
    if not noms and 0 < len(manque) < len(NOMS):
        print(f"Déjà finis : {', '.join(NOMS[m] for m in NOMS if m not in manque)}. Je reprends à {NOMS[manque[0]]}.")
    noms = noms or manque or list(NOMS)
    garde, ports, defauts = mettre_sous_tension(lire)
    bus = {} if defauts else ouvrir_bus(ports)
    try:
        if graves := [str(d) for d in (*defauts, *tout_examiner(bus)) if d.grave]:
            raise NanoErreur("\n".join(graves))
        if isinstance(garde, SansGarde) and set(noms) & ROUES.keys():
            quoi = f"{REPRENDRE}{NOMS[manque[0]]}" if manque else "nomme les axes à refaire (nano-calibrer j5 j6), ou replie Nano avec nano-s"
            raise NanoErreur(str(Defaut("le bras est tenu, donc les roues n’ont pas de courant", quoi)))
        cal, etat = fichier.lire(), fichier.etat()
        tours, pose = etat.get("tours", {}), etat.get("pose", dict(POSES["repos"]))
        if laches := [j for j in AXES if j in cal and j not in noms and not bus["bras"].lis("Torque_Enable", j)]:
            tours = {j: t for j, t in tours.items() if j not in laches}  # turned by hand in between, perhaps: nano-s will ask
            fichier.noter(tours, pose)
            for j in laches:  # the power went: hands and rods are all that holds the S
                _tenir(bus["bras"], j)
            print(f"De nouveau tenus : {', '.join(NOMS[j] for j in laches)}.")
        for nom in noms:
            print(f"\n{NOMS[nom]}")
            if nom in ROUES:
                cal[nom] = _calibrer_roue(bus["roues"], nom, lire)
            else:
                cal[nom], tours[nom] = _calibrer_axe(bus["bras"], nom, lire)
                pose[nom] = AXES[nom].repere
            fichier.ecrire(cal)  # after each one: nothing to redo when interrupted
            fichier.noter({j: t for j, t in tours.items() if AXES[j].multitour}, pose)
    finally:
        for b in bus.values():
            b.disconnect(disable_torque=False)
        garde.couper()
    reste = pas_calibres(fichier.lire())
    print("\nCalibration enregistrée. " + (f"Il reste {', '.join(NOMS[m] for m in reste)} : {REPRENDRE}{NOMS[reste[0]]}." if reste else "Le bras tient sa position : lance nano-s, puis x, pour replier Nano."))


def _tenir(b: Moteurs, j: str) -> int:
    """Turns forgotten, torque on without moving. Returns the position held."""
    b.oublier_tours(j)
    ici = b.lis("Present_Position", j)
    b.ecris("Torque_Limit", j, AXES[j].limite)
    b.ecris("Goal_Velocity", j, round(math.radians(5 * AXES[j].reduction) * PAS_S))  # 5°/s
    b.ecris("Goal_Position", j, ici)
    b.enable_torque(j, num_retry=2)
    return ici


def _calibrer_axe(b: Moteurs, j: str, lire: Lire) -> tuple[MotorCalibration, int]:
    axe = AXES[j]

    def poser(cal: MotorCalibration, **autres: int) -> int:
        b.disable_torque(j, num_retry=2)
        b.regler(j, reglages(j, cal) | autres)
        return _tenir(b, j)

    if b.lis("Torque_Enable", j):
        lire("  Il va se relâcher : soutiens ce qu’il porte, puis Entrée : ")
    sans_butee = {"Min_Position_Limit": 0, "Max_Position_Limit": 0 if axe.multitour else 4095}
    b.disable_torque(j, num_retry=2)
    b.regler(j, reglages(j, calibrer(axe, 0, 1)) | sans_butee | {"Homing_Offset": 0})
    b.oublier_tours(j)
    lire(f"  Amène-le sur son repère : {REPERES[j]}. Tiens-le, puis Entrée : ")
    brut = b.lis_brut(j)
    ici, essai = poser(calibrer(axe, brut, 1), **sans_butee), 1
    lire(f"  Il tient. {'É' if j == 'j7' else 'Retire la tige, é' if j in ('j1', 'j2') else 'Retire la clé, é'}carte les mains, puis Entrée : ")
    while True:
        b.ecris("Goal_Position", j, ici + essai * round(5 * axe.reduction * 4096 / 360))
        time.sleep(1.5)
        r = choix(f"  Il a bougé de 5°. 1 : {axe.sens_plus}. 2 : l’inverse. 3 : je n’ai rien vu. ", "123", lire)
        b.ecris("Goal_Position", j, ici)
        time.sleep(1.5)
        if r != "3":
            break
        essai = -essai  # against a stop, perhaps: try the other way
    while True:  # the same mark, a second time: this is what tells a zero good to 0.2° from one taken askew
        lire("  Il va se relâcher : tiens-le, puis Entrée : "), b.disable_torque(j, num_retry=2)
        lire("  Remets-le sur le même repère, puis Entrée : ")
        pas = (b.lis_brut(j) - brut + 2048) % 4096 - 2048
        ecart = abs(pas) * 360 / 4096 / axe.reduction
        brut = round(brut + (pas / 2 if (juste := j == "j7" or ecart <= ZERO) else pas)) % 4096
        print(f"  {'✓' if juste else '✗'} {ecart:.2f}° entre les deux fois".replace(".", ","), "" if juste else " → 0,2 au plus : tige ou clé bien au fond, axe poussé du même côté")
        if juste:
            break
        poser(calibrer(axe, brut, 1), **sans_butee)
    cal = calibrer(axe, brut, essai if r == "1" else -essai)
    lu = Echelle(axe, cal).degres(poser(cal))
    if j != "j7":
        lire(f"  Il tient. Retire {'la tige' if j in ('j1', 'j2') else 'la clé'}, montre-la, puis Entrée : ")
    return cal, round((axe.repere - lu) * axe.reduction / 360) if axe.multitour else 0


TENDU = {**POSES["repos"], "j3": 0, "j4": 0}  # where Nano bends the most


def serres(p: Pilote) -> list[Defaut]:
    """What came close, on a free path, to being taken for someone in the way."""
    vus = [f"{j.upper()} prend {v:.1f}° de retard au lever, {RETARD_LIBRE[j]} permis".replace(".", ",") for j, v in zip(AXES, p.pire, strict=True) if v > 0.7 * RETARD_LIBRE[j]]
    if p.pire_effort[0] > 0.7 * EFFORT:
        vus.append(f"J1 demande {p.pire_effort[0]:.0f} N·m de plus que le calcul au lever, {EFFORT:.0f} permis")
    return [Defaut(v, "rien ne gênait ? Augmente RETARD_LIBRE ou FROTTE d’un quart dans config.py", grave=False) for v in vus]


def verifier(lire: Lire = input) -> None:
    """Once a month. Nano stands on its six marks, not corrected for its bending, then stretches its arm to be measured."""
    with proprement(lambda: TENU):
        garde, _, defauts = mettre_sous_tension(lire)
        if graves := [str(d) for d in defauts if d.grave]:
            garde.couper()
            raise NanoErreur("\n".join(graves))
        p = Pilote(choisir=lambda poses: choisir_pose(poses, lire), garde=garde)
        p.fleche = 0.0
        with p:
            sans_tiges(p, lire)
            lever(p, lire)
            p.suivre([POSES["repos"]])
            faux = [j for j in list(AXES)[:6] if choix(f"  {NOMS[j]} : {REPERES[j]}. Entre-t-elle sans forcer ? o / n : ", "on", lire) == "n"]
            lire("Le bras va se tendre vers l’avant. Dégage un mètre devant Nano, puis Entrée : ")
            print(*serres(p), sep="\n")
            p.suivre([TENDU])
            time.sleep(1.5)
            faux_courant = echelle("st3200", p.amperes[3], couples(TENDU)["j4"])
            rigide, calcul = (reperes(TENDU)["main"] @ (*FOND_PINCE, 1))[2], -1000 * fleche(TENDU)[0][2]
            while not (h := lire(f"  Hauteur sous la mâchoire fixe, en mm, au-dessus du sol ({rigide - calcul:.0f} attendus) : ").strip()).isdigit():
                print("  un nombre entier, en millimètres")
            part = (rigide - int(h)) / calcul
            p.suivre([POSES["repos"]])
            replier(p, lire)
        if faux_courant:
            print(faux_courant)
        for j in faux:
            print(Defaut(f"{NOMS[j]} n’est plus sur son repère", f"lance nano-calibrer {j}"))
        if abs(part - FLECHE) > 0.15:
            print(Defaut(f"le bras tendu descend de {rigide - int(h):.0f} mm, je comptais {calcul * FLECHE:.0f}", f"écris FLECHE = {max(0, part):.1f} dans config.py"))
        elif not faux and not faux_courant:
            print("Les zéros et la flèche sont bons. À refaire dans un mois.")


def _calibrer_roue(b: Moteurs, r: str, lire: Lire) -> MotorCalibration:
    b.regler(r, reglages(r, MotorCalibration(ROUES[r].id, 0, 0, 0, 4095)))
    lire("  Pose Nano sur une cale, les roues en l’air, puis Entrée : ")
    while True:
        b.ecris("Goal_Velocity", r, round(ROUES[r].sens * PAS_S))  # one radian per second
        b.enable_torque(r, num_retry=2)
        time.sleep(2)
        b.ecris("Goal_Velocity", r, 0)
        rep = choix(f"  1 : {NOMS[r]} a tourné vers l’avant. 2 : vers l’arrière. 3 : je n’ai rien vu. 4 : c’est une autre roue. ", "1234", lire)
        if rep == "4":
            raise NanoErreur(str(Defaut(f"{NOMS[r]} n’a pas le bon numéro", f"débranche-la des autres, puis nano-ids {r}")))
        if rep != "3":
            return MotorCalibration(ROUES[r].id, int(rep == "2"), 0, 0, 4095)


# ---- nano-s
def choisir_pose(poses: list[dict[str, float]], lire: Lire = input) -> dict[str, float] | None:
    print("Nano a perdu le courant : il ne sait plus à quel tour est chaque axe du S. Regarde-le. Il est :")
    for i, quoi in enumerate(CONNUES.values(), 1):
        print(f"  {i} : {quoi}")
    r = choix("  Ton choix (0 : ni l’un ni l’autre) : ", "012", lire)
    return poses[int(r) - 1] if r != "0" else None


def plie(p: Pilote) -> bool:
    return max(abs(p.pose[j] - v) for j, v in POSES["replie"].items() if j != "j7") < 8


def aller(p: Pilote, but: str) -> None:
    """To "repos" with the S up, to "sol" with the S lying, from wherever the arm is, watched by the self-collision guard."""
    fin = time.monotonic() + 60
    while max(abs(p.pose[j] - v) for j, v in POSES[but].items() if j != "j7") > 4:
        p.viser(POSES[but])
        if time.monotonic() > fin:
            raise NanoErreur(str(Defaut(f"le bras ne rejoint pas sa pose de départ ({p.alerte or 'trop lent'})", A_LA_MAIN)))
        time.sleep(1 / CADENCE)


def deplier(p: Pilote, but: int) -> None:
    """S up, between the arm at rest (-1) and in its fold (-2), either way. Stopped in the middle of that path, it goes on
    along it: the self-collision guard of `aller` would not let it."""
    repos, pli = DEPLIAGE[-1], DEPLIAGE[-2]
    en_chemin = any(max(abs(p.pose[j] - repos[j] - (pli[j] - repos[j]) * t) for j in list(AXES)[1:6]) < 4 for t in np.linspace(0, 1, 41))
    if not en_chemin:
        aller(p, "repos")
    p.suivre([DEPLIAGE[but]])


def plier_le_bras(p: Pilote) -> None:
    """With the S leaning or down, the arm goes straight to its folded place, or by the way it came out."""
    ici, but = p.pose, {**POSES["replie"], "j1": p.pose["j1"]}
    if max(abs(ici[j] - but[j]) for j in list(AXES)[1:6]) > 3:
        trajet = [{j: ici[j] + (but[j] - ici[j]) * t for j in AXES} for t in np.linspace(0, 1, 40)]
        if min(jeu(q)[0] for q in trajet) < min(MARGE_SOI, jeu(but)[0] - 1):
            if abs(ici["j1"] - 180) > 5:
                raise NanoErreur(str(Defaut("le bras n’est pas dans son pli, et le chemin n’est pas libre", A_LA_MAIN)))
            aller(p, "sol")
            return p.suivre(SORTIE[-2::-1])
    p.suivre([but])


def en_insistant(geste, p: Pilote, lire: Lire) -> None:
    """Something was in the way: once it is gone, the same move goes on from where Nano is."""
    for _ in range(3):
        try:
            return geste(p, lire)
        except NanoErreur as e:
            if not p.arret:
                raise
            lire(f"{e}\n  Entrée quand c’est fait, Ctrl-C pour le laisser là : ")
            try:
                p.reprendre()
            except NanoErreur as encore:
                print(encore)
    geste(p, lire)


def sans_tiges(p: Pilote, lire: Lire) -> None:
    """Upright when the command starts: the rods of the calibration may still be in, and J1 would push on steel."""
    if abs(p.pose["j1"]) <= 5:
        lire("Nano est debout. Retire les deux tiges de 4 mm, en J1 et J2, et la clé. Montre-les, puis Entrée : ")


def lever(p: Pilote, lire: Lire = input) -> None:
    if abs(p.pose["j1"]) > 5:
        lire("Nano va se lever en 40 secondes. Dégage un mètre autour de lui, une main près de l’arrêt d’urgence, puis Entrée : ")
        plier_le_bras(p)
        p.suivre(DEPLIAGE[1:])
    else:
        deplier(p, -1)


def sortir(p: Pilote, lire: Lire = input) -> None:
    """The arm comes out, S lying: the only way to the floor."""
    lire("Nano garde le S couché et sort son bras par la gauche. Dégage un mètre autour de lui, une main près de l’arrêt d’urgence, puis Entrée : ")
    if abs(p.pose["j1"]) <= 5:
        deplier(p, -2)
        p.suivre(DEPLIAGE[:1])
    plier_le_bras(p)
    p.suivre(SORTIE[1:])
    print(f"Au sol, par le dessus, la main prend des objets de {SOL_MAX} mm au plus. Plus gros : pose-les d’abord sur une table.")


def replier(p: Pilote, lire: Lire = input) -> None:
    if not plie(p):
        lire("Nano va se replier. Pose ce qu’il tient, dégage un mètre autour de lui, puis Entrée : ")
    if p.arret:
        p.reprendre()
    if abs(p.pose["j1"]) <= 5:
        deplier(p, -2)
        p.suivre(DEPLIAGE[:1])
    else:
        plier_le_bras(p)
        p.suivre(DEPLIAGE[:1])
    p.relacher()
    print("Nano est replié, ses moteurs sont relâchés. Tu peux couper le courant ou le transporter.")


def cameras_lerobot(choisies: list[str]) -> dict:
    """The two cameras of the hub, or those named by hand: `front=/dev/video0`. MJPG: raw, two of them fill the hub's USB 2."""
    from lerobot.cameras.opencv import OpenCVCameraConfig

    vues = dict(t.split("=", 1) for t in choisies) or cameras()
    return {n: OpenCVCameraConfig(index_or_path=Path(c), fps=30, width=640, height=480, fourcc="MJPG") for n, c in vues.items()}


def nano(argv: list[str] | None = None, lire: Lire = input) -> None:
    """`nano-s`, not `nano`: the Raspberry Pi has an editor of that name. A whole session: the emergency stop is tried, Nano rises, someone drives it, it folds."""
    from .commande import COMMANDES, presente

    a = argparse.ArgumentParser(description="Lève Nano, le pilote, puis le replie quand tu quittes.")
    a.add_argument("--sol", action="store_true", help="S couché, bras dehors : pour prendre au sol. Sans --sol, la main ne descend pas sous 37 cm")
    a.add_argument("--commande", choices=COMMANDES, default="clavier", help="ce que tu tiens en main ; clavier si tu ne dis rien")
    a.add_argument("--reseau", action="store_true", help="sur le Raspberry Pi : se laisse piloter et enregistrer par un autre ordinateur")
    a.add_argument("--camera", action="append", default=[], metavar="NOM=CHEMIN", help="avec --reseau, si les images sont mauvaises")
    a.add_argument("--distant", metavar="ADRESSE", help="sur l’autre ordinateur : adresse du Raspberry Pi")
    a.add_argument("--virtuel", action="store_true", help="un faux Nano, pour apprendre sans risque")
    args = a.parse_args(argv)
    with proprement(lambda: "Arrêté. Nano tient son bras : sur le Raspberry Pi, Ctrl-C le replie." if args.distant else TENU):
        if not args.reseau:
            presente(args.commande)
        if args.distant:
            return _piloter_a_distance(COMMANDES[args.commande](), args.distant)
        vraies = cameras_lerobot(args.camera) if args.virtuel and args.reseau else None  # a false Nano may film with real cameras (E9)
        with virtuel() if args.virtuel else contextlib.nullcontext(lire) as lire:
            garde, _, defauts = mettre_sous_tension(lire)
            if defauts := [d for d in (*defauts, *autour()) if d.grave]:
                garde.couper()
                raise NanoErreur("\n".join(map(str, defauts)))
            with Pilote(choisir=lambda poses: choisir_pose(poses, lire), garde=garde) as p:
                print(f"Nano est prêt : {bilan(p.etats)}", *autour(), sep="\n")
                if p.repos < TENSION_CHARGE and plie(p):  # already out, it must still be able to fold
                    p.relacher()
                    raise NanoErreur("✗ batterie presque vide → mets-la en charge. Nano est resté replié, ses moteurs sont relâchés")
                sans_tiges(p, lire)
                en_insistant(sortir if args.sol else lever, p, lire)
                if args.reseau:
                    _servir(p, cameras_lerobot(args.camera) if vraies is None else vraies)
                else:
                    _conduire(p, COMMANDES[args.commande]())
                en_insistant(replier, p, lire)


AVANCE = {j: 1 + 0.15 * AXES[j].vitesse for j in ("j2", "j3", "j4", "j5", "j6")}  # °, how far an order may run ahead of the arm


def _conduire(p: Pilote, commande) -> None:
    commande.envers = p.pose["j1"] > 90
    commande.ouvrir()
    print(commande.aide)
    try:
        piloter(commande, lambda: {**p.pose, "j7": float(p.cible[6])}, p.viser, p.reprendre, lambda: (p.arret, p.alerte))
    finally:
        commande.fermer()


def _servir(p: Pilote, cameras: dict) -> None:
    from lerobot.cameras.utils import make_cameras_from_configs

    from .hote import servir

    print("Nano écoute. Entrée : reprendre après un arrêt. x, puis Entrée : finir et replier.", flush=True)

    fin = threading.Event()

    def entree() -> bool:
        if not select.select([sys.stdin], [], [], 0)[0]:
            return False
        ligne = sys.stdin.readline()
        if ligne.strip().lower() == "x":
            fin.set()
        return bool(ligne) and not fin.is_set()

    with contextlib.suppress(KeyboardInterrupt):  # Ctrl-C ends it the same way
        servir(p, make_cameras_from_configs(cameras), fin, reprise=entree)


REDIT = 10.0  # s
RIEN = "la touche « {} » ne fait rien. Flèches, v b : la base. r f, t g, y h, u j, i k, o l : le bras. Espace, Entrée, x"


def piloter(commande, pose, viser, reprendre, situation, dire=print) -> None:
    """The person's loop. A stop never ends it: it says why, and waits for Enter."""
    cible, dit, vu, dernier, bougeait, fige, etait = pose(), "", 0.0, ("", 0.0), False, False, False
    while True:
        commande.commandes.clear()
        voulue, base = commande.lire(cible, 1 / CADENCE)
        if "x" in commande.commandes:
            return
        arret, alerte = situation()
        if inconnues := [c for c in commande.commandes if c not in " \n" and c.isprintable()]:
            dire("\r" + RIEN.format(inconnues[0]))
        if etait and not arret and not fige:
            dire("\rNano a repris.")
        etait = bool(arret or fige)
        texte = ("espace : tout est arrêté" if fige and not arret else "") or arret or alerte
        quoi, t = re.sub(r"[\d,]+", "", texte), time.monotonic()  # other numbers in the same message: said again every ten seconds
        if quoi:
            vu = t
        if (quoi != dit and (quoi or t - vu > 3)) or (texte != dernier[0] and quoi and t - dernier[1] > REDIT):
            dit, dernier = quoi, (texte, t)
            if texte:
                dire(f"\r{texte}" + ("  [Entrée pour reprendre]" if arret or fige else ""))
        try:
            if "\n" in commande.commandes and (arret or fige):
                fige = False
                if arret:
                    reprendre()
                cible = {**pose(), "j7": cible["j7"]}  # the opening asked for, not the measured one: a glass stays held
            elif arret:
                cible = {**pose(), "j7": cible["j7"]}
            else:
                fige = fige or " " in commande.commandes
                ici, bouge = pose(), any(abs(voulue[j] - cible[j]) > 1e-6 for j in AVANCE)
                if fige or (bougeait and not bouge):
                    cible = {**voulue, **{j: ici[j] for j in AVANCE}}  # key released: here, not where the order had run ahead
                else:
                    cible = {**voulue, **{j: min(ici[j] + a, max(ici[j] - a, voulue[j])) for j, a in AVANCE.items()}}
                bougeait = bouge and not fige
                viser(cible, (0.0, 0.0, 0.0) if fige else base)
        except NanoErreur as e:
            if str(e) not in (arret, situation()[0]):  # stopped in between: the next turn says it, once
                dire(f"\r{e}")
        time.sleep(1 / CADENCE)


def _piloter_a_distance(commande, adresse: str) -> None:
    import json

    import zmq

    from .hote import PORT_MESURES, PORT_ORDRES
    from .robot import CLES, de_lerobot, vers_lerobot

    contexte = zmq.Context()
    ordres, mesures = contexte.socket(zmq.PUSH), contexte.socket(zmq.PULL)
    ordres.setsockopt(zmq.CONFLATE, 1), mesures.setsockopt(zmq.RCVHWM, 2)
    ordres.connect(f"tcp://{adresse}:{PORT_ORDRES}"), mesures.connect(f"tcp://{adresse}:{PORT_MESURES}")
    if not mesures.poll(5000):
        raise NanoErreur(f"✗ Nano ne répond pas à {adresse} → un autre ordinateur le pilote déjà ? Arrête-le, attends cinq secondes. Sinon, lance nano-s --reseau sur le Raspberry Pi")
    vue, vu = json.loads(mesures.recv_multipart()[0]), time.monotonic()
    moi, premier = os.urandom(4).hex(), 0.0

    def situation() -> tuple[str, str]:
        nonlocal vue, vu
        while mesures.poll(0):
            vue, vu = json.loads(mesures.recv_multipart()[0]), time.monotonic()
        if time.monotonic() - vu > 1:
            return "le réseau est coupé : Nano s’est arrêté, son bras tient → attends qu’il revienne", ""
        if premier and time.monotonic() - premier > 1.5 and vue.get("qui") not in ("", moi):
            return "un autre programme de cet ordinateur conduit déjà Nano, tes touches ne font rien → ferme-le (x), puis relance celui-ci", ""
        return vue["arret"], vue["alerte"]

    def envoyer(ordre: dict) -> None:
        nonlocal premier
        premier = premier or time.monotonic()
        with contextlib.suppress(zmq.Again):
            ordres.send_string(json.dumps({**ordre, "qui": moi}), zmq.NOBLOCK)

    def pose() -> dict:
        return de_lerobot({c: vue[c] for c in CLES.values()})[0]

    if "envers" not in vue:
        raise NanoErreur("✗ les deux ordinateurs n’ont pas la même version → copie le même dossier nano_s sur les deux")
    commande.envers = vue["envers"]
    commande.ouvrir()
    print(commande.aide)
    try:
        piloter(commande, pose, lambda q, b: envoyer(vers_lerobot(q, b)), lambda: envoyer({**vers_lerobot(pose(), (0, 0, 0)), "reprendre": 1}), situation)
    finally:
        commande.fermer()
        contexte.destroy(linger=0)


# ---- the virtual Nano
@contextlib.contextmanager
def virtuel(calibre: bool = True) -> Iterator[Lire]:
    """A simulated Nano behind false ports, and a hand that does what is asked. Not calibrated: upright on its rods, held by
    hand, and the command says what one would see."""
    from . import origine
    from .virtuel.bus import NanoVirtuel
    from .virtuel.main import Main

    with NanoVirtuel(pose="replie" if calibre else "repos") as n:
        origine.DOSSIER = n.dossier / "calibration"  # beside the real one, never over it
        if calibre:
            Fichier().ecrire(n.calibration())
        main = Main(n, tient=not calibre)

        def lire(question: str) -> str:
            if vu := main.voir(question):
                print(f"[faux Nano] Tu vois : {vu}.")
            reponse = input(f"[faux Nano] {question}")
            main.faire(question)
            return reponse

        yield lire
