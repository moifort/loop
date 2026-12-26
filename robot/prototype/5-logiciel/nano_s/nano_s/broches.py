"""Two wires on the Raspberry Pi's GPIO: the second contact of the emergency stop, and the small relay that feeds the wheels.

`NANO_DEV` replaces /dev: the virtual Nano puts its ports there, and one file per wire."""

import errno
import fcntl
import os
import sys
import warnings
from pathlib import Path

from .config import BOUTON, RELAIS
from .moteurs import NanoErreur


def dev() -> Path:
    return Path(os.environ.get("NANO_DEV", "/dev"))


class _Fichier:
    """Taken by one program at a time, like the real wire."""

    def __init__(self, broche: int):
        self.chemin = dev() / f"gpio{broche}"
        self.pris = self.chemin.open()
        fcntl.flock(self.pris, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def close(self) -> None:
        self.pris.close()

    @property
    def value(self) -> int:
        return int(self.chemin.read_text() or 0)

    @value.setter
    def value(self, v: int) -> None:
        self.chemin.write_text(str(v))


def sur_le_pi() -> bool:
    """Where the emergency stop and the wheels' relay are wired."""
    return "NANO_DEV" in os.environ or sys.platform == "linux"


def _ouvrir(broche: int, sortie: bool):
    if not sur_le_pi():
        raise NanoErreur("✗ cette commande se tape sur le Raspberry Pi → ssh nano@nano.local, puis la même ligne. Sur la carte du banc : nano-check --banc, ou nano-bouge. Pour essayer sans robot : ajoute --virtuel")
    try:
        if "NANO_DEV" in os.environ:
            return _Fichier(broche)
        warnings.simplefilter("ignore")  # gpiozero tells in English of every pin library it could not load
        from gpiozero import DigitalInputDevice, DigitalOutputDevice

        return DigitalOutputDevice(broche) if sortie else DigitalInputDevice(broche, pull_up=True)
    except Exception as e:  # gpiozero has a dozen of its own, lgpio more: busy, no right, no pin factory
        if getattr(e, "errno", 0) in (errno.EAGAIN, errno.EBUSY) or "busy" in str(e).lower():
            raise NanoErreur("✗ un autre programme pilote déjà Nano → va dans son terminal, tape x (ou Ctrl-C, puis Entrée) pour qu’il le replie") from e
        raise NanoErreur(f"✗ la broche GPIO {broche} ne s’ouvre pas ({e}) → ferme l’autre programme qui pilote Nano, sinon relance ./installe.sh") from e


class Bouton:
    """The contact is closed when the button is up: a wire that comes off reads like a pressed button."""

    def __init__(self):
        self.broche = _ouvrir(BOUTON, sortie=False)

    @property
    def enfonce(self) -> bool:
        return not self.broche.value

    def fermer(self) -> None:
        self.broche.close()


class Relais:
    """Low when the program or the computer dies: the wheels lose their power, the arm keeps its own."""

    def __init__(self):
        self.broche = _ouvrir(RELAIS, sortie=True)

    def fermer(self) -> None:
        self.broche.value = 1

    def ouvrir(self) -> None:
        self.broche.value = 0
