"""The wheels' guardian: a small service of the Raspberry Pi, apart from everything else, that holds their relay.

A Feetech wheel keeps its last speed for ever, cable unplugged included. The driver asks for the relay, then sends one byte
per turn of its loop; gone, or silent for a second, the wheels lose their power. The Raspberry Pi keeps a pin as it was when
its program dies: so the service opens the relay first thing when it starts, and systemd starts it again whenever it dies
or freezes (installe.sh). A frozen computer is the hardware watchdog's job.
"""

import contextlib
import os
import select
import signal
import socket
import sys
import time
from pathlib import Path

from .broches import Relais
from .moteurs import NanoErreur

PATIENCE = 1.0  # s
PRISE = "garde-roues.sock"


def chemin() -> str:
    return str(Path(os.environ.get("NANO_DEV", "/run/nano")) / PRISE)


class Garde:
    """The driver's end. Creating it closes the relay: only while the motors have no power."""

    def __init__(self):
        fin = time.monotonic() + 5  # it may just be starting again
        while True:
            self.prise = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.prise.settimeout(2)
            try:
                self.prise.connect(chemin())
                recu = self.prise.recv(1)
            except OSError:
                recu = b""
            if recu == b".":
                return
            self.prise.close()
            if recu == b"x":
                raise NanoErreur("✗ un autre programme pilote déjà Nano → ferme-le d’abord")
            if time.monotonic() > fin:
                raise NanoErreur("✗ la garde des roues ne tourne pas → relance installe.sh, puis regarde les trois fils du petit relais (GPIO 24)")
            time.sleep(0.1)

    def battre(self, octet: bytes = b".") -> bool:
        """False: nobody listens any more, the wheels have no power."""
        try:
            self.prise.sendall(octet)
            return not select.select([self.prise], [], [], 0)[0]  # it never speaks again: something to read is its end
        except (OSError, ValueError):
            return False

    def dormir(self) -> None:
        """The wheels are stopped: the driver may now take its time, until the next beat."""
        self.battre(b"s")

    def couper(self) -> None:
        """The wheels lose their power, now. Twice does no harm."""
        with contextlib.suppress(OSError, ValueError):
            self.prise.sendall(b"q")
            self.prise.recv(1)  # it hangs up once the relay is open
        self.prise.close()


class SansGarde:
    """The wheels have no power and must stay so: closed on live motors, their relay would take 46 A and could weld
    (05-electricite). It closes only while the emergency stop is pressed."""

    def battre(self, octet: bytes = b".") -> bool:
        return True

    def dormir(self) -> None: ...

    def couper(self) -> None: ...


def _vivant() -> None:
    """Tell systemd: without a word for two seconds, it kills this program and starts it again."""
    if ou := os.environ.get("NOTIFY_SOCKET"):
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s:
            try:
                s.sendto(b"READY=1\nWATCHDOG=1", ou.replace("@", "\0", 1))
            except OSError:
                sys.exit()  # the virtual Nano is gone


def servir() -> None:
    relais = Relais()
    relais.ouvrir()  # whatever the previous one left
    signal.signal(signal.SIGTERM, lambda *_: sys.exit())
    with contextlib.suppress(FileNotFoundError):
        os.unlink(chemin())
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as porte:
        porte.bind(chemin())
        porte.listen()
        pilote, vu = None, None  # vu: last beat; None while the driver sleeps
        try:
            while True:
                _vivant()
                for s in select.select([porte, *([pilote] if pilote else [])], [], [], 0.2)[0]:
                    if s is porte:
                        nouveau, _ = porte.accept()
                        if pilote:
                            nouveau.sendall(b"x"), nouveau.close()
                            continue
                        pilote, vu = nouveau, None
                        relais.fermer()
                        pilote.sendall(b".")
                        continue
                    try:
                        recu = s.recv(4096)
                    except OSError:
                        recu = b""
                    vu = None if recu.endswith(b"s") else time.monotonic()
                    if not recu or b"q" in recu:
                        vu = 0.0
                if pilote and vu is not None and time.monotonic() - vu > PATIENCE:
                    relais.ouvrir()
                    if vu:
                        print("Nano : le programme ne répond plus, les roues n’ont plus de courant.", file=sys.stderr, flush=True)
                    pilote.close()
                    pilote = None
        finally:
            relais.ouvrir()


if __name__ == "__main__":
    servir()
