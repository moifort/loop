"""The hand and the eye of whoever rehearses on the virtual Nano: the questions say what to do, or what to look at."""

import math
import random

from ..config import AXES, NOMS, REPERES, ROUES


class Main:
    def __init__(self, nano, tient: bool = False):
        self.nano, self.axe, self.vues = nano, None, dict.fromkeys(ROUES, 0.0)
        if tient:
            self._tenir(*AXES)

    def _tenir(self, *axes: str) -> None:
        with self.nano.verrou:
            self.nano.corps.tenus = self.nano.corps.tenus | set(axes)

    def _poser(self, j: str) -> None:
        """On its mark, as a careful hand does it: a tenth of a degree askew at most."""
        with self.nano.verrou:
            self._tenir(j)
            self.nano.corps.d.qpos[list(AXES).index(j)] = math.radians(AXES[j].repere + random.uniform(-0.05, 0.05))
        self.nano.avancer()

    def voir(self, question: str) -> str:
        if self.axe and "bougé de 5°" in question:
            ecart = self.nano.angles[self.axe] - AXES[self.axe].repere
            return "rien n’a bougé" if abs(ecart) < 2 else AXES[self.axe].sens_plus if ecart > 0 else f"l’inverse de « {AXES[self.axe].sens_plus} »"
        for r in ROUES:
            if NOMS[r] in question and "tourné" in question:
                tour, self.vues[r] = (self.nano.corps.angle_roue[r] - self.vues[r]) * ROUES[r].sens, self.nano.corps.angle_roue[r]
                return "rien n’a tourné" if abs(tour) < 1 else f"{NOMS[r]} tourne vers {'l’avant' if tour > 0 else 'l’arrière'}"
        return ""

    def faire(self, question: str) -> None:
        if "enfonce l’arrêt" in question or "relève le bouton" in question:
            self.nano.arret_urgence("enfonce l’arrêt" in question)
        for j, texte in REPERES.items():
            if texte in question and "Amène-le" in question:
                self.axe = j
                self._poser(j)
        if self.axe and "Il va se relâcher" in question:
            self._tenir(self.axe)
        if self.axe and "même repère" in question:
            self._poser(self.axe)
