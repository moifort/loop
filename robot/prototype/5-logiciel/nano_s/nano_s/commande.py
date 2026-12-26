"""What a person holds: terminal keyboard (works over SSH), gamepad, or SO-101 leader arm. All answer the same question:
from the current target, where should the joints go, and how fast the base?"""

import os
import select
import sys
import time

from .config import AXES
from .diagnostic import trouver_leader
from .moteurs import NanoErreur

BASE = (0.15, 0.10, 0.5)  # m/s forward, m/s sideways, rad/s
ANGLES = [j for j in AXES if j != "j1"]
TOUCHES = {  # same places on AZERTY and QWERTY
    "r": ("j3", -1), "f": ("j3", 1), "t": ("j4", -1), "g": ("j4", 1), "y": ("j5", -1), "h": ("j5", 1),
    "u": ("j6", -1), "j": ("j6", 1), "i": ("j2", -1), "k": ("j2", 1), "o": ("j7", 1), "l": ("j7", -1),
    "\x1b[A": (0, 1), "\x1b[B": (0, -1), "\x1b[D": (2, 1), "\x1b[C": (2, -1), "v": (1, 1), "b": (1, -1),
}  # fmt: skip
AIDE = """
  flèches : avancer, reculer, tourner        v / b : glisser à gauche, à droite
  r / f : épaule       t / g : coude          y / h : poignet
  u / j : tourner la main    i / k : tourner le bras    o / l : ouvrir, fermer la pince
  espace : tout arrêter     entrée : reprendre après un arrêt     x : quitter
  Lâche la touche, Nano s’arrête."""


class Clavier:
    """A terminal says when a key goes down, then repeats it; it never says when it goes up. So a key is held for 0.6 s
    after the first press (the usual delay before repeating), then for 0.15 s after each repeat."""

    aide, envers = AIDE, False

    def __init__(self):
        self.tenues: dict[str, tuple[float, float]] = {}  # key: (last seen, until)
        self.commandes: list[str] = []

    def ouvrir(self) -> "Clavier":
        import termios
        import tty

        if not sys.stdin.isatty():
            raise NanoErreur("✗ le clavier demande un vrai terminal → lance la commande à la main, ou choisis la manette")
        self.fd = sys.stdin.fileno()
        self.avant = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)
        return self

    def fermer(self) -> None:
        import termios

        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.avant)

    def recevoir(self, texte: str, maintenant: float) -> None:
        while texte:
            touche = texte[:3] if texte.startswith("\x1b[") else texte[0].lower()
            texte = texte[len(touche) :]
            if touche in TOUCHES:
                vue = self.tenues.get(touche, (-9.0, 0.0))[0]
                self.tenues[touche] = (maintenant, maintenant + (0.15 if maintenant - vue < 0.7 else 0.6))
            else:
                self.commandes.append(touche)
                self.tenues.clear()

    def lire(self, cible: dict[str, float], dt: float) -> tuple[dict[str, float], tuple]:
        while hasattr(self, "fd") and select.select([self.fd], [], [], 0)[0]:
            self.recevoir(os.read(self.fd, 64).decode(errors="ignore"), time.monotonic())
        t = time.monotonic()
        axes = {j: 0.0 for j in ANGLES} | {0: 0.0, 1: 0.0, 2: 0.0}
        for touche, (_, jusque) in self.tenues.items():
            if t < jusque:
                quoi, sens = TOUCHES[touche]
                axes[quoi] += sens
        return deplacer(cible, axes, dt, self.envers), tuple(axes[i] * BASE[i] for i in range(3))


ENVERS = {"j2": -1, "j3": -1, "j4": -1, "j5": -1}  # S lying, the arm hangs upside down: turned round, the same key does the same


def deplacer(cible: dict[str, float], axes: dict, dt: float, envers: bool = False) -> dict[str, float]:
    """Move a target at 60 % of each joint's top speed, within its limits."""
    pas = {j: axes[j] * (ENVERS.get(j, 1) if envers else 1) * 0.6 * AXES[j].vitesse * dt for j in ANGLES}
    return {j: min(AXES[j].maxi, max(AXES[j].mini, cible[j] + pas[j])) for j in ANGLES}


class Manette:
    """SDL's own layout, the same for every known gamepad, by cable or Bluetooth. Left stick: base. Right stick: shoulder and
    elbow. Triggers: gripper. Cross: wrist. LB/RB: hand."""

    envers = False
    aide = """
  Stick gauche : base (A tenu : glisser de côté). Stick droit : épaule et coude. Croix : poignet et rotation du bras.
  LB / RB : tourner la main. Gâchettes : pince. B : tout arrêter. Start : reprendre. Back : quitter. Lâche tout, Nano s’arrête."""

    def ouvrir(self) -> "Manette":
        import pygame

        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        self.pygame, self.commandes, self.perdue = pygame, [], False
        pygame.init()
        if not self._trouver():
            raise NanoErreur("✗ aucune manette connue → branche-la, ou relance nano-s sans --commande")
        return self

    def _trouver(self) -> bool:
        from pygame._sdl2 import controller

        controller.init()
        if connues := [i for i in range(controller.get_count()) if controller.is_controller(i)]:
            self.m = controller.Controller(connues[0])
        return bool(connues)

    def fermer(self) -> None:
        self.pygame.quit()

    def lire(self, cible: dict[str, float], dt: float) -> tuple[dict[str, float], tuple]:
        g = self.pygame
        for e in g.event.get(g.CONTROLLERBUTTONDOWN):
            self.commandes += {g.CONTROLLER_BUTTON_START: ["\n"], g.CONTROLLER_BUTTON_BACK: ["x"], g.CONTROLLER_BUTTON_B: [" "]}.get(e.button, [])
        if not self.m.attached():
            if not self.perdue:
                print("\r✗ la manette a disparu : tout est arrêté, le bras tient → rebranche-la, puis Start (Options sur la DualSense)")
            self.perdue = not self._trouver()
            self.commandes.append(" ")  # as if B was pressed: found again, it still waits for Start
            return cible, (0.0, 0.0, 0.0)

        def axe(nom: str) -> float:
            v = self.m.get_axis(getattr(g, f"CONTROLLER_AXIS_{nom}")) / 32767
            return 0.0 if abs(v) < 0.12 else v

        def croix(plus: str, moins: str) -> int:
            return self.m.get_button(getattr(g, f"CONTROLLER_BUTTON_{plus}")) - self.m.get_button(getattr(g, f"CONTROLLER_BUTTON_{moins}"))

        axes = {
            "j3": axe("RIGHTY"), "j4": axe("RIGHTX"), "j5": croix("DPAD_DOWN", "DPAD_UP"), "j2": croix("DPAD_RIGHT", "DPAD_LEFT"),
            "j6": croix("LEFTSHOULDER", "RIGHTSHOULDER"), "j7": axe("TRIGGERRIGHT") - axe("TRIGGERLEFT"),
        }  # fmt: skip
        x, cote = axe("LEFTX"), self.m.get_button(g.CONTROLLER_BUTTON_A)  # A held: the left stick slides sideways instead of turning
        return deplacer(cible, axes, dt, self.envers), (-axe("LEFTY") * BASE[0], -x * BASE[1] * cote, -x * BASE[2] * (not cote))


SANS_LEADER = "✗ pas de bras leader → branche-le en USB, avec son alimentation"
LEADER = {"shoulder_pan": ("j2", 1), "shoulder_lift": ("j3", 1), "elbow_flex": ("j4", 1), "wrist_flex": ("j5", 1), "wrist_roll": ("j6", 1)}


class Leader:
    """An SO-101 leader arm, and the keyboard for the base. The two arms are not built alike, so Nano copies the leader's
    movements from where both stand, not its angles: nothing jumps, and Enter takes a new starting point. The gripper opens
    or closes only once the leader's has passed by the same opening: a glass that Nano holds stays held."""

    envers = False
    aide = "\n  Nano suit les mouvements du bras leader. Au clavier : flèches, v et b pour la base,\n  espace : tout arrêter, entrée : reprendre, x : quitter."

    def __init__(self, port: str | None = None, bras=None, clavier: bool = True):
        self.port, self.bras, self.ancre = port, bras, None
        self.clavier = Clavier() if clavier else None  # LeRobot reads the keyboard itself while recording

    @property
    def commandes(self) -> list[str]:
        return self.clavier.commandes if self.clavier else []

    def ouvrir(self) -> "Leader":
        from lerobot.teleoperators.so_leader import SO101Leader, SO101LeaderConfig

        port = self.port or trouver_leader()
        if not port:
            raise NanoErreur(SANS_LEADER)
        self.bras = SO101Leader(SO101LeaderConfig(port=port, id="leader"))
        self.bras.connect()
        if self.clavier:
            self.clavier.ouvrir()
        return self

    def fermer(self) -> None:
        if self.clavier:
            self.clavier.fermer()
        self.bras.disconnect()

    def lire(self, cible: dict[str, float], dt: float) -> tuple[dict[str, float], tuple]:
        base = self.clavier.lire(cible, dt)[1] if self.clavier else (0.0, 0.0, 0.0)
        lu = {k.removesuffix(".pos"): v for k, v in self.bras.get_action().items()}
        if self.ancre is None or "\n" in self.commandes:
            self.ancre, self.pince = (lu, dict(cible)), None
        lu0, cible0 = self.ancre
        suite = {j: cible0[j] + sens * (ENVERS[j] if self.envers and j in ENVERS else 1) * (lu[n] - lu0[n]) for n, (j, sens) in LEADER.items()}
        ecart = lu["gripper"] / 100 * AXES["j7"].maxi - cible["j7"]
        if self.pince != "prise":
            cote = "prise" if abs(ecart) < 3 else ecart > 0
            self.pince = "prise" if self.pince not in (None, cote) else cote
        suite["j7"] = cible["j7"] + (ecart if self.pince == "prise" else 0)
        return deplacer(suite, dict.fromkeys(ANGLES, 0), dt), base


def presente(nom: str) -> None:
    """Asked before Nano rises: better than an arm in the air and nothing to hold."""
    if nom == "manette":
        Manette().ouvrir()
    if nom == "leader" and not trouver_leader():
        raise NanoErreur(SANS_LEADER)


COMMANDES = {"clavier": Clavier, "manette": Manette, "leader": Leader}
