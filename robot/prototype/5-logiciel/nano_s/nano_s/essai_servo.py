"""What this software believes of a Feetech servo, tried on the first real one, alone and free on a table.

The virtual servos were built on the same beliefs, taken from the maker's pages: they cannot contradict them. A real servo
can. Every line says what was measured, and what to change if it is not what was expected."""

import argparse
import math
import time
from pathlib import Path

from .config import SERVOS
from .diagnostic import PANNES, bon_modele, cartes
from .moteurs import Moteurs, NanoErreur
from .outils import Lire, proprement, seul
from .pilote import PAS_S


class _Unique:
    def __init__(self, id: int, modele: str):
        self.id, self.modele = id, modele


def essayer(port: str, id: int, modele: str, lire: Lire = input, dire=print) -> list[str]:
    """Returns the beliefs that turned out wrong."""
    b = Moteurs(port, {"s": _Unique(id, modele)}).ouvrir()
    faux: list[str] = []

    def lis(r: str) -> int:
        return b.lis(r, "s")

    def ecris(r: str, v: int) -> None:
        b.ecris(r, "s", v)

    def juge(quoi: str, mesure, bon: bool, sinon: str) -> None:
        dire(f"{'✓' if bon else '✗'} {quoi} : {mesure}" + ("" if bon else f"   (pour qui corrige : {sinon})"))
        if not bon:
            faux.append(quoi)

    def aller(pas: int, delai: float = 12) -> tuple[int, float]:
        """Move by so many steps; what the servo reports at the end, and its mean speed over the middle of the way."""
        depart = lis("Present_Position")
        ecris("Goal_Position", depart + pas)
        vus, fin = [], time.monotonic() + delai
        while time.monotonic() < fin and (not vus or abs(vus[-1][1] - depart - pas) > 30):
            vus.append((time.monotonic(), lis("Present_Position")))
        milieu = [v for v in vus if 0.3 < (v[1] - depart) / pas < 0.8]
        return vus[-1][1] - depart, abs((milieu[-1][1] - milieu[0][1]) / (milieu[-1][0] - milieu[0][0])) if len(milieu) > 2 else 0.0

    try:
        dire(f"  modèle {lis('Model_Number')}, micrologiciel {lis('Firmware_Major_Version')}.{lis('Firmware_Minor_Version')} : à noter")
        usine = {r: lis(r) for r in ("Phase", "Unloading_Condition", "Max_Temperature_Limit", "Max_Voltage_Limit", "Min_Voltage_Limit", "Protection_Current")}
        dire(f"  réglages d’usine : {', '.join(f'{r} {v}' for r, v in usine.items())} : à noter")
        b.regler("s", {"Operating_Mode": 0, "Phase": 28, "Min_Position_Limit": 0, "Max_Position_Limit": 0, "Max_Torque_Limit": 200, "Homing_Offset": 0})
        b.oublier_tours("s")
        b.disable_torque("s", num_retry=2)
        ecris("Goal_Position", lis("Present_Position"))
        juge("écrire l’objectif remet le couple", lis("Torque_Enable"), lis("Torque_Enable") == 1, "sans gravité, le pilote écrit aussi le couple")

        ecris("Torque_Limit", 700), ecris("Acceleration", 254), ecris("Goal_Velocity", 1000)
        fait, v = aller(4900)
        juge("il compte au-delà d’un tour", f"{fait} pas pour 4900", abs(fait - 4900) < 60, "J1 à J3 ne marcheront pas : relis les registres 9, 11 et 18")
        juge("la vitesse se demande en pas par seconde", f"{v:.0f} pour 1000", 850 < v < 1150, "revois le registre 18 dans pilote.reglages")
        b.disable_torque("s", num_retry=2), b.oublier_tours("s")
        juge("il oublie ses tours quand on le demande", lis("Present_Position"), 0 <= lis("Present_Position") < 4096, "après un arrêt bras poussé à la main, coupe toujours le courant avant de reprendre")
        ecris("Goal_Position", lis("Present_Position")), aller(4900)
        ecris("Torque_Limit", 300), ecris("Goal_Velocity", 0)
        attendue = 0.3 * SERVOS[modele].a_vide * PAS_S
        _, v = aller(-4900)
        juge("la limite de couple bride aussi la vitesse", f"{v:.0f} pas/s, {attendue:.0f} au plus calculés", 0.5 * attendue < v < 1.15 * attendue, "revois elan dans pilote._ecrire_bras")

        t, rates = time.monotonic(), 0
        for _ in range(500):
            try:
                b.etats(0)
            except PANNES:
                rates += 1
        juge("500 lectures", f"{(time.monotonic() - t) * 2:.1f} ms chacune, {rates} ratée{'s' * (rates > 1)}", rates < 10, "câble ou masse : refais les prises")

        b.regler("s", {"Operating_Mode": 1, "Phase": 12})
        ecris("Torque_Limit", 700), ecris("Goal_Velocity", 1000), b.enable_torque("s", num_retry=2)
        time.sleep(0.5)
        ecris("Goal_Velocity", 0)
        time.sleep(0.5)
        v = b.etats(2)["s"].vitesse
        juge("en mode roue, la vitesse nulle arrête", f"{v} pas/s", abs(v) < 50, "DANGER : une roue à l’arrêt partirait à fond, revois le registre 18 dans pilote.reglages")
        b.regler("s", {"Operating_Mode": 0, "Phase": 28})

        # Not a belief but a question. In step mode an order is a distance: if a new one starts from here, a wheel fed with short
        # ones stops by itself when the orders stop, unplugged USB included. The driver could then drop its guardian.
        ecris("Goal_Velocity", 1000), b.regler("s", {"Operating_Mode": 3})
        ecris("Torque_Limit", 700), b.oublier_tours("s")
        depart = lis("Present_Position")
        for _ in range(10):
            ecris("Goal_Position", 1000)
            time.sleep(0.05)
        time.sleep(1.5)
        fait = lis("Present_Position") - depart
        dire(f"  mode pas : {fait} pas après dix ordres de 1000. " + ("Les roues pourraient s’arrêter seules : à noter, rien à faire" if 900 < fait < 3000 else "À noter, rien à faire"))
        b.regler("s", {"Operating_Mode": 0})

        ecris("Torque_Limit", 700), aller(4900)
        lire("  Coupe le courant du servo, remets-le, puis Entrée : ")
        juge("au réveil, le couple est coupé", lis("Torque_Enable"), lis("Torque_Enable") == 0, "DANGER : il bougera à l’allumage, n’en monte pas onze")
        juge("au réveil, la limite de couple redevient 200", lis("Torque_Limit"), lis("Torque_Limit") == 200, "le témoin de coupure ne vaut rien : confirme la pose à chaque démarrage")
        juge("au réveil, les tours sont oubliés", lis("Present_Position"), 0 <= lis("Present_Position") < 4096, "tant mieux : la confirmation de pose devient inutile")
        dire(f"  objectif au réveil : {lis('Goal_Position')} (le pilote écrit la position lue avant tout)")
    finally:
        b.disable_torque("s", num_retry=5)
        b.disconnect(disable_torque=False)
    return faux


def main(argv: list[str] | None = None, lire: Lire = input) -> None:
    a = argparse.ArgumentParser(description="Essaie un servo seul, libre sur une table, fixé par sa bride : dix minutes avant d’en monter onze.")
    a.add_argument("modele", choices=SERVOS)
    args = a.parse_args(argv)
    with proprement():
        lire("Un seul servo branché, rien sur son arbre, tenu dans un étau. Il va faire un tour et quart, trois fois. Entrée : ")
        port, _, id, numero = seul(cartes())
        bon_modele(args.modele, numero)
        journal = Path(f"essai-servo-{args.modele}-{time.strftime('%Hh%M%S')}.txt").resolve()

        def dire(ligne: str) -> None:
            print(ligne)
            with journal.open("a") as f:
                f.write(ligne + "\n")

        if faux := essayer(port, id, args.modele, lire, dire):
            raise NanoErreur(f"✗ {len(faux)} point{'s' * (len(faux) > 1)} ne se passe{'nt' * (len(faux) > 1)} pas comme prévu → ne va pas plus loin, ne commande pas les autres moteurs. Garde ce servo et envoie ce fichier : {journal}")
        print("Ce servo se comporte comme prévu. " + f"Vitesse à vide de la fiche : {math.degrees(SERVOS[args.modele].a_vide):.0f}°/s.")
