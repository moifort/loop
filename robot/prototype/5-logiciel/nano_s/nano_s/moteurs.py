"""Nano's servo bus: LeRobot's `SerialMotorsBus`, plus the ST-3200 that rustypot does not know, and errors in plain French."""

import os
import termios
import time
from dataclasses import dataclass

import rustypot
from lerobot.motors import Motor, MotorNormMode, SerialMotorsBus

from .config import COURANT_LU, SERVOS

ESSAIS = 5  # for a register outside the control loop, where a late answer costs nothing
DEBIT = 1_000_000  # bit/s, the rate the servos leave the factory with
PANNES = (OSError, RuntimeError)  # what rustypot and LeRobot raise when the bus does not answer (ConnectionError included)
ALARMES = {1: "tension hors limites", 2: "codeur en défaut", 4: "surchauffe", 8: "surintensité", 32: "surcharge"}


class NanoErreur(RuntimeError):
    """Something the person in front of Nano can fix. The message says what, then what to do."""


def signe(bas: int, haut: int, bit: int = 15) -> int:
    v = bas | haut << 8
    return -(v & ~(1 << bit)) if v >> bit & 1 else v


@dataclass
class Etat:
    """What a servo says about itself, in one read of 31 bytes from register 40."""

    pas: int
    vitesse: int  # steps/s, once `REGLAGES` are in
    charge: float  # -1..1
    tension: float  # V
    temperature: int  # °C
    alarmes: int
    courant: float  # A
    accel: int  # the driver's own setting: back to 0 when the servo has lost its power, even for an instant

    @classmethod
    def decoder(cls, o: list[int]) -> "Etat":
        accel, o = o[1], o[16:]
        return cls(signe(*o[0:2]), signe(*o[2:4]), signe(*o[4:6], 10) / 1000, o[6] / 10, o[7], o[9], signe(*o[13:15]) * 0.0065, accel)

    @classmethod
    def lire(cls, lien: "_Lien", ids: list[int], essais: int = 0) -> list["Etat"]:
        return [cls.decoder(o) for o in lire_bloc(lien, ids, 40, 31, essais)]

    @property
    def alarme(self) -> str:
        return ", ".join(nom for bit, nom in ALARMES.items() if self.alarmes & bit)


class _Lien:
    """A `rustypot.Bus` that survives a late answer. A servo's answer does not say to which question: after a late one,
    rustypot 1.16.0 takes each for the next question, or panics, for ever. So after any failure the port is emptied and
    opened again before the question is asked again. All of ours can be."""

    def __init__(self, port: str, *reglages):
        self._port, self._reglages, self._bus = port, reglages, rustypot.Bus(port, *reglages)
        self.ratees = 0  # questions left without a good answer

    def _vider(self) -> None:
        self._bus = None  # frees the port
        time.sleep(0.02)  # the late answer comes in
        fd = os.open(self._port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        termios.tcflush(fd, termios.TCIFLUSH)
        os.close(fd)
        self._bus = rustypot.Bus(self._port, *self._reglages)

    def __getattr__(self, nom: str):
        def appel(*a, retries: int = 0, **k):
            paniques = 0
            while True:
                try:
                    if self._bus is None:
                        self._vider()
                    rendu = getattr(self._bus, nom)(*a, **k)
                    if nom not in ("set_torque", "reset_turn_count") or not rendu or not retries:
                        return rendu
                    self._bus, retries = None, retries - 1  # these two return the motors that failed, and do not raise
                except BaseException as e:
                    panique = type(e).__name__ == "PanicException"  # not an Exception, and rustypot does not export it
                    if not panique and not isinstance(e, PANNES):
                        raise
                    self._bus = None  # emptied at the next question
                    self.ratees += 1
                    paniques, retries = paniques + panique, retries - (not panique)
                    if paniques == ESSAIS:
                        raise ConnectionError("Parsing error: late answers") from None
                    if retries < 0:
                        raise

        return appel

    def close(self) -> None:
        if self._bus:
            self._bus.close()


def ouvrir(port: str, definitions: dict, delai: float, debit: int = DEBIT) -> _Lien:
    fin = time.monotonic() + 1.0  # a port that has just been closed, by this very program, may still be taken for a moment
    while True:
        try:
            return _Lien(port, debit, delai, definitions)
        except OSError as e:
            pris = "exclusive lock" in str(e) or "busy" in str(e).lower()
            if pris and time.monotonic() < fin:
                time.sleep(0.05)
                continue
            if pris:
                raise NanoErreur("✗ un autre programme pilote déjà Nano → ferme-le, puis relance") from e
            if "typewriter" not in str(e) or not debit:
                raise
            debit = 0  # a macOS pseudo-terminal has no rate to set


def lire_bloc(lien: _Lien, ids: list[int], adresse: int, taille: int, essais: int = 0) -> list[list[int]]:
    """Raw bytes of several servos. A late acknowledgement of the write before can be taken for an answer: it is empty."""
    blocs = [octets for octets, _ in lien.sync_read_raw_with_error(ids, adresse, taille, retries=essais)]
    if any(len(o) != taille for o in blocs):
        raise ConnectionError("Parsing error: answer of the wrong length")
    return blocs


class Moteurs(SerialMotorsBus):
    """`axes`: {name: something with `id` and `modele`}. Registers are read and written raw, never normalised by LeRobot."""

    def __init__(self, port: str, axes: dict):
        super().__init__(port, {nom: Motor(a.id, a.modele, MotorNormMode.DEGREES) for nom, a in axes.items()})

    @staticmethod
    def _find_model(model: str):
        """The one door through which LeRobot asks rustypot about a model. The ST-3200 comes in as an STS with its own
        number: same bus, plug, 12-bit encoder and modes by its data sheet. The day rustypot knows it, rustypot answers."""
        if trouve := rustypot.find_model(model):
            return trouve
        if model not in SERVOS:
            raise ValueError(f"modèle de servo inconnu : {model}")
        return SERVOS[model].numero or 0, rustypot.find_model("sts3215")[1]

    def _open_bus(self) -> _Lien:
        return ouvrir(self.port, self._definitions, 0.02)

    def ouvrir(self) -> "Moteurs":
        """Open the port without LeRobot's handshake: it wants one firmware for the whole bus, which three models never have."""
        self.connect(handshake=False)
        return self

    def etats(self, essais: int = 1) -> dict[str, Etat]:
        lus = dict(zip(self.motors, Etat.lire(self._connected_bus, self.ids, essais), strict=True))
        for nom, e in lus.items():
            e.courant /= COURANT_LU[self.motors[nom].model]
        return lus

    def lis(self, registre: str, nom: str) -> int:
        """Twice the same: a position taken for a setting would be written for good. A joint held by hand may move between the two."""
        avant, jeu = None, 8 if registre == "Present_Position" else 0
        for _ in range(2 * ESSAIS):
            lu = self.read(registre, nom, normalize=False, num_retry=ESSAIS)
            if avant is not None and abs(lu - avant) <= jeu:
                return lu
            avant = lu
        raise ConnectionError(f"Parsing error: {registre} of {nom} never reads twice the same")

    def lis_brut(self, nom: str) -> int:
        """The encoder itself, 0 to 4095: the servo takes its offset away from what it reports."""
        return (self.lis("Present_Position", nom) + self.lis("Homing_Offset", nom)) % 4096

    def ecris(self, registre: str, nom: str, valeur: int) -> None:
        self.write(registre, nom, valeur, normalize=False, num_retry=ESSAIS)

    def ecarts(self, nom: str, reglages: dict[str, int]) -> dict[str, int]:
        """The settings this servo does not hold yet."""
        if "Phase" in reglages:  # bits 2 to 4 are ours; the others say how the motor is wired, a brushless one could run away
            reglages = reglages | {"Phase": self.lis("Phase", nom) & ~28 | reglages["Phase"]}
        return {r: v for r, v in reglages.items() if self.lis(r, nom) != v}

    def regler(self, nom: str, reglages: dict[str, int]) -> bool:
        """Write the settings that differ, torque off and lock open. True when something changed: EEPROM wears out."""
        if faux := self.ecarts(nom, reglages):
            self.disable_torque(nom, num_retry=2)
            for r, v in faux.items():
                self.ecris(r, nom, v)
            self.ecris("Lock", nom, 1)
            if refuse := self.ecarts(nom, faux):  # read again: the wake-up torque is one of them
                raise NanoErreur(f"✗ le moteur {nom} n’a pas gardé son réglage ({', '.join(refuse)}) → coupe et remets le courant ; si cela revient, change ce moteur")
        return bool(faux)

    def oublier_tours(self, nom: str) -> None:
        """Torque off only. Without it a joint pushed by hand past the encoder's zero drives one whole turn back."""
        if rate := self._connected_bus.reset_turn_count([self.motors[nom].id], retries=2):
            raise ConnectionError(str(rate))
