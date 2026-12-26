"""Keyboard and leader, without a terminal nor an arm."""
import time

import pytest

from nano_s.commande import BASE, TOUCHES, Clavier, Leader
from nano_s.config import AXES, POSES
from nano_s.geometrie import FOND_PINCE, reperes

REPOS = POSES["repos"]


def test_une_touche_avance_puis_se_lache():
    c = Clavier()
    c.recevoir("\x1b[A", time.monotonic())
    assert c.lire(REPOS, 0.02)[1] == (BASE[0], 0, 0)
    c.tenues["\x1b[A"] = (0, 0)
    assert c.lire(REPOS, 0.02)[1] == (0, 0, 0)


def test_repetition_du_clavier():
    c, t = Clavier(), time.monotonic()
    c.recevoir("f", t)
    assert c.tenues["f"][1] == pytest.approx(t + 0.6)
    c.recevoir("f", t + 0.5)
    assert c.tenues["f"][1] == pytest.approx(t + 0.65)


def test_les_butees_tiennent():
    c = Clavier()
    c.recevoir("f", time.monotonic())
    cible = REPOS
    for _ in range(500):
        cible, _ = c.lire(cible, 0.1)
        c.recevoir("f", time.monotonic())
    assert cible["j3"] == AXES["j3"].maxi and "j1" not in cible


def test_espace_coupe_tout():
    c = Clavier()
    c.recevoir("\x1b[Af ", time.monotonic())
    assert c.lire(REPOS, 0.02) == ({j: REPOS[j] for j in REPOS if j != "j1"}, (0, 0, 0)) and c.commandes == [" "]


class FauxLeader:
    q = {"shoulder_pan": 10.0, "shoulder_lift": -30.0, "elbow_flex": 5.0, "wrist_flex": 0.0, "wrist_roll": 0.0, "gripper": 50.0}

    def get_action(self):
        return {f"{k}.pos": v for k, v in self.q.items()}


def test_le_leader_part_de_la_ou_est_nano():
    lead = Leader(bras=FauxLeader())
    cible, _ = lead.lire(REPOS, 0.02)
    assert all(cible[j] == REPOS[j] for j in ("j2", "j3", "j4", "j5", "j6", "j7"))  # the gripper too: it may hold a glass
    lead.bras.q = {**FauxLeader.q, "shoulder_lift": -20.0}
    assert lead.lire(cible, 0.02)[0]["j3"] == REPOS["j3"] + 10


def test_la_pince_du_leader_reprend_la_main_au_passage():
    """Leader's gripper open at 40° of ours, Nano's closed on a glass at 5: it only follows once the leader's has come down to 5."""
    lead, cible, vus = Leader(bras=FauxLeader(), clavier=False), {**REPOS, "j7": 5.0}, []
    for ouverture in (50, 30, 10, 5, 20, 40):
        lead.bras.q = {**FauxLeader.q, "gripper": ouverture}
        cible, _ = lead.lire(cible, 0.02)
        vus.append(round(cible["j7"]))
    assert vus == [5, 5, 5, 4, 16, 32]


def test_manette():
    """Sticks, triggers and dead zone, with a pad made of plain values, named as SDL names them."""
    from collections import defaultdict
    from types import SimpleNamespace as N

    import pygame

    from nano_s.commande import Manette

    m, axes, boutons, presses = Manette(), defaultdict(int), defaultdict(int), [N(button=pygame.CONTROLLER_BUTTON_START)]
    axes[pygame.CONTROLLER_AXIS_LEFTY], axes[pygame.CONTROLLER_AXIS_LEFTX] = -32767, 1500  # forward, and a stick that is not quite centred
    noms = {n: getattr(pygame, n) for n in dir(pygame) if n.startswith("CONTROLLER")}
    m.pygame = N(event=N(get=lambda _: [presses.pop()] if presses else []), **noms)
    m.commandes, m.m = [], N(get_axis=lambda i: axes[i], get_button=lambda i: boutons[i], attached=lambda: True)
    cible, base = m.lire(REPOS, 0.02)
    assert base == (BASE[0], 0, 0) and m.commandes == ["\n"]
    assert cible == {j: REPOS[j] for j in REPOS if j != "j1"}
    axes[pygame.CONTROLLER_AXIS_TRIGGERRIGHT] = 32767
    assert m.lire(REPOS, 0.02)[0]["j7"] > REPOS["j7"]
    presses.append(N(button=pygame.CONTROLLER_BUTTON_B)), m.lire(REPOS, 0.02)
    assert m.commandes[-1] == " "


@pytest.mark.parametrize("j1", [0, 180])
@pytest.mark.parametrize(("touche", "axe", "signe"), [("f", 2, -1), ("r", 2, 1), ("g", 2, -1), ("h", 2, -1), ("k", 1, -1), ("i", 1, 1)])
def test_la_meme_touche_fait_la_meme_chose_s_couche(j1, touche, axe, signe):
    """f lowers the hand and k takes it to the right, S up or lying: lying, the arm hangs upside down."""
    q = {**POSES["repos"], "j1": j1, "j3": 20 if j1 else 60, "j4": -40 if j1 else -100}
    c = Clavier()
    c.envers = j1 > 90
    c.recevoir(touche, time.monotonic())
    apres = {**q, **c.lire(q, 0.1)[0]}
    main = [reperes(p)["main"] @ (*FOND_PINCE, 1) for p in (q, apres)]
    assert (main[1] - main[0])[axe] * signe > 0.3


def test_les_touches_sont_a_la_meme_place_sur_un_clavier_francais():
    """AZERTY and QWERTY only disagree on these. LeRobot's own keyboard uses them: GUIDE.md tells it the layout."""
    assert not set("aqzwm,;:!") & TOUCHES.keys()
