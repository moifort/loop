"""The lever bench (15-essais, E3 to E6) on the virtual servos: yes to a good servo, no to a hot one, to one that lets go, to a
missing stop. The nine cases of 15."""
import itertools
import math
import re
import threading
from dataclasses import replace

import pytest

from nano_s import essai_levier as levier
from nano_s.config import AXES, POSES, SERVOS
from nano_s.diagnostic import echelle
from nano_s.fleche import couples
from nano_s.virtuel.bus import NanoVirtuel


def mur(n, j, deg):
    """A wooden stop in front of the joint."""
    i, c = list(AXES).index(j), n.corps
    libre, limite = c._butees, c.d.qpos[i] + math.radians(deg)

    def butees():
        libre()
        if c.d.qpos[i] > limite:
            c.d.qpos[i], c.d.qvel[i] = limite, 0.0

    c._butees = butees


def chaud(n, j):
    """The servo reports one more degree every few readings, whatever the body says."""
    t, vrai = itertools.count(30), n.corps._mesures

    def mesures(couple, dt):
        r = vrai(couple, dt)
        r[j]["temperature"] = 30 + next(t) * 0.05
        return r

    n.corps._mesures = mesures


def triple(n, j):
    vrai = n.servos[j].mesurer
    n.servos[j].mesurer = lambda *a, **k: vrai(*a[:5], 3 * a[5], *a[6:], **k)


def lacher(b):
    threading.Timer(3, lambda: b.moteurs.disable_torque("s")).start()


LIBRE = {"j3": 0, "j4": 0}
CAS = {
    "bon servo": (True, "j4", LIBRE, {}, lambda b: levier.tenir(b, 0.2, 0.1)),
    "courant annoncé trois fois trop haut": (True, "j4", LIBRE, {"avant": lambda n, j: triple(n, j)}, lambda b: levier.tenir(b, 0.1, 0.1)),
    "chauffe": (False, "j4", LIBRE, {"avant": chaud}, lambda b: levier.tenir(b, 0.4, 0.1)),
    "lâche en route": (False, "j4", LIBRE, {}, lambda b: (lacher(b), levier.tenir(b, 0.2, 0.1))[1]),
    "va et vient": (True, "j4", LIBRE, {}, lambda b: levier.va(b, 3, 40)),
    "avec le bloc": (True, "j2", {}, {"bloc": True, "kg": 2}, lambda b: levier.va(b, 2, 30)),
    "lentement, pour le rendement": (True, "j2", {}, {"bloc": True, "kg": 2}, lambda b: levier.va(b, 3, 20, 0.1)),
    "petit servo sans poids": (True, "j6", {}, {"kg": 0, "modele": "sts3215"}, lambda b: levier.va(b, 3, 40)),
    "contre une cale": (True, "j4", LIBRE, {"avant": lambda n, j: mur(n, j, 20)}, lambda b: levier.arrets(b, 4, 20)),
    "cale oubliée": (False, "j4", LIBRE, {}, lambda b: levier.arrets(b, 2, 20)),
}


@pytest.mark.parametrize("cas", CAS)
def test_le_levier_dit_oui_ou_non(cas, tmp_path, monkeypatch, capsys):
    attendu, j, pose, o, essai = CAS[cas]
    monkeypatch.chdir(tmp_path)
    with NanoVirtuel(pose=pose, montage={j: (300, 1)}) as n:
        b = levier.Banc(n.ports["bras"], AXES[j].id, o.get("modele", "st3200"), o.get("bloc", False), o.get("kg", 0.5), lambda _: "", print)
        o.get("avant", lambda n, j: None)(n, j)
        try:
            assert essai(b) is attendu
        finally:
            b.finir("test")
        assert n.servos[j].lire("torque_enable") == 0
    assert ("dans COURANT_LU" in capsys.readouterr().out) is ("trois fois" in cas)
    assert (journal := list(tmp_path.glob("essai-test-*.csv"))) and journal[0].read_text().startswith("seconde;degres;temperature")


@pytest.mark.parametrize("vrai", [1.0, 1.4], ids=["comme la fiche", "40 % plus fort"])
def test_pese_la_limite_de_couple(vrai, tmp_path, monkeypatch, capsys):
    """Nobody publishes what the torque limit of the ST-3200 is worth in N·m: a stronger motor would go over the ceilings of the frame."""
    monkeypatch.chdir(tmp_path)
    pose = {**POSES["repos"], **LIBRE}
    with NanoVirtuel(pose=LIBRE, montage={"j4": (300, 1)}, charge=0.5) as n:
        n.corps.servo["j4"] = replace(n.corps.servo["j4"], calage=19.6 * vrai)
        for j in set(AXES) - {"j4"}:  # the others hold: an unpowered joint carries no load to the next in this body
            s = n.servos[j]
            s.ecrire("goal_position", s.lire("present_position")), s.ecrire("torque_enable", 1)
        kg = (abs(couples(pose, 0.5)["j4"]) - levier.NU) / 9.81 / levier.BRAS
        b = levier.Banc(n.ports["bras"], 4, "st3200", False, kg, lambda _: "", print)
        try:
            levier.tenir(b, 0.02, 0.1)
        finally:
            b.finir("test")
    dit = capsys.readouterr().out
    assert float(re.search(r"blocage réel : ([\d.]+) N·m", dit)[1]) == pytest.approx(19.6 * vrai, rel=0.15), dit
    assert ("dans SERVOS" in dit) is (vrai > 1), dit


def test_une_charge_trop_lourde_est_refusee(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with NanoVirtuel(pose=LIBRE) as n, pytest.raises(levier.NanoErreur, match="accroche moins lourd"):
        levier.Banc(n.ports["bras"], 4, "st3200", False, 5.0, lambda _: "", print)


def test_un_servo_qui_n_annonce_pas_son_courant():
    """Register 69 is not published for the ST-3200: it may read 0. Writing 0.0 in the settings would stop every reading."""
    assert echelle("st3200", 0.0, 5.0).startswith("! le st3200 n’annonce presque aucun courant") and "COURANT_LU" not in echelle("st3200", 0.0, 5.0)
    assert "écris 0.2 pour st3200 dans COURANT_LU" in echelle("st3200", 0.2 * SERVOS["st3200"].courant * 5 / SERVOS["st3200"].calage, 5.0)
