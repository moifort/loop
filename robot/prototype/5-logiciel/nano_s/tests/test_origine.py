"""Encoder steps to joint angles, and which turn a joint is on after a power cut."""
import pytest

from nano_s.config import AXES, POSES, ROUES
from nano_s.origine import CONNUES, Echelle, Fichier, au_plus_pres, calibrer, loin


@pytest.mark.parametrize("sens", [1, -1])
@pytest.mark.parametrize("j", AXES)
def test_aller_retour(j, sens):
    a = AXES[j]
    for brut in (0, 1000, 2048, 4095):
        e = Echelle(a, calibrer(a, brut, sens))
        lu_au_repere = brut - e.cal.homing_offset  # what the servo reports there, up to whole turns
        assert (e.degres(lu_au_repere) - a.repere) % (360 / a.reduction) == pytest.approx(0, abs=0.1) or (
            e.degres(lu_au_repere) - a.repere
        ) % (360 / a.reduction) == pytest.approx(360 / a.reduction, abs=0.1)
        assert e.degres(e.pas(12.5)) == pytest.approx(12.5, abs=0.09)
        assert (e.pas(a.maxi) - e.pas(a.mini)) * sens > 0
        assert -2047 <= e.cal.homing_offset <= 2047


@pytest.mark.parametrize("j", [j for j, a in AXES.items() if not a.multitour])
def test_un_axe_direct_ne_passe_jamais_par_le_zero_du_codeur(j):
    a = AXES[j]
    for brut in range(0, 4096, 256):
        c = calibrer(a, brut, 1)
        assert 0 < c.range_min < c.range_max < 4095, brut


def lus(q, tours):
    """What the servos say of pose q when each geared joint is `tours` turns off."""
    return {j: q[j] + tours.get(j, 0) * 360 / AXES[j].reduction for j in AXES}


def proche(a, b):
    return all(abs(a[j] - b[j]) < 1e-6 for j in AXES)


@pytest.mark.parametrize("nom", CONNUES)
def test_les_deux_poses_connues_se_retrouvent(nom):
    q = {**POSES[nom], "j1": POSES[nom]["j1"] - 3, "j3": POSES[nom]["j3"] - 8, "j5": POSES[nom]["j5"] + 20}  # put there by hand
    for t in ({"j1": 1}, {"j2": -1, "j3": 1}, {"j1": -2, "j2": 1, "j3": -1}):
        pose = au_plus_pres(nom, lus(q, t), set())
        assert proche(pose, q) and not loin(pose), t


def test_une_mauvaise_reponse_se_voit():
    """Someone says « debout » when Nano is folded, or the other way round: one turn at J1 to J3 does not make up for it."""
    for vraie, dite in (("replie", "repos"), ("repos", "replie")):
        assert loin(au_plus_pres(dite, POSES[vraie], set()))
    for q in ({"j3": 20, "j4": -60}, {"j1": 40}, {"j2": -30}):  # and neither
        assert all(loin(au_plus_pres(nom, {**POSES["repos"], **q}, set())) for nom in CONNUES), q


def test_axe_reste_sous_tension_pas_remis_en_cause():
    q = {**POSES["repos"], "j1": 360 / AXES["j1"].reduction}  # known to be one turn away: not brought back
    assert au_plus_pres("repos", q, {"j1"})["j1"] == q["j1"] and loin(au_plus_pres("repos", q, {"j1"}))
    assert au_plus_pres("repos", q, set())["j1"] == pytest.approx(0)


def test_le_fichier_se_relit(tmp_path):
    f = Fichier(tmp_path)
    cal = {j: calibrer(a, 500, -1) for j, a in AXES.items()}
    f.ecrire(cal)
    assert Fichier(tmp_path).lire() == cal
    assert ROUES.keys() - cal.keys() == set(ROUES)
