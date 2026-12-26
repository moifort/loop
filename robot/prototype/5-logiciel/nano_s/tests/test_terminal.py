"""The guide, typed at a real terminal: the command is its own process, and drives a virtual Nano that it starts itself."""
import fcntl
import os
import pty
import re
import select
import signal
import subprocess
import sys
import termios
import time
from pathlib import Path

import pytest

BIN = Path(sys.executable).parent


ouverts = []


def clavier():
    """Ctrl-C reaches the command, even when the tests run behind a shell that ignores it."""
    signal.signal(signal.SIGINT, signal.default_int_handler)
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)


@pytest.fixture(autouse=True)
def rien_ne_reste():
    yield
    while ouverts:
        (t := ouverts.pop()).kill()
        t.wait(5)


class Terminal:
    """A command at a real keyboard: a pseudo-terminal."""

    def __init__(self, *commande):
        self.maitre, esclave = pty.openpty()
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "TERM": "dumb"}
        self.p = subprocess.Popen([BIN / commande[0], *commande[1:]], stdin=esclave, stdout=esclave, stderr=esclave, env=env, start_new_session=True, preexec_fn=clavier)
        ouverts.append(self.p)
        os.close(esclave)
        self.texte = self.lu = ""

    def attendre(self, motif: str, secondes: float = 150) -> str:
        fin = time.monotonic() + secondes
        while not re.search(motif, self.texte[len(self.lu) :]):
            assert time.monotonic() < fin and self.p.poll() is None, f"« {motif} » attendu :\n{self.texte}"
            if select.select([self.maitre], [], [], 0.2)[0]:
                self.texte += os.read(self.maitre, 4096).decode(errors="ignore")
        self.lu = self.texte
        return self.texte

    def taper(self, *touches: str, pause: float = 0.0) -> None:
        for t in touches:
            os.write(self.maitre, t.encode())
            time.sleep(pause)

    def finir(self) -> int:
        """Reads until the end: macOS does not let a process go before its last words are taken from the terminal."""
        fin = time.monotonic() + 30
        try:
            while self.p.poll() is None and time.monotonic() < fin:
                if select.select([self.maitre], [], [], 0.2)[0]:
                    self.texte += os.read(self.maitre, 4096).decode(errors="ignore")
            return self.p.wait(1)
        finally:
            self.p.kill()
            os.close(self.maitre)


def lever(t):
    t.attendre("enfonce l’arrêt d’urgence")
    t.taper("\n")
    t.attendre("relève le bouton")
    t.taper("\n")
    t.attendre("Ton choix")
    t.taper("1\n")
    t.attendre("Nano est prêt : 11 moteurs")
    t.attendre("Nano va se lever") if "Nano va se lever" not in t.texte else None
    t.taper("\n")


def replier(t):
    t.attendre("Nano va se replier")
    t.taper("\n")
    t.attendre("le transporter")
    assert t.finir() == 0


def test_premiere_seance_du_guide():
    t = Terminal("nano-s", "--virtuel")
    lever(t)
    t.attendre("Lâche la touche")
    t.taper("f", "\x1b[A", "o", "x", pause=0.8)
    replier(t)


def test_deux_ordinateurs():
    robot = Terminal("nano-s", "--virtuel", "--reseau")
    lever(robot)
    robot.attendre("Nano écoute")
    portable = Terminal("nano-s", "--distant", "127.0.0.1")
    portable.attendre("Lâche la touche")
    portable.taper("f", "\x1b[A", "o", "x", pause=0.8)
    assert portable.finir() == 0
    robot.taper("x\n")
    replier(robot)
