"""The driver on the virtual Nano, first when all is well."""
import threading
import math
import time

import numpy as np
import pytest

from nano_s import pilote
from nano_s.config import AXES, DEPLIAGE, JEU_J2, POSES
from nano_s.moteurs import NanoErreur


def tenir(e, secondes, angles=None, base=None):
    fin = time.monotonic() + secondes
    while time.monotonic() < fin:
        e.pilote.viser(angles, base)
        time.sleep(0.02)


def test_se_reveille_sans_bouger(essai):
    e = essai()
    avant = e.nano.angles
    e.pilote.connecter()
    time.sleep(1)
    assert e.ecart() < 1
    assert max(abs(v - avant[j]) for j, v in e.nano.angles.items()) < 3  # it sags a little while waking up
    assert e.demandes == 1  # the turns were unknown: someone was asked


def test_se_reveille_bras_tendu_sans_bouger(essai):
    """Straight elbow, arm to the side: the correction of the bending must neither move it nor look like a power cut (12, i3)."""
    e = essai(pose={"j2": 90, "j3": 0, "j4": 0})
    e.pilote.connecter()
    avant = e.nano.angles
    time.sleep(1.5)
    assert not e.pilote.arret and max(abs(v - avant[j]) for j, v in e.nano.angles.items()) < 2
    assert abs(e.pilote.pose["j4"] - e.nano.angles["j4"]) < 6


def test_sans_personne_il_refuse_de_deviner(essai):
    e = essai()
    with pytest.raises(NanoErreur, match="lance nano-s et dis-lui"):
        e.nouveau(choisir=False).connecter()
    assert not any(s.lire("torque_enable") for s in e.nano.servos.values())


def test_ni_replie_ni_debout_on_le_replie_a_la_main(essai):
    """After a power cut, « 0 », or an answer that the motors contradict: how to fold it by hand, and nothing moves."""
    e = essai()
    with e.nano.verrou:
        e.nano.corps.d.qpos[3] = math.radians(-60)  # the elbow, open
    for reponse in (None, 0, 1):
        p = e.nouveau()
        p.choisir = lambda poses, r=reponse: None if r is None else poses[r]
        with pytest.raises(NanoErreur, match="Range le bras dans son pli.*Relance nano-s"):
            p.connecter()
        e.pilote = p
    assert not any(s.lire("torque_enable") for s in e.nano.servos.values())
    e.replier_a_la_main()
    e.pilote = e.nouveau().connecter()
    assert e.ecart() < 2


def test_va_ou_on_lui_dit(essai):
    e = essai()
    e.pilote.connecter()
    but = {**POSES["repos"], "j2": 20, "j3": 40, "j4": -100, "j7": 60}
    tenir(e, 7, but)
    assert all(abs(e.nano.angles[j] - but[j]) < 3 for j in AXES), e.nano.angles


def test_la_base_avance_puis_s_arrete_sans_ordre(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 2, base=(0.1, 0, 0))
    x, y, cap = e.nano.corps.base
    assert 0.12 < x < 0.22 and abs(y) < 0.01 and abs(cap) < 0.02
    assert e.pilote.base_mesuree[0] == pytest.approx(0.1, abs=0.02)
    time.sleep(1.2)
    assert max(map(abs, e.nano.corps.vitesse_roue.values())) < 0.05


def test_refuse_de_se_toucher(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 9, {**POSES["repos"], "j3": 113, "j4": -40})
    from nano_s.geometrie import jeu

    assert jeu(e.nano.angles)[0] > 8
    assert "trop près" in e.pilote.alerte


def test_deplie_et_replie(essai):
    e = essai(pose="replie")
    e.pilote.connecter()
    assert abs(e.pilote.pose["j1"] - 180) < 4
    e.pilote.suivre(DEPLIAGE)
    assert max(abs(v - POSES["repos"][j]) for j, v in e.nano.angles.items()) < 5
    vus, fil = [], threading.Thread(target=e.pilote.suivre, args=(DEPLIAGE[::-1],))
    fil.start()
    while fil.is_alive():
        vus.append(e.nano.angles)
        time.sleep(0.02)
    assert abs(e.nano.angles["j1"] - 180) < 2 and max(q["j3"] for q in vus) < 113.3  # J3 touches at 113.9
    pli = [q for q in vus if q["j1"] > 5]
    assert max(q["j5"] for q in pli) < -99 and all(abs(q["j6"] + 80) < 1 for q in pli)  # the wrist is there before the S leans


def test_jamais_plus_vite_que_prevu(essai):
    e = essai()
    e.pilote.connecter()
    pire = {}
    avant, t = e.nano.angles, time.monotonic()
    fin = t + 3
    while time.monotonic() < fin:
        e.pilote.viser({**POSES["repos"], "j2": 60, "j4": -60})
        time.sleep(0.1)
        ici, t2 = e.nano.angles, time.monotonic()
        pire = {j: max(pire.get(j, 0), abs(ici[j] - avant[j]) / (t2 - t)) for j in AXES}
        avant, t = ici, t2
    assert all(pire[j] < AXES[j].vitesse * 1.35 for j in AXES), pire


def test_j1_a_mi_vitesse_bras_sorti(essai, monkeypatch):
    """What the foot of the S stands with the arm out (02-structure)."""
    e = essai()
    e.pilote.connecter()
    vite = []

    def mesurer(vrai=e.pilote._avancer):
        def tour(dt):
            avant = e.pilote.consigne[0]
            vrai(dt)
            vite.append(abs(e.pilote.consigne[0] - avant) / dt)

        return tour

    monkeypatch.setattr(e.pilote, "_avancer", mesurer())
    sorti = {**POSES["repos"], "j3": 40, "j4": -60}
    for pose, mini, maxi in ((sorti, 0.4, 0.51), (POSES["repos"], 0.6, 0.9)):  # arm folded, its torque ceiling is what holds it back
        e.pilote.suivre([pose, {**pose, "j1": 8}])
        assert mini < max(vite) / AXES["j1"].vitesse <= maxi, pose
        e.pilote.suivre([pose])
        vite.clear()


def test_j2_finit_toujours_du_meme_cote(essai):
    """Its gearbox has play, and no weight takes it up: 12 mm at the hand. Coming back, it goes a little too far first."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 3, {**POSES["repos"], "j2": 25})
    vus, fin = [], time.monotonic() + 4
    while time.monotonic() < fin:
        tenir(e, 0.05, {**POSES["repos"], "j2": 10})
        vus.append(e.pilote.consigne[1])
    assert min(vus) == pytest.approx(10 - JEU_J2, abs=0.1) and vus[-1] == pytest.approx(10, abs=0.05)


@pytest.mark.parametrize("corrige", [True, False])
def test_interrupteur_de_la_fleche(essai, monkeypatch, corrige):
    monkeypatch.setattr(pilote, "FLECHE", float(corrige))
    e = essai()
    e.pilote = e.nouveau()
    e.pilote.connecter()
    but = {**POSES["repos"], "j3": 45, "j4": -80}
    tenir(e, 6, but)
    ecart = np.array([but[j] - v for j, v in e.nano.angles.items()])
    assert bool(abs(ecart[:6]).max() > 0.6) is corrige, ecart  # lifted, or left where the order says
    assert e.pilote.pose["j3"] == pytest.approx(45, abs=0.4)  # what Nano says of itself is where the hand is


def test_une_main_en_retard_arrete_le_pliage(essai):
    """The palm would enter the foot of the S: J1 does not start while the wrist is not in its place."""
    e = essai()
    e.pilote.connecter()
    e.nano.corps.m.dof_damping[4] = 1e6  # J5 is stuck
    with pytest.raises(NanoErreur, match="J5"):
        e.pilote.suivre(DEPLIAGE[::-1])
    assert abs(e.nano.angles["j1"]) < 1
