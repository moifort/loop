import math
import os
import tempfile

os.environ["HF_LEROBOT_HOME"] = os.environ["HF_HOME"] = tempfile.mkdtemp(prefix="nano-hf-")  # never the real calibrations
os.environ["HF_HUB_OFFLINE"] = "1"

import pytest
import zmq

from nano_s import pilote
from nano_s.config import AXES, POSES
from nano_s.garde import Garde
from nano_s.origine import Echelle, Fichier
from nano_s.virtuel.bus import NanoVirtuel

zmq.Context.__del__ = lambda self: None  # a LeKiwi client that a failed test leaves open would hold the collector, and pytest, for ever


class Essai:
    """A virtual Nano and its driver, already calibrated. `vraie` plays the person who looks at the robot."""

    def __init__(self, dossier, **options):
        self.nano = NanoVirtuel(**options)
        self.ports = self.nano.ports
        self.fichier = Fichier(dossier)
        self.fichier.ecrire(cal := self.nano.calibration())
        if isinstance(options.get("pose"), dict):  # neither folded nor at rest: the driver was there before, and knows the turns
            for j in AXES:
                self.nano.servos[j].ecrire("torque_limit", 500)
            lus = {j: Echelle(a, cal[j]).degres(self.nano.servos[j].lire("present_position")) for j, a in AXES.items()}
            self.fichier.noter({j: round((v - lus[j]) * AXES[j].reduction / 360) for j, v in self.nano.angles.items() if AXES[j].multitour}, self.nano.angles)
        self.demandes = 0
        self.pilote = self.nouveau()

    def vraie(self, poses):
        self.demandes += 1
        vrai = self.nano.angles
        return min(poses, key=lambda q: sum(abs(q[j] - vrai[j]) for j in AXES))

    def replier_a_la_main(self, pose="replie"):
        """Without power, someone puts Nano back in a pose the driver can recognise."""
        with self.nano.verrou:
            self.nano.corps.tenus = set(AXES)
            self.nano.corps.d.qpos[:], self.nano.corps.d.qvel[:] = [math.radians(v) for v in POSES[pose].values()], 0

    def nouveau(self, choisir=True):
        """The guardian is given as if the emergency stop had just been tried: outils.mettre_sous_tension has its own tests."""
        if hasattr(self, "pilote"):
            self.pilote.garde.couper()  # its relay is taken by one program at a time
        return pilote.Pilote(self.ports, self.fichier, self.vraie if choisir else None, Garde())

    def ecart(self):
        """Between what the driver believes of the joints and where they are: its pose is that of the hand, bending taken off."""
        return max(abs(v - w) for v, w in zip(self.pilote.mesure + self.pilote.leve, self.nano.angles.values(), strict=True))

    def fermer(self):
        self.pilote.fermer(), self.pilote.garde.couper()
        self.nano.fermer()


@pytest.fixture
def essai(tmp_path, monkeypatch):
    monkeypatch.setattr(pilote, "ALLURE", 1.0)
    faits = []

    def creer(**options):
        faits.append(Essai(tmp_path, **options))
        return faits[-1]

    yield creer
    for e in faits:
        e.fermer()
