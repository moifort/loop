import numpy as np
import pytest

from nano_s import geometrie as g
from nano_s.config import AXES, POSES
from nano_s.moteurs import NanoErreur


def test_positions_des_axes_de_la_3d():
    """Joint origins read from the frozen 3D (etudes/geo_axes.py)."""
    r = g.reperes(dict.fromkeys(AXES, 0))
    assert np.allclose(r["s3"][:3, 3], (-261, 0, 984), atol=0.1)
    assert np.allclose(r["bras"][:3, 3], (0, 0, 1245), atol=0.1)
    assert np.allclose(r["avant_bras"][:3, 3], (380, 0, 1245), atol=0.1)
    assert np.allclose(r["doigt"][:3, 3], (836.5, 0, 1223.5), atol=0.1)


def test_sens_des_axes():
    zero = dict.fromkeys(AXES, 0)
    main = lambda **q: g.reperes({**zero, **q})["doigt"][:3, 3]  # noqa: E731
    assert main(j3=30)[2] < 1223.5 - 300  # J3 > 0 lowers the arm
    assert main(j2=30)[1] < -300  # J2 > 0 sends it to the right
    assert main(j1=30)[1] < -200  # J1 > 0 leans the S to the right


def test_poses_connues():
    assert g.jeu(POSES["repos"])[0] > 40
    assert g.jeu({**POSES["repos"], "j3": 90, "j4": -100})[0] > 0


def test_bras_contre_s1_vu():
    """Arm hanging straight down through S1: a forbidden pose."""
    d, qui = g.jeu(dict(j1=0, j2=0, j3=85, j4=0, j5=0, j6=0, j7=0))
    assert d < 15 and qui[1] == "fixe"


@pytest.mark.parametrize("v", [(0.1, 0, 0), (0, 0.1, 0), (0, 0, 0.3), (0.05, -0.04, 0.1)])
def test_mecanum_aller_retour(v):
    assert np.allclose(g.vers_base(g.vers_roues(*v)), v)


def test_mecanum_bride_sans_changer_de_direction():
    v = g.vers_base(g.vers_roues(1.0, 0.5, 0))
    assert v[0] == pytest.approx(2 * v[1]) and 0 < v[0] < 0.2


def test_avancer_gauche_plus_droite_moins():
    w = g.vers_roues(0.1, 0, 0)
    assert w["roue_avg"] > 0 > w["roue_avd"] and w["roue_arg"] > 0 > w["roue_ard"]


@pytest.mark.parametrize("diametre", [30, 50, 65])
def test_l_objet_a_12_mm_de_la_machoire_fixe(diametre):
    """Hand level at the zero pose: the pad of the fixed jaw looks down from z = 1256.5 mm in the 3D."""
    x, y, z = g.place_objet(dict.fromkeys(AXES, 0), diametre)
    assert (x, y) == pytest.approx((868, 0)) and 1256.5 - (z + diametre / 2) == pytest.approx(12)


def test_au_sol_65_mm_au_plus():
    """07-jumeau: from above, on the floor, 65 is taken, 70 is not. On a table, 75 is."""
    g.place_objet(POSES["sol"], 65), g.place_objet(POSES["repos"], 75)
    with pytest.raises(NanoErreur, match="70 mm.*trop gros.*65 mm au plus.*table"):
        g.place_objet(POSES["sol"], 70)


def test_la_main_atteint_le_sol():
    """S up, no pose of the arm goes under 37 cm. S lying, the hand looks down, 30 cm above the floor, clear of everything."""
    main = g.reperes(POSES["sol"])["main"]
    assert main[2, 0] < -0.99 and g.jeu(POSES["sol"])[0] > 25 and (main @ (*g.FOND_PINCE, 1))[2] == pytest.approx(300, abs=15)
