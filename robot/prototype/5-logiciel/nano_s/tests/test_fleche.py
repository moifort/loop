"""The bending of Nano, against what 02-structure published, and its correction against the bending itself."""
import numpy as np
import pytest

from nano_s import fleche as f
from nano_s.config import AXES, POSES
from nano_s.geometrie import reperes

ZERO = dict.fromkeys(AXES, 0.0)


def main(q):
    return (reperes(q)["main"] @ (150, 0, 0, 1))[:3]


@pytest.mark.parametrize("q", [ZERO, POSES["repos"], {**POSES["repos"], "j3": 20, "j4": -40, "j2": 30}])
def test_la_main_revient_ou_il_faut(q):
    """Where the bent arm holds the hand once every joint is lifted, against where a rigid one would."""
    leve = f.correction(q)
    corrige = {j: q[j] + leve[j] for j in q}
    sans = np.linalg.norm(f.fleche(q)[0]) * 1000
    avec = np.linalg.norm(main(corrige) + f.fleche(corrige)[0] * 1000 - main(q))
    assert avec < 0.35 * sans and avec < 6, (sans, avec)


def test_ordre_de_grandeur():
    """Arm stretched out in front, empty: it drops by 2 to 3 cm, and by more with 500 g."""
    vide, plein = (f.fleche(ZERO, charge=kg)[0][2] * 1000 for kg in (0, 0.5))
    assert -35 < vide < -15 and plein < 1.5 * vide


def test_le_poids_a_chaque_axe():
    """Arm stretched: 2.0 N·m at J4, 5.6 at J3, from the masses of config.MASSES, by hand. Nothing around J1 and J2."""
    c = f.couples(ZERO)
    assert (c["j4"], c["j3"]) == pytest.approx((2.05, 5.6), abs=0.1) and abs(c["j2"]) < 0.01 and abs(c["j1"]) < 0.01


def test_s_efface_replie():
    assert not any(f.correction(POSES["replie"]).values())


def test_bras_presque_droit_la_correction_reste_petite():
    """A straight elbow cannot shorten the arm: solved as it is, the sum asked for 48° (found by 12-contre-logiciel)."""
    poses = [{**POSES["repos"], "j2": j2, "j3": j3, "j4": j4} for j2 in range(-110, 111, 20) for j3 in (0, 30, 60, 90) for j4 in range(-20, 21, 2)]
    assert max(abs(v) for q in poses for v in f.correction(q).values()) < 5.5
    assert max(abs(v) for v in f.correction(ZERO, 9.0).values()) == f.LEVE_MAX  # whatever is written in config.py


def test_la_hauteur_de_la_main_reste_juste():
    """Damped, the sum still puts the hand back: 3 mm on average, instead of 2 cm without it."""
    hasard = np.random.default_rng(3)
    sans, avec = [], []
    for _ in range(150):
        q = {**POSES["repos"], "j2": hasard.uniform(-110, 110), "j3": hasard.uniform(-60, 100), "j4": hasard.uniform(-140, 50), "j5": hasard.uniform(-60, 90)}
        leve = f.correction(q)
        c = {j: q[j] + leve[j] for j in q}
        sans.append(abs(f.fleche(q)[0][2] * 1000))
        avec.append(abs(main(c)[2] + f.fleche(c)[0][2] * 1000 - main(q)[2]))
    assert np.mean(avec) < 3.5 and np.mean(avec) < 0.25 * np.mean(sans), (np.mean(sans), np.mean(avec))
