"""One servo and a printed lever at the edge of a table (15-essais, tests E3 to E6): hold a load, go to and fro, hit a stop.
Written by 15-essais. It ends with OUI or NON, lets go above 65 °C and leaves a CSV journal, one line per reading."""

import argparse
import csv
import math
import time
from pathlib import Path

from .config import BLOC, RENDEMENT, SERVOS
from .diagnostic import Defaut, bon_modele, cartes, echelle
from .essai_servo import _Unique
from .moteurs import Moteurs, NanoErreur
from .outils import Lire, proprement, seul

BRAS, NU = 0.2865, 0.10  # m from the shaft to the hook; N·m of the bare lever
PAS = 4096 / 360  # steps per degree
TROP_CHAUD, GLISSE = 65, 2.0  # °C and °: beyond, the servo gives up and says so


class Trop(Exception):
    pass


class Banc:
    """The servo behind its lever. Angles are the lever's, from where it was taken."""

    def __init__(self, port: str, id: int, modele: str, bloc: bool, kg: float, lire: Lire, dire):
        self.nom, self.modele, self.lire, self.dire = modele, SERVOS[modele], lire, dire
        self.i = BLOC if bloc else 1.0
        couple = kg * 9.81 * BRAS + NU
        au_servo = couple / self.i / (RENDEMENT if bloc else 1)
        if au_servo > 0.5 * self.modele.calage:
            raise NanoErreur(f"✗ {couple:.1f} N·m, c’est plus de la moitié du blocage de ce servo → accroche moins lourd")
        self.limite = max(150, min(700, round(1000 * 1.6 * au_servo / self.modele.calage)))
        self.au_servo = au_servo
        dire(f"  {couple:.1f} N·m au levier, {au_servo:.2f} au servo : {100 * au_servo / self.modele.nominal:.0f} % de son nominal. Couple limité à {self.limite / 10:.0f} % du blocage.")
        self.moteurs = Moteurs(port, {"s": _Unique(id, modele)}).ouvrir()
        self.moteurs.regler("s", {"Operating_Mode": 0, "Phase": 28, "Min_Position_Limit": 0, "Max_Position_Limit": 0, "Max_Torque_Limit": 200, "Homing_Offset": 0})
        self.moteurs.oublier_tours("s")
        self.lignes: list[tuple] = []  # s, °, °C, V, A, alarms

    def _ecris(self, registre: str, valeur: int) -> None:
        self.moteurs.ecris(registre, "s", valeur)

    def prendre(self, vitesse: float, allure: float = 0.0, plafond: int = 790) -> None:
        """Torque on where the lever is: no jump. `vitesse`: °/s of the lever. `allure`: what speed eats of the torque limit."""
        self.moteurs.disable_torque("s", num_retry=2)
        self._ecris("Torque_Limit", 150)
        self.zero = self.moteurs.lis("Present_Position", "s")
        self._ecris("Goal_Velocity", round(vitesse * self.i * PAS)), self._ecris("Acceleration", 50), self._ecris("Goal_Position", self.zero)
        self.moteurs.enable_torque("s", num_retry=2)
        self._ecris("Torque_Limit", min(plafond, self.limite + round(1000 * allure)))
        self.t0 = time.monotonic()

    def aller(self, degres: float) -> None:
        self._ecris("Goal_Position", self.zero + round(degres * self.i * PAS))

    def etat(self, vise: float | None = 0.0):
        """Lever angle and servo state, noted in the journal. `vise`: where the lever should be, None while it moves."""
        e = self.moteurs.etats(3)["s"]
        a = (e.pas - self.zero) / PAS / self.i
        self.lignes.append((round(time.monotonic() - self.t0, 2), round(a, 3), e.temperature, e.tension, round(abs(e.courant), 3), e.alarmes))
        if e.temperature >= TROP_CHAUD:
            raise Trop(f"{e.temperature} °C : le servo est trop chaud")
        if e.alarmes & ~1:
            raise Trop(f"le servo signale : {e.alarme}")
        if vise is not None and abs(a - vise) > GLISSE:
            raise Trop(f"le levier a glissé de {abs(a - vise):.1f}°")
        return a, e

    def finir(self, nom: str) -> None:
        f = Path(f"essai-{nom}-{time.strftime('%Hh%M%S')}.csv").resolve()
        with f.open("w", newline="") as o:
            w = csv.writer(o, delimiter=";")
            w.writerow(("seconde", "degres", "temperature", "volts", "amperes", "alarmes")), w.writerows(self.lignes)
        self.dire(f"  journal : {f}")
        self.lire("  Soutiens le levier et pose le seau par terre, puis Entrée : le servo va lâcher. ")
        self.moteurs.disable_torque("s", num_retry=5)
        self.moteurs.disconnect(disable_torque=False)


def juge(dire, quoi: str, mesure: str, bon: bool, sinon: str) -> bool:
    dire(f"{'✓' if bon else '✗'} {quoi} : {mesure}" + ("" if bon else f" → {sinon}"))
    return bon


def pente(lignes: list[tuple], duree: float) -> float:
    """°C per minute over the last `duree` seconds."""
    fin = [ligne for ligne in lignes if ligne[0] >= lignes[-1][0] - duree]
    mt, mv = (sum(ligne[k] for ligne in fin) / len(fin) for k in (0, 2))
    d = sum((ligne[0] - mt) ** 2 for ligne in fin)
    return 60 * sum((ligne[0] - mt) * (ligne[2] - mv) for ligne in fin) / d if d else 0.0


def tenir(b: Banc, minutes: float, rythme: float = 1.0) -> bool:
    b.prendre(20)
    prochain, bon = 0, True
    try:
        while (t := time.monotonic() - b.t0) < 60 * minutes:
            a, e = b.etat()
            if t >= prochain:
                b.dire(f"  {t / 60:5.1f} min   {e.temperature} °C   {abs(e.courant):.2f} A   {e.tension:.1f} V   levier à {a:+.2f}°")
                prochain += 60
            time.sleep(rythme)
    except Trop as x:
        b.dire(f"✗ {x}, après {(time.monotonic() - b.t0) / 60:.1f} min")
        bon = False
    chaud, p = max(ligne[2] for ligne in b.lignes), pente(b.lignes, min(600, 20 * minutes))
    courant = sum(ligne[4] for ligne in b.lignes) / len(b.lignes)
    depart = sum(ligne[1] for ligne in b.lignes[:5]) / len(b.lignes[:5])
    derive = max(abs(ligne[1] - depart) for ligne in b.lignes)
    if b.au_servo > 0.05 * b.modele.calage and (faux := echelle(b.nom, courant, b.au_servo)):
        b.dire(faux)  # not a fault of the servo: Feetech does not publish the scale of the ST-3200
    if bon and b.i == 1 and b.au_servo > 0.15 * b.modele.calage and (faux := peser(b)):  # lighter, the friction hides the rest
        b.dire(faux)
    return all([
        bon,
        juge(b.dire, "température la plus haute", f"{chaud} °C", chaud < 60, "plan B : Neugart à J1, 300 g au lave-vaisselle"),
        juge(b.dire, "elle se stabilise", f"{p:+.2f} °C par minute à la fin", p < 0.15, "prolonge l’essai de 30 min avant de juger"),
        juge(b.dire, "le levier ne bouge pas", f"{derive:.2f}°", derive < 0.5, "arbre mal serré, ou servo qui faiblit"),
        juge(b.dire, "courant moyen", f"{courant:.2f} A", courant <= 3.0, "la prise 5264 admet 3 A : refais-la en AWG 22, ou baisse la charge"),
    ])  # fmt: skip


def peser(b: Banc) -> str:
    """What the torque limit is worth in N·m, on a load that is known: lowered until the lever gives way, then raised until it
    climbs back. Friction helps to hold and hinders to climb: the middle of the two is the motor alone."""
    depart, limite, bas = b.etat(None)[0], b.limite, 0.0

    def ecart() -> float:
        b._ecris("Torque_Limit", limite)
        time.sleep(0.15)
        return abs(b.etat(None)[0] - depart)

    while ecart() < 0.5 and limite > 60:
        limite -= 10
    cede = limite
    while (e := ecart()) > bas - 0.3 and limite < b.limite:
        limite, bas = limite + 10, max(bas, e)
    monte, volts = limite, b.etat(None)[1].tension
    b._ecris("Torque_Limit", b.limite)
    if cede <= 60 or monte >= b.limite:
        return "✗ la limite de couple ne se mesure pas : le levier ne cède pas, ou ne remonte pas → repèse la charge, recommence"
    vrai = b.au_servo / ((cede + monte) / 2000 * volts / 12)
    b.dire(f"  limite de couple : cède à {cede}, remonte à {monte} millièmes. Couple de blocage réel : {vrai:.1f} N·m, {b.modele.calage} sur la fiche")
    if abs(vrai / b.modele.calage - 1) < 0.15:
        return ""
    return str(Defaut(f"les plafonds de couple sont faux de {100 * abs(vrai / b.modele.calage - 1):.0f} %", f"écris {vrai:.1f} à la place de {b.modele.calage} pour {b.nom} dans SERVOS, dans config.py : ils suivront", grave=False))


def va(b: Banc, fois: int, degres: float, allure: float = 0.5) -> bool:
    v = allure * math.degrees(b.modele.a_vide) / b.i
    b.prendre(v, allure)
    passages, bon = [], True
    try:
        for k in range(2 * fois):
            but, fin, vus = degres * (k % 2 - 0.5), time.monotonic() + 3 * degres / v + 2, []
            b.aller(but)
            while time.monotonic() < fin:
                a, e = b.etat(None)
                vus.append(abs(e.courant))
                if abs(a - but) < 1.0:
                    break
                time.sleep(0.02)
            else:
                raise Trop(f"le levier s’arrête à {a:.0f}° au lieu de {but:.0f}°")
            milieu = vus[len(vus) // 4 : 3 * len(vus) // 4 + 1]
            passages.append((k % 2, sum(milieu) / max(1, len(milieu))))
    except Trop as x:
        b.dire(f"✗ {x}, au passage {k + 1}")
        bon = False
    sens = [[c for w, c in passages[2:] if w == s] for s in (0, 1)]
    if all(sens):
        petit, grand = sorted(sum(c) / len(c) for c in sens)
        b.dire(f"  courant : {petit:.2f} A dans un sens, {grand:.2f} dans l’autre. À noter")
    chaud, volts = (max(ligne[k] for ligne in b.lignes) for k in (2, 3))
    bon &= juge(b.dire, "tension la plus haute", f"{volts:.1f} V", volts <= 13.8, "rampe plus longue : les petits servos lâchent à 14 V")
    return bon and juge(b.dire, f"{fois} allers-retours", f"{chaud} °C au plus", chaud < 60, "pauses plus longues ; note le temps avant 60 °C")


def arrets(b: Banc, fois: int, degres: float, allure: float = 0.35) -> bool:
    """The lever starts `degres` before a wooden stop and hits it at speed: it is asked to go 5° beyond."""
    v = allure * math.degrees(b.modele.a_vide) / b.i
    b.prendre(v, allure, 400)  # 40 % of the stall torque: 32 N·m behind the gears, a third more than J1 may give in the robot (24)
    chocs, bon = [], True
    try:
        for k in range(fois):
            b.aller(degres + 5)
            fin, a = time.monotonic() + (degres + 5) / v + 1.5, -99.0
            while time.monotonic() < fin:
                avant, a = a, b.etat(None)[0]
                time.sleep(0.02)
                if a > degres / 2 and abs(a - avant) < 0.05:
                    break
            chocs.append(a)
            b.aller(0)
            fin = time.monotonic() + degres / v + 3
            while abs(b.etat(None)[0]) > 1 and time.monotonic() < fin:
                time.sleep(0.02)
    except Trop as x:
        b.dire(f"✗ {x}, au choc {k + 1}")
        bon = False
    if len(chocs) < 2 or max(chocs) > degres + 4:
        b.dire("✗ le levier n’a pas rencontré la cale → rapproche-la et recommence")
        return False
    d = abs(sum(chocs[-3:]) / len(chocs[-3:]) - sum(chocs[:3]) / len(chocs[:3]))
    return bon and juge(b.dire, f"{fois} arrêts brusques, la cale est retrouvée au même angle", f"{d:.2f}° d’écart", d < 0.3, "une dent, l’arbre ou une vis a bougé : ouvre et regarde à la loupe")


def main(argv: list[str] | None = None, lire: Lire = input) -> int:
    p = argparse.ArgumentParser(description="Essaie un servo au levier : il tient une charge, fait des allers-retours, ou tape une cale. Essais E3 à E6 du plan.")
    p.add_argument("essai", choices=("tenir", "va", "arrets"))
    p.add_argument("--kg", type=float, required=True, help="masse accrochée au bout du levier")
    p.add_argument("--minutes", type=float, default=30, help="pour tenir")
    p.add_argument("--fois", type=int, default=20, help="pour va et arrets")
    p.add_argument("--degres", type=float, default=20, help="pour va et arrets")
    p.add_argument("--bloc", action="store_true", help="le bloc réducteur est monté")
    p.add_argument("--servo", choices=SERVOS, default="st3200")
    p.add_argument("--allure", type=float, help="part de la vitesse à vide : 0,5 si tu ne dis rien, 0,35 pour arrets")
    a = p.parse_args(argv)
    with proprement():
        lire("Chaise serrée par deux serre-joints, seau à 10 cm du sol, personne dessous, lunettes sur le nez. Mets le levier à l’horizontale, tenu à la main, puis Entrée : ")
        port, _, id, numero = seul(cartes())
        bon_modele(a.servo, numero)
        b = Banc(port, id, a.servo, a.bloc, a.kg, lire, print)
        try:
            bon = dict(
                tenir=lambda: tenir(b, a.minutes),
                va=lambda: va(b, a.fois, a.degres, a.allure or 0.5),
                arrets=lambda: arrets(b, a.fois, a.degres, a.allure or 0.35),
            )[a.essai]()
        except KeyboardInterrupt:
            print("\nArrêté avant la fin.")
            bon = False
        finally:
            b.finir(a.essai)
        print("OUI : essai réussi." if bon else "NON : lis « Non » sous cet essai, dans le plan.")
        return int(not bon)
