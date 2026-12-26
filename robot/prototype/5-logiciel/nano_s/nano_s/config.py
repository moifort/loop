"""Everything that describes Nano, in one place. Change a motor, a reduction, a limit or a speed here and nowhere else.

Angles in degrees, at the joint, zero and direction of the 3D model: all at 0, the S is up and the arm level, forward.
"""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ModeleServo:
    numero: int | None  # what register 3 answers; None: Feetech does not publish it, nano-check reads it on the first one
    calage: float  # stall torque, N·m at 12 V
    nominal: float  # rated torque, N·m
    a_vide: float  # no-load speed, rad/s
    courant: float  # stall current, A
    v_max: float  # V
    t_max: int  # °C, the servo lets go above


# Manufacturer's sheets: feetech/fiches/*.pdf for the ST-3215-C018 and ST-3200-C001, Feetech wiki for the ST-3250-C001.
SERVOS = {
    "sts3215": ModeleServo(777, 2.94, 0.98, 4.71, 2.7, 12.6, 70),
    "sts3250": ModeleServo(2825, 4.90, 1.57, 7.87, 4.2, 12.6, 70),
    "st3200": ModeleServo(None, 19.6, 6.54, 3.98, 11.3, 12.6, 80),
}


@dataclass(frozen=True)
class Axe:
    cle: str  # LeRobot name, the one of LeKiwi's arm
    id: int
    modele: str
    reduction: float  # turns of the servo for one turn of the joint
    mini: float
    maxi: float
    repere: float  # angle of the joint on its assembly mark, where it is calibrated
    vitesse: float  # top speed, °/s
    couple: float  # most this joint ever gives, blocked dead included, N·m at the output: what the printed parts take
    ampere: float  # most its plug and the battery's wires take, A (10-contre-electricite)
    sens_plus: str  # what a positive move looks like, asked during the calibration
    strict: bool = False  # blocked dead, it breaks a part: its ceiling holds whatever its speed, and with a full battery

    @property
    def limite(self) -> int:
        """The lower of the two, in thousandths of the stall torque: the unit of the servo's register. That register is a
        share of the battery's voltage: a strict ceiling counts it full."""
        s = SERVOS[self.modele]
        sortie = s.calage * self.reduction * (RENDEMENT if self.multitour else 1) * (PLEIN / 12 if self.strict else 1)
        return int(1000 * min(self.couple / sortie, self.ampere / s.courant))

    @property
    def multitour(self) -> bool:
        """The servo turns more than once: its encoder alone does not say where the joint is."""
        return self.reduction > 1


BLOC = 64 / 14  # the planetary of J1 to J3: sun 14, planets 18, ring 50. One turn of the servo is 79° at the joint
RENDEMENT = 0.9  # of that block. Estimated
PLEIN = 12.6  # V, battery full: the most torque a given register value can mean

AXES = {
    # J1 stops at -90°: at -180° and +180° the robot looks the same but its cables are one turn apart.
    # Ceilings of J1 to J3 (16-contre-structure, 26 Dec.): with J2 or J3 blocked dead at full torque, S2-2 and S3-1 break (0.75
    # and 0.64 of what they stand). At 20 N·m they stand 1.4 and 1.9 times that. J1: 24, what S1 and the cradle stand.
    # Needed with 500 g in the hand: 20, 15.6 and 12. What the register means in N·m on a real ST-3200 is not measured yet.
    # J4 needs 5.7 N·m at worst, friction included: a quarter more, and never above, since the forearm is the weak part (16, 26 Dec., 8 h 30). J6 needs 0.8 with a plate held
    # by its edge: 1.5, half of what breaks the wrist (etudes/besoins_j4_j6.py).
    "j1": Axe("arm_tilt", 1, "st3200", BLOC, -90, 180, 0, 15, 24, 5, "le haut du S penche vers la droite de Nano", True),
    "j2": Axe("arm_shoulder_pan", 2, "st3200", BLOC, -110, 110, 0, 30, 20, 5, "le bras part vers la droite de Nano", True),
    "j3": Axe("arm_shoulder_lift", 3, "st3200", BLOC, -80, 113, 60, 20, 20, 3.5, "le bras descend", True),
    "j4": Axe("arm_elbow_flex", 4, "st3200", 1, -140, 50, -120, 45, 7.2, 4, "l’avant-bras descend", True),
    "j5": Axe("arm_wrist_flex", 5, "sts3250", 1, -100, 95, 0, 60, 2.5, 3, "la main descend"),
    "j6": Axe("arm_wrist_roll", 6, "sts3215", 1, -180, 140, 0, 90, 1.5, 3, "le dessus de la main part vers la gauche", True),
    "j7": Axe("arm_gripper", 7, "sts3215", 1, 0, 80, 0, 120, 1.03, 3, "la pince s’ouvre"),
}
PINCE_TIENT = 200  # thousandths: what the gripper keeps once it has closed on something at 350 (07-jumeau: heat)
NOMS = {
    "j1": "J1 (bas du S)", "j2": "J2 (haut du S, rotation)", "j3": "J3 (épaule)", "j4": "J4 (coude)", "j5": "J5 (poignet)",
    "j6": "J6 (rotation de la main)", "j7": "J7 (pince)", "roue_avg": "la roue avant gauche", "roue_avd": "la roue avant droite",
    "roue_arg": "la roue arrière gauche", "roue_ard": "la roue arrière droite",
}  # fmt: skip
REPERES = {  # how the joint is held on its mark for the calibration: 0.1 to 0.3° from J1 to J5, 0.5° at J6 (calculated)
    "j1": "S debout, tige de 4 mm dans le trou de J1", "j2": "bras vers l’avant, tige de 4 mm dans le trou de J2",
    "j3": "bras baissé, clé de 2,5 mm couchée dans les deux rainures de J3",
    "j4": "avant-bras replié vers le haut, clé dans les rainures de J4",
    "j5": "main droite dans l’axe de l’avant-bras, clé dans les rainures de J5",
    "j6": "caméra au-dessus, clé dans les rainures de J6", "j7": "pince fermée, sans forcer",
}  # fmt: skip


@dataclass(frozen=True)
class Roue:
    id: int
    sens: int  # +1 on the left, -1 on the right: the motors face each other
    modele: str = "sts3215"


ROUES = {
    "roue_avg": Roue(8, 1),
    "roue_avd": Roue(9, -1),
    "roue_arg": Roue(10, 1),
    "roue_ard": Roue(11, -1),
}
RAYON_ROUE, DEMI_EMPATTEMENT, DEMI_VOIE = 0.048, 0.250, 0.102  # m, from the frozen 3D
VITESSE_ROUE = 3.8  # rad/s, 80 % of the no-load speed: 0.18 m/s, under the 0.3 allowed with the S up
ACCEL_BASE = 0.3  # m/s²: half a second to stop from 0.15 m/s. The braking margin allows 0.5

POSES = {
    "repos": dict(j1=0, j2=0, j3=60, j4=-120, j5=0, j6=0, j7=26),
    "replie": dict(j1=180, j2=0, j3=113, j4=-129.2, j5=-100, j6=-80, j7=0),  # between the foot of the S and S3-2 (07-jumeau)
    "sol": dict(j1=180, j2=40, j3=69, j4=-88, j5=-71, j6=0, j7=26),  # S lying, hand 30 cm above the floor, looking down
}
# From folded to rest, checked on the exact solids (etudes/verifie_depliage.py). Folding goes the other way: the arm and the
# wrist first, then J1 alone. With J5 at -94 instead of -100, the palm would enter the foot of the S at the end.
DEPLIAGE = [
    POSES["replie"],
    {**POSES["replie"], "j1": 0},
    POSES["repos"],
]
# To pick up from the floor the S stays down: up, the hand stops 37 cm above it. J2 first swings the folded arm out, to the
# left, then the arm opens (etudes/verifie_sol.py).
SORTIE = [
    POSES["replie"],
    {**POSES["replie"], "j2": POSES["sol"]["j2"]},
    POSES["sol"],
]
SOL_MAX = 65  # mm, the widest object the hand takes from above on the floor (07-jumeau): 70 stays there
ARRIVEE = 0.5  # °, how close to each of these poses J1 to J6 must be before the next: with J5 1° short, a bent arm touches
PRISE_JEU = 12.0  # mm left between the object and the fixed jaw on arrival: the moving jaw does the rest (07-jumeau)

CADENCE = 50  # Hz, control loop
ALLURE = 0.5  # share of the top speeds: the motors are cool, and a dead stop stays under 13.1 V (05-electricite)
ALLURE_LENTE = 0.3  # until the arm has joined its target, after any stop
RAMPE = 0.5  # s to reach the top speed, and to leave it: unfolded, Nano sways at 2 Hz (02-structure)
# Rising and folding, somebody may be in the way of the S. Each joint gets what the weight and its own friction ask along the
# path, and a quarter more. Twice its usual lag (etudes/trajet.py, virtual), half its speed, or an unexplained effort: Nano
# stops and goes back a little.
TRAJET, ELAN, FROTTE = 1.25, 3.0, 0.05  # and 3 N·m at least, to set the arm going; friction: share of the stall torque, estimated
RETARD_LIBRE = {"j1": 1.6, "j2": 3.2, "j3": 1.6, "j4": 1.6, "j5": 2.6, "j6": 2.0, "j7": 90.0}  # °, at half speed; in proportion above. The hand may stay on what it holds
EFFORT = 5.0  # N·m, more than the weight and the friction explain at J1: 50 N at 10 cm from the axis
HEURT, RECUL = 0.06, 0.8  # s of it before stopping; how far back in time the arm returns
RETARD_MAX = 12.0  # ° between the order and the joint for half a second: something is in the way
SILENCE = 0.5  # s without an order: the wheels stop, the arm holds
MARGE_SOI = 15.0  # mm kept between the arm and the rest of Nano
TIEDE, CHAUD = 50, 60  # °C: slow down from the first, stop at the second. PETG softens from 65 °C (04-terrain)
ROULE, ROULE_PART = 90.0, 0.3  # s the wheels may turn in a row, then the share of the time: sideways, 60 °C in 2 min (07)
JEU_J2 = 1.2  # °, more than the play of its gearbox: J2 always ends its moves in the same direction
FLECHE = 1.0  # lift the hand by what Nano gives under its weight (fleche.py). 0: do not. 1.2: 20 % more, PETG creeps
ZERO = 0.2  # °, between two readings of a mark: beyond, one Nano in twenty touches itself once folded (07-jumeau)
COUPLE_REVEIL = 200  # thousandths written in EEPROM: torque limit of a servo that has just been powered

# The battery, three lithium-ion cells straight on the motors (05-electricite, v2). Volts read by the servos.
CHARGE = {12.6: 100, 12.0: 80, 11.4: 50, 11.0: 25, 10.8: 15, 9.6: 0}  # V at rest: % left. Usual curve, estimated
TENSION_LENTE, TENSION_CHARGE = 11.0, 10.8  # at rest: half speed, then back to the charger
TENSION_MINI = 8.5  # under load, at any servo
COURANT_MAX = 15.0  # A, sum of the servos: what the battery gives for long
COURANT_BRAS = 8.0  # A, arm alone: it is forcing, the wheels wait. Their two peaks together would switch off the hub
BRIDE_MIN = 0.6  # share of its torque a joint always keeps: at 0.3, a servo that reads twice its current would drop the arm
COURANT_LU = {"sts3215": 1.0, "sts3250": 1.0, "st3200": 1.0}  # what register 69 says, over the sheet's current for the same
# torque. Not published for the ST-3200: nano-essai-levier tenir, then nano-calibrer --verifier, tell what to write here
COURANT_ROUES = 3.8  # A, the four wheels together, blocked included: under their 5 A fuse, their servo board takes 6 at most
COURANT_REPOS = 4.0  # A: under this sum, the battery counts as resting
PROTEGE = 8 | 32  # register 19: the servo lets go by itself on overcurrent and overload. The AWG 22 wires of J2 to J4 count on it
BOUTON, RELAIS = 23, 24  # GPIO: open contact = emergency stop pressed; high = the wheels have power

CHARGE_MAX = 0.5  # kg in the hand. The driver never knows what it holds: no pose may ask more than a joint's ceiling with it
LOURD = 1.06  # 16-contre-structure finds 27.7 N·m at J1 where the masses below give 26.1: screws and cables
# Masses above each joint, kg and mm from the joint in the link's frame. Estimated (banc/historique.csv).
MASSES = {
    "s2": [(0.537, (-168, 0, 92)), (0.56, (-261, 0, 200))],
    "s3": [(0.593, (83, 0, 158))],
    "bras": [(0.56, (0, 0, 0)), (0.284, (190, 0, 0)), (0.21, (370, 0, 0))],
    "avant_bras": [(0.162, (170, 0, 0)), (0.0745, (340, 0, 0))],
    "poignet": [(0.09, (30, 0, 0))],
    "main": [(0.28, (100, 0, 0))],
}


def _verifie() -> None:
    ids = [m.id for m in (*AXES.values(), *ROUES.values())]
    assert len(set(ids)) == len(ids), "deux moteurs ont le même identifiant"  # noqa: S101
    for j, a in AXES.items():
        assert a.vitesse * a.reduction < math.degrees(SERVOS[a.modele].a_vide), f"{j} : vitesse hors de portée du servo"  # noqa: S101
        assert a.maxi - a.mini < 360, f"{j} : au-delà d’un tour, deux poses se confondent"  # noqa: S101
        assert (a.maxi - a.mini) * a.reduction < 7 * 360, f"{j} : le servo compte sept tours au plus"  # noqa: S101
        assert not a.multitour or a.limite != COUPLE_REVEIL, f"{j} : limite de couple réservée au réveil"  # noqa: S101


_verifie()
