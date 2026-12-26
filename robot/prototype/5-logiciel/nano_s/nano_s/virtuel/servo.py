"""One Feetech STS servo as seen from the bus: registers, power, turn count, and the FT-SCS protocol.

Addresses, units and factory values come from the STS memory table of the Feetech wiki (read on 25 December 2026),
not from rustypot: a mistake in rustypot must show here. No physics: `mesurer` is fed by the simulated body.
"""

from functools import reduce

REGISTRES = {  # name: (address, size, sign bit)
    "firmware_major_version": (0, 1, None), "firmware_minor_version": (1, 1, None), "model_number": (3, 2, None),
    "id": (5, 1, None), "baud_rate": (6, 1, None), "return_delay_time": (7, 1, None), "response_status_level": (8, 1, None),
    "min_position_limit": (9, 2, None), "max_position_limit": (11, 2, None), "max_temperature_limit": (13, 1, None),
    "max_voltage_limit": (14, 1, None), "min_voltage_limit": (15, 1, None), "max_torque_limit": (16, 2, None),
    "phase": (18, 1, None), "unloading_condition": (19, 1, None), "led_alarm_condition": (20, 1, None),
    "p_coefficient": (21, 1, None), "d_coefficient": (22, 1, None), "i_coefficient": (23, 1, None),
    "protection_current": (28, 2, None), "angular_resolution": (30, 1, None), "homing_offset": (31, 2, 11),
    "operating_mode": (33, 1, None), "protective_torque": (34, 1, None), "protection_time": (35, 1, None),
    "overload_torque": (36, 1, None), "torque_enable": (40, 1, None), "acceleration": (41, 1, None),
    "goal_position": (42, 2, 15), "goal_time": (44, 2, None), "goal_velocity": (46, 2, 15), "torque_limit": (48, 2, None),
    "lock": (55, 1, None), "present_position": (56, 2, 15), "present_velocity": (58, 2, 15), "present_load": (60, 2, 10),
    "present_voltage": (62, 1, None), "present_temperature": (63, 1, None), "async_write_flag": (64, 1, None),
    "status": (65, 1, None), "moving": (66, 1, None), "present_current": (69, 2, 15),
}  # fmt: skip
USINE = dict(
    firmware_major_version=3, firmware_minor_version=10, id=1, response_status_level=1, max_position_limit=4095,
    max_temperature_limit=70, max_voltage_limit=140, min_voltage_limit=40, max_torque_limit=1000, phase=12,
    unloading_condition=44, led_alarm_condition=47, p_coefficient=32, d_coefficient=32, protection_current=511,
    angular_resolution=1, protective_torque=20, protection_time=200, overload_torque=80, lock=1, return_delay_time=250,
)  # fmt: skip
# 3200: invented. Feetech does not publish the model number of the ST-3200-C001.
MODELES = {"sts3215": 777, "sts3250": 2825, "st3200": 3200}
FIN_EEPROM = 40
TENSION, CODEUR, TEMPERATURE, COURANT, SURCHARGE = 1, 2, 4, 8, 32
DIFFUSION = 0xFE


def trame(id: int, code: int, donnees: bytes = b"") -> bytes:
    corps = bytes([id, len(donnees) + 2, code]) + donnees
    return b"\xff\xff" + corps + bytes([~sum(corps) & 0xFF])


class Servo:
    def __init__(self, id: int, modele: str, decalage: int = 0, sens: int = 1):
        """`decalage`, `sens`: how the horn was mounted, in encoder steps and direction. The driver has to find them."""
        self.modele, self.decalage, self.sens = modele, decalage, sens
        self.mem = bytearray(96)
        self.alimente = True
        self.pas = 0  # absolute steps of the output shaft, never forgotten by the shaft itself
        self.tours = 0  # turns the firmware does not know about, since the last power-up
        self.differe: tuple[int, bytes] | None = None
        self.nouvelle_consigne = False
        for nom, v in {**USINE, "id": id, "model_number": MODELES[modele]}.items():
            self.ecrire(nom, v)
        self.rom = bytes(self.mem[:FIN_EEPROM])

    # ---- registers
    def lire(self, nom: str) -> int:
        adresse, taille, signe = REGISTRES[nom]
        v = int.from_bytes(self.mem[adresse : adresse + taille], "little")
        return v if signe is None or not v >> signe & 1 else -(v & ~(1 << signe))

    def ecrire(self, nom: str, v: int) -> None:
        adresse, taille, signe = REGISTRES[nom]
        v = int(v) if v >= 0 or signe is None else -int(v) | 1 << signe
        self.stocker(adresse, v.to_bytes(taille, "little"))

    def stocker(self, adresse: int, donnees: bytes) -> None:
        """A write from the bus. The EEPROM only survives a power cut when the lock is open."""
        fin = adresse + len(donnees)
        if adresse <= 40 < fin and donnees[40 - adresse] == 128:  # "calibrate the present position to 2048"
            return self.calibrer(2048)
        self.mem[adresse:fin] = donnees
        if hasattr(self, "rom") and adresse < FIN_EEPROM and not self.lire("lock"):
            self.rom = bytes(self.mem[:FIN_EEPROM])
        if adresse <= 42 < fin:
            self.mem[40] = 1  # Feetech: writing a goal position switches the torque on
            self.nouvelle_consigne = True
        self._position()

    def calibrer(self, valeur: int) -> None:
        self.ecrire("homing_offset", max(-2047, min(2047, self.pas % 4096 - valeur)))

    # ---- power
    def couper(self) -> None:
        self.alimente = False

    def allumer(self) -> None:
        self.mem[:] = self.rom + bytes(len(self.mem) - FIN_EEPROM)
        self.ecrire("lock", 1), self.ecrire("torque_limit", self.lire("max_torque_limit"))
        self.differe, self.alimente = None, True
        self.oublier_tours()

    # ---- between shaft and registers
    @property
    def multitour(self) -> bool:
        return bool(self.lire("phase") & 16)

    def oublier_tours(self) -> None:
        self.tours = (self.pas - self.lire("homing_offset")) // 4096
        self._position()

    def _position(self) -> None:
        p = self.pas - 4096 * self.tours - self.lire("homing_offset")
        self.ecrire_brut("present_position", (p if self.multitour else p % 4096) // max(1, self.lire("angular_resolution")))

    def ecrire_brut(self, nom: str, v: int) -> None:
        adresse, taille, signe = REGISTRES[nom]
        v = int(v) if v >= 0 or signe is None else -int(v) | 1 << signe
        self.mem[adresse : adresse + taille] = (v & (1 << 8 * taille) - 1).to_bytes(taille, "little")

    def cible_pas(self) -> int:
        """Where the firmware wants the shaft, in absolute steps."""
        but, mini, maxi = self.lire("goal_position"), self.lire("min_position_limit"), self.lire("max_position_limit")
        if mini or maxi:
            but = max(mini, min(maxi, but))
        # The turns counted so far stay in, even when the reported position hides them: a joint pushed by hand through
        # the encoder's zero goes back the long way round (LeRobot's "phantom turn", rustypot `reset_turn_count`).
        return but * max(1, self.lire("angular_resolution")) + self.lire("homing_offset") + 4096 * self.tours

    def vitesse_pas(self) -> int:
        """Goal velocity in steps per second. The unit hangs on bit 2 of `phase`: 1 or 50 steps per second."""
        return self.lire("goal_velocity") * (1 if self.lire("phase") & 4 else 50)

    def mesurer(self, pas=None, vitesse=0, charge=0.0, tension=12.0, temperature=30, courant=0.0, bouge=False, surcharge=False):
        if pas is not None:
            self.pas = int(pas)
        self._position()
        unite = 1 if self.lire("phase") & 4 else 50
        for nom, v in dict(
            present_velocity=round(vitesse / unite), present_load=round(charge * 1000), present_voltage=round(tension * 10),
            present_temperature=round(temperature), present_current=round(courant / 0.0065), moving=int(bouge),
        ).items():  # fmt: skip
            self.ecrire_brut(nom, v)
        dehors = not self.lire("min_voltage_limit") <= round(tension * 10) <= self.lire("max_voltage_limit")
        chaud = temperature >= self.lire("max_temperature_limit")
        self.ecrire_brut("status", TENSION * dehors | TEMPERATURE * chaud | SURCHARGE * surcharge)
        if self.lire("status") & self.lire("unloading_condition") & (TENSION | TEMPERATURE):
            self.mem[40] = 0

    # ---- protocol
    def executer(self, code: int, p: bytes, diffusion: bool) -> bytes | None:
        """Carry out one instruction; the data of the answer, or None when the servo keeps quiet."""
        if code == 0x01:
            return b""
        if code == 0x02:
            return bytes(self.mem[p[0] : p[0] + p[1]])
        if code == 0x03:
            self.stocker(p[0], p[1:])
        elif code == 0x04:
            self.differe = (p[0], p[1:])
            self.ecrire_brut("async_write_flag", 1)
        elif code == 0x05 and self.differe:
            self.stocker(*self.differe)
            self.differe = None
            self.ecrire_brut("async_write_flag", 0)
        elif code == 0x0A:
            self.oublier_tours()
        elif code == 0x0B:
            self.calibrer(int.from_bytes(p, "little") if p else 2048)
        elif code not in (0x05, 0x06, 0x08, 0x09):
            return None
        return None if diffusion or not self.lire("response_status_level") else b""


def _superposer(reponses: list[bytes]) -> bytes:
    """Two servos answering at once on one TTL wire: a zero wins over a one."""
    return bytes(reduce(lambda a, b: a & b, octets) for octets in zip(*reponses, strict=False)) if reponses else b""


def repondre(servos: list[Servo], demande: bytes) -> bytes:
    """Bytes the bus gives back for one complete instruction frame."""
    id, code, p = demande[2], demande[4], demande[5:-1]
    if len(demande) != demande[3] + 4 or (~sum(demande[2:-1]) & 0xFF) != demande[-1]:
        return b""
    vivants = [s for s in servos if s.alimente]

    def etat(s: Servo, donnees: bytes) -> bytes:
        return trame(s.lire("id"), s.lire("status"), donnees)

    if code == 0x82:
        return b"".join(_superposer([etat(s, bytes(s.mem[p[0] : p[0] + p[1]])) for s in vivants if s.lire("id") == i]) for i in p[2:])
    if code == 0x83:
        for bloc in (p[i : i + p[1] + 1] for i in range(2, len(p), p[1] + 1)):
            for s in vivants:
                if s.lire("id") == bloc[0]:
                    s.stocker(p[0], bloc[1:])
        return b""
    if id == DIFFUSION and code == 0x01:  # each servo answers in the slot of its id
        return b"".join(_superposer([etat(s, b"") for s in vivants if s.lire("id") == i]) for i in range(254))
    concernes = [(s, s.lire("id")) for s in vivants if id in (DIFFUSION, s.lire("id"))]
    faites = [(s, i, s.executer(code, p, id == DIFFUSION)) for s, i in concernes]
    return _superposer([trame(i, s.lire("status"), d) for s, i, d in faites if d is not None])
