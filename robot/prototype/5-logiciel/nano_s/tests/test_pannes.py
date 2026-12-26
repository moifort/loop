"""What breaks on a real robot, one test each. The driver never knows that a simulator is behind the port."""
import math
import os
import re
import signal
import subprocess
import sys
import threading
import time
from dataclasses import replace

import pytest
from test_pilote import tenir

from nano_s import garde, pilote
from nano_s.config import AXES, DEPLIAGE, POSES, ROUES, SERVOS, SORTIE
from nano_s.fleche import couples
from nano_s.moteurs import NanoErreur


def attendre(condition, secondes=3.0):
    fin = time.monotonic() + secondes
    while time.monotonic() < fin:
        if condition():
            return True
        time.sleep(0.02)
    return False


def roues_arretees(e):
    return max(map(abs, e.nano.corps.vitesse_roue.values())) < 0.05


# ---- before moving
@pytest.mark.parametrize(("muets", "ou"), [
    ("j5", r"J5 .* ne répond pas .*ses prises"),
    ("j5 j6 j7", "le fusible de l’avant-bras"),
    ("j3 j4 j5 j6 j7", "la prise de J3 à J7 sur la carte du bras"),
    ("j1 j2", "la voie 1 du porte-fusibles"),
    ("j1 j2 j3 j4 j5 j6 j7", "le fil noir et les deux prises de la carte du bras"),
    ("j2 j6", r"J2 .* ne répond pas .*\n.*J6 .* ne répond pas"),
])  # fmt: skip
def test_moteurs_muets_dit_ou(essai, muets, ou):
    """The motors that fall silent together name the fuse or the wire they share."""
    e = essai()
    for j in muets.split():
        e.nano.servos[j].couper()
    with pytest.raises(NanoErreur, match=ou):
        e.pilote.connecter()


def test_limite_de_couple_relue(essai, monkeypatch):
    """A servo that keeps its full torque would break the S: Nano does not start."""
    e = essai()
    j3 = e.nano.servos["j3"]
    monkeypatch.setattr(j3, "stocker", lambda a, d, vrai=j3.stocker: None if a == 48 else vrai(a, d))
    with pytest.raises(NanoErreur, match=r"J3 .* n’a pas pris sa limite de couple"):
        e.pilote.connecter()


def test_deux_identifiants_egaux(essai):
    e = essai()
    e.nano.servos["j5"].ecrire("id", 3)
    with pytest.raises(NanoErreur, match="deux moteurs répondent au numéro 3, et personne au 5"):
        e.pilote.connecter()


def test_mauvais_moteur(essai):
    e = essai()
    e.nano.servos["j5"].ecrire("model_number", 777)
    with pytest.raises(NanoErreur, match="est un sts3215, il faut un sts3250"):
        e.pilote.connecter()


def test_moteur_change_apres_calibration(essai):
    e = essai()
    e.nano.servos["j5"].ecrire("homing_offset", 0)
    with pytest.raises(NanoErreur, match="nano-calibrer j5"):
        e.pilote.connecter()


def test_arret_d_urgence_enfonce(essai):
    e = essai()
    e.nano.arret_urgence()
    with pytest.raises(NanoErreur, match="arrêt d’urgence"):
        e.pilote.connecter()


# ---- while moving
def test_trames_perdues(essai):
    e = essai()
    e.pilote.connecter()
    for b in e.nano.bus.values():
        b.perte = b.brouillage = 0.05
    but = {**POSES["repos"], "j4": -90}
    tenir(e, 4, but, (0.05, 0, 0))
    assert not e.pilote.arret and abs(e.nano.angles["j4"] + 90) < 3


def test_cable_coupe_en_mouvement(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, {**POSES["repos"], "j3": 40}, (0.1, 0, 0))
    for j in ("j5", "j6", "j7"):
        e.nano.servos[j].couper()
    assert attendre(lambda: e.pilote.arret and roues_arretees(e), 2)
    assert attendre(lambda: "fusible de l’avant-bras" in e.pilote.arret)
    j3 = e.nano.angles["j3"]
    time.sleep(1)
    assert abs(e.nano.angles["j3"] - j3) < 1.5  # what still has power holds
    with pytest.raises(NanoErreur):
        e.pilote.viser({"j3": 60})


def test_usb_des_roues_arrache_puis_remis(essai, monkeypatch):
    e = essai()
    monkeypatch.setattr(pilote, "HUB", 0.5)
    e.pilote.connecter()
    tenir(e, 1, base=(0.1, 0, 0))
    assert not roues_arretees(e)
    e.nano.bus["roues"].debrancher()
    assert attendre(lambda: roues_arretees(e), 1)  # their relay has opened: no order can reach them any more
    assert e.nano.relais.read_text() == "0"
    assert attendre(lambda: "la carte USB de la roue avant gauche a disparu" in e.pilote.arret)
    e.nano.bus["roues"].brancher()
    ou = e.nano.corps.base[0]
    e.pilote.reprendre()
    tenir(e, 1.5, {**POSES["repos"], "j4": -100}, (0.1, 0, 0))
    assert e.nano.relais.read_text() == "0" and e.nano.corps.base[0] - ou < 0.01  # closed now, it would take 46 A
    assert not e.pilote.arret and "les roues n’ont plus de courant" in e.pilote.alerte
    assert e.nano.angles["j4"] > -115 and e.demandes == 1  # the arm works, it never lost its power


def test_le_relais_des_roues_ne_se_referme_que_bouton_enfonce(essai, monkeypatch):
    """After a failure: press while holding the arm, Enter, the relay closes on dead motors, release, Enter, it rolls."""
    e, fermes = essai(), []
    vrai = garde.Garde
    monkeypatch.setattr(pilote, "Garde", lambda: fermes.append((e.nano.urgence, e.nano.corps.alim_moteurs)) or vrai())
    e.pilote.connecter()
    e.pilote.garde.couper()  # whatever the reason
    assert attendre(lambda: e.pilote.arret, 1)
    e.pilote.reprendre()
    tenir(e, 0.5, base=(0.1, 0, 0))
    assert not fermes and e.nano.relais.read_text() == "0"
    e.nano.arret_urgence()
    assert attendre(lambda: "arrêt d’urgence" in e.pilote.arret, 1)
    e.nano.corps.tenus = set(AXES)
    time.sleep(0.8)
    with pytest.raises(NanoErreur, match="relâche l’arrêt d’urgence, puis reprends"):
        e.pilote.reprendre()
    assert fermes == [(True, False)] and e.nano.relais.read_text() == "1"
    with pytest.raises(NanoErreur, match="relève le bouton"):  # not twice
        e.pilote.reprendre()
    e.nano.arret_urgence(False)
    e.pilote.reprendre()
    ou = e.nano.corps.base[0]
    tenir(e, 1.5, base=(0.1, 0, 0))
    assert e.nano.corps.base[0] - ou > 0.05 and len(fermes) == 1


def test_arret_d_urgence_puis_reprise_sans_a_coup(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 3, {**POSES["repos"], "j3": 20, "j4": -60})
    e.nano.arret_urgence()  # the hub goes too, with the arm's adapter
    assert attendre(lambda: "arrêt d’urgence" in e.pilote.arret, 0.2)
    avant, fin = e.nano.angles, time.monotonic() + 10
    while time.sleep(0.3) or max(abs(v - avant[j]) for j, v in e.nano.angles.items()) > 0.3 and time.monotonic() < fin:
        avant = e.nano.angles  # it falls slowly
    with pytest.raises(NanoErreur, match="relève le bouton"):
        e.pilote.reprendre()
    e.replier_a_la_main()  # as the message asks
    e.nano.arret_urgence(False)
    time.sleep(0.1)
    assert not any(s.lire("torque_enable") for s in e.nano.servos.values())  # power alone wakes nothing up
    avant = e.nano.angles
    assert avant["j3"] > 40  # it fell
    e.pilote.reprendre()  # waits for the hub by itself
    assert e.demandes == 2
    pire = (0,)
    for _ in range(50):
        pire = max(pire, *((abs(v - avant[j]), j, avant[j], v) for j, v in e.nano.angles.items()))
        time.sleep(0.02)
    assert pire[0] < 4 and not e.pilote.arret, pire


def test_un_servo_redemarre_seul(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 3, {**POSES["repos"], "j2": 60})
    j2 = e.nano.angles["j2"]
    assert j2 > 15
    with e.nano.verrou:
        e.nano.servos["j2"].couper(), e.nano.servos["j2"].allumer()
        e.nano.servos["j2"].tours += 1  # whichever turn it wakes up on
    assert attendre(lambda: e.pilote.arret)
    assert "perdu le courant" in e.pilote.arret
    time.sleep(1)
    assert abs(e.nano.angles["j2"] - j2) < 5  # it does not run after the lost turn
    with pytest.raises(NanoErreur, match="J2 .* n’est pas à sa place.*pli"):  # its turns can only be found again in a known pose
        e.pilote.reprendre()
    assert e.demandes == 2 and abs(e.nano.angles["j2"] - j2) < 5


def test_relais_de_l_arret_colle(essai):
    """The button is pressed but the power stays. Wheels off, arm held: a sensor cannot tell this from a wire that is off."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, base=(0.1, 0, 0))
    e.nano.relais_colle = True
    e.nano.arret_urgence()
    assert attendre(lambda: e.pilote.arret == pilote.RELAIS_COLLE, 2)
    assert roues_arretees(e) and e.nano.relais.read_text() == "0"
    assert all(e.nano.servos[j].lire("torque_enable") for j in AXES)
    with pytest.raises(NanoErreur, match="change le relais"):
        e.pilote.reprendre()


@pytest.mark.parametrize("duree", [0.1, 1.0])
def test_le_fil_du_bouton_saute_en_marche(essai, duree):
    """Arm out to the side, rolling. Nobody has touched the button: only the wheels stop (12, h1: the S used to fall)."""
    pose = {**POSES["repos"], "j2": 90, "j3": 0, "j4": -60}
    e = essai(pose=pose)
    e.pilote.connecter()
    tenir(e, 1, pose, (0.1, 0, 0))
    avant = e.nano.angles
    e.nano.bouton.write_text("0")
    time.sleep(duree)
    e.nano.bouton.write_text("1")
    time.sleep(2)
    assert "arrêt d’urgence" in e.pilote.arret and roues_arretees(e)
    assert max(abs(v - avant[j]) for j, v in e.nano.angles.items()) < 2 and all(e.nano.servos[j].lire("torque_enable") for j in AXES)
    e.pilote.reprendre()  # enough to fold; the wheels wait until the stop has been tried again
    tenir(e, 1.5, {**pose, "j4": -75}, (0.1, 0, 0))
    assert e.nano.angles["j4"] < -64 and not e.pilote.arret
    if duree > 0.5:
        assert roues_arretees(e) and "les roues n’ont plus de courant" in e.pilote.alerte


def test_un_codeur_qui_saute_ne_lache_pas_le_bras(essai, monkeypatch):
    """J3 suddenly reads 58° away, without having lost its power: stop, full torque kept, and its turns are asked again."""
    e = essai(pose={**POSES["repos"], "j3": 20, "j4": -40})
    e.pilote.connecter()
    tenir(e, 1)
    avant, s = e.nano.angles, e.nano.servos["j3"]
    vrai, saut = s.mesurer, [3000]
    monkeypatch.setattr(s, "mesurer", lambda *a, **k: (vrai(*a, **k), s.ecrire_brut("present_position", s.lire("present_position") + saut[0])))
    assert attendre(lambda: e.pilote.arret, 2) and "J3 (épaule) : sa position a sauté" in e.pilote.arret
    saut[0] = 0
    time.sleep(1)
    assert s.lire("torque_enable") == 1 and s.lire("torque_limit") >= AXES["j3"].limite and abs(e.nano.angles["j3"] - avant["j3"]) < 3
    e.demandes = 0
    with pytest.raises(NanoErreur, match="n’est pas à sa place"):
        e.pilote.reprendre()
    assert e.demandes == 1 and abs(e.nano.angles["j3"] - avant["j3"]) < 3


def test_fil_du_bouton_debranche(essai):
    e = essai()
    e.nano.bouton.write_text("0")
    with pytest.raises(NanoErreur, match="arrêt d’urgence est enfoncé"):
        e.pilote.connecter()


@pytest.mark.parametrize(("volts", "dit"), [(11.2, ""), (10.9, "deux fois moins vite"), (10.7, "mets-le en charge")])
def test_batterie_au_repos(essai, volts, dit):
    e = essai()
    e.nano.corps.tension_batterie = volts
    time.sleep(0.1)
    e.pilote.connecter()
    tenir(e, 1.5, base=(0.12, 0, 0))
    assert (dit in e.pilote.alerte) if dit else not e.pilote.alerte
    assert e.nano.corps.vitesse_roue["roue_avg"] * 0.048 == pytest.approx(0.06 if dit else 0.12, abs=0.015)
    assert not e.pilote.arret


@pytest.mark.parametrize(("au_repos", "dit"), [(None, "batterie vide : replie Nano tout de suite"), (12.0, "Soulage le bras")], ids=["vide", "elle ne faiblit que sous l'effort"])
def test_tension_basse_sous_charge(essai, monkeypatch, au_repos, dit):
    if au_repos:
        monkeypatch.setattr(pilote.Pilote, "repos", property(lambda self: au_repos, lambda self, v: None), raising=False)
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, base=(0.1, 0, 0))
    e.nano.corps.tension_batterie = 7.5
    tenir(e, 3, base=(0.1, 0, 0))
    assert roues_arretees(e) and dit in e.pilote.alerte and not e.pilote.arret


def test_tension_a_la_limite_ne_bavarde_pas(essai):
    """Around 8.5 V the voltage goes up and down with the load: one message, wheels that stay stopped, no joint accused."""
    e = essai()
    e.pilote.connecter()
    e.nano.corps.tension_batterie = 8.4
    tenir(e, 4, base=(0.1, 0, 0))
    assert roues_arretees(e)
    dits, roulent, fin = [], False, time.monotonic() + 5
    while time.monotonic() < fin:
        e.nano.corps.tension_batterie = 8.5 + 0.3 * math.sin(4 * time.monotonic())
        tenir(e, 0.1, base=(0.1, 0, 0))
        dits.append(re.sub(r"[\d,]+", "", e.pilote.alerte))
        roulent |= not roues_arretees(e)
    assert not roulent and len(set(dits)) == 1 and dits[0].startswith("batterie vide"), set(dits)


def test_tension_basse_a_un_seul_servo(essai):
    """One servo alone is low: its plug or its wire, and it is named."""
    e = essai()
    e.pilote.connecter()
    e.pilote.lisse[:, 1] = 12
    with e.pilote.verrou:
        e.pilote.lisse[3, 1] = 8
        e.pilote._surveiller(0.02)
        assert "V à J4 (coude) : Nano force" in e.pilote._alerte


@pytest.mark.parametrize(("ampere", "dit"), [(360, "les roues attendent"), (900, "Nano force")])
def test_les_roues_attendent_quand_le_bras_force(essai, ampere, dit):
    """Never the two peaks together: over 8 A in the arm the wheels stop, over 15 A in all the arm slows down too."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, base=(0.1, 0, 0))
    assert not roues_arretees(e)
    vrai = e.nano.corps.servo["j3"]
    e.nano.corps.servo["j3"] = replace(vrai, courant=ampere)  # holding the arm now takes a peak's current
    tenir(e, 1.5, base=(0.1, 0, 0))
    assert roues_arretees(e) and dit in e.pilote.alerte and not e.pilote.arret, e.pilote.courant
    e.nano.corps.servo["j3"] = vrai
    tenir(e, 2.5, base=(0.1, 0, 0))
    assert not roues_arretees(e) and not e.pilote.alerte


def test_surchauffe_ralentit(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5)
    e.nano.corps.temperature["j4"] = 57.0
    e.nano.corps.chauffe = 0
    tenir(e, 3)
    avant, t = e.nano.angles["j4"], time.monotonic()
    tenir(e, 2, {**POSES["repos"], "j4": 0})
    v = (e.nano.angles["j4"] - avant) / (time.monotonic() - t)
    assert "Nano ralentit" in e.pilote.alerte
    assert 5 < v < 0.35 * AXES["j4"].vitesse


def test_surchauffe_arrete_puis_laisse_replier(essai):
    """At 60 °C Nano stops. Folding is the only way to unload its motors: it is allowed, at a walk."""
    e = essai()
    e.pilote.connecter()
    e.nano.corps.temperature["j3"], e.nano.corps.chauffe = 64.0, 0
    assert attendre(lambda: "J3 (épaule) est à 60 °C → pose ce que Nano tient" in e.pilote.arret, 6), e.pilote.arret
    e.pilote.reprendre()
    avant = e.nano.angles["j4"]
    tenir(e, 2, {**POSES["repos"], "j4": -90})
    assert not e.pilote.arret and 3 < e.nano.angles["j4"] - avant < 0.3 * 2 * AXES["j4"].vitesse


def test_les_roues_se_reposent(essai, monkeypatch):
    """Small motors: 60 °C after 2 minutes sideways, in the worst case. At most 30 % of the time once the reserve is used."""
    monkeypatch.setattr(pilote, "ROULE", 1.2)
    e = essai()
    e.pilote.connecter()
    vus, debut = [], time.monotonic()
    while time.monotonic() - debut < 9:
        tenir(e, 0.05, {**POSES["repos"], "j4": -110}, (0.1, 0, 0))
        vus.append((time.monotonic() - debut, not roues_arretees(e), e.pilote.alerte))
    assert vus[10][1] and any(re.search(r"les roues se reposent, elles repartent dans \d+ s", a) for *_, a in vus), vus[-1]
    apres = [roule for t, roule, _ in vus if t > 2.5]
    assert 0.1 < sum(apres) / len(apres) < 0.42
    assert abs(e.nano.angles["j4"] + 110) < 2 and not e.pilote.arret  # the arm works meanwhile


def test_une_roue_a_60_degres_fait_une_pause(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5, base=(0.1, 0, 0))
    e.nano.corps.temperature["roue_arg"], e.nano.corps.chauffe = 66.0, 0
    tenir(e, 3.5, base=(0.1, 0, 0))
    assert roues_arretees(e) and "elles repartent à 50 °C, elles sont à 6" in e.pilote.alerte and not e.pilote.arret
    e.nano.corps.temperature["roue_arg"] = 40.0
    tenir(e, 2.5, base=(0.1, 0, 0))
    assert not roues_arretees(e)


def test_axe_bloque(essai):
    e = essai()
    e.pilote.connecter()
    e.nano.corps.m.dof_damping[1] = 1e6  # J2 is stuck
    with pytest.raises(NanoErreur, match=r"J2 .* n’arrive plus à suivre"):
        tenir(e, 6, {**POSES["repos"], "j2": 60})
    assert abs(e.pilote.consigne[1] - e.pilote.mesure[1]) < 1  # it no longer pushes


def test_plafonds_de_l_ossature():
    """16-contre-structure: more than this behind the block and S1, S2-2 or S3-1 breaks; at J6, the wrist. Full battery included."""
    assert [AXES[j].couple for j in ("j1", "j2", "j3", "j4", "j6")] == [24, 20, 20, 7.2, 1.5]
    assert AXES["j6"].limite / 1000 * 2.94 * 12.6 / 12 <= 1.5 and AXES["j4"].limite / 1000 * 19.6 * 12.6 / 12 <= 7.2
    for j in ("j1", "j2", "j3"):
        a = AXES[j]
        assert a.limite / 1000 * 19.6 * 12.6 / 12 * 64 / 14 * 0.9 <= a.couple


@pytest.mark.parametrize("plafond", [True, False], ids=["plafond", "sans_plafond"])
@pytest.mark.parametrize("j", ["j1", "j2", "j3", "j4", "j6"])
def test_axe_bloque_net(essai, monkeypatch, j, plafond):
    """At full speed the joint stops dead, as if a gear had seized. The torque behind the block stays under its ceiling.
    Without the ceiling the limit still holds what the speed ate, for two turns of the loop: enough to go over."""
    if not plafond:
        monkeypatch.setattr(pilote, "PLAFONDS", [790] * 7)
        monkeypatch.setattr(pilote.Pilote, "_possible", lambda self, reste: pilote.VITESSES)
        monkeypatch.setattr(pilote.Pilote, "_trajet", lambda self: 1000)
    e = essai(pose="replie" if j == "j1" else "repos")
    e.nano.corps.tension_batterie = 12.6
    e.pilote.connecter()
    corps, i = e.nano.corps, list(AXES).index(j)
    tourne = lambda: abs(corps.d.qvel[i]) > 0.7 * (0.25 if plafond and j != "j6" else 0.5) * math.radians(AXES[j].vitesse)  # noqa: E731
    if j == "j1":  # it only moves on checked paths

        def va():
            with pytest.raises(NanoErreur):
                e.pilote.suivre(DEPLIAGE)

    else:

        def va():
            with pytest.raises(NanoErreur):
                tenir(e, 9, {**POSES["repos"], j: {"j2": 90, "j3": -30, "j4": -20, "j6": 120}[j]})

    fil = threading.Thread(target=va)
    fil.start()
    assert attendre(tourne, 5), "it must be turning when it seizes"
    with e.nano.verrou:
        corps.sortie[j], sens = 0.0, math.copysign(1, corps.d.qvel[i])
        corps.bloques[j] = float(corps.d.qpos[i]) - math.radians(15) * sens  # Nano may give up before the motor is at its limit: what it holds also turns it back
    fil.join()
    print(f"{j} bloqué net : {corps.sortie[j]:.1f} N·m, plafond {AXES[j].couple}, {e.pilote.arret}")
    assert (corps.sortie[j] <= AXES[j].couple) == plafond, corps.sortie[j]


def test_refuse_le_bras_tendu_s_couche(essai):
    """S lying, arm stretched past its end: with 500 g, J1 would carry more than 24 N·m. Nano stops there, says why, and still comes back."""
    depart = {**POSES["repos"], "j1": 120, "j2": -90, "j3": -60, "j4": -120}
    e = essai(pose=depart)
    e.pilote.connecter()
    tenir(e, 9, {**depart, "j4": 0})
    assert "J1 (bas du S) porterait plus de 24 N·m" in e.pilote.alerte and not e.pilote.arret
    assert 20 < 1.06 * abs(e.pilote._poids(charge=0.5)[0]) <= 24.0
    bloque = e.pilote.pose["j4"]
    tenir(e, 2, depart)
    assert e.pilote.pose["j4"] < bloque - 10 and not e.pilote.alerte


def test_les_poses_de_nano_restent_sous_les_plafonds():
    for a, b in [*zip(DEPLIAGE, DEPLIAGE[1:]), *zip(SORTIE, SORTIE[1:])]:
        for t in range(21):
            porte = couples({j: a[j] + (b[j] - a[j]) * t / 20 for j in a}, 0.5)
            assert all(abs(porte[j]) < 0.8 * AXES[j].couple for j in ("j1", "j2", "j3"))


def test_couple_borne_meme_en_mouvement(essai):
    """S1 and S3 break before the motors stall. The torque at the joint, seen by the physics, stays under the limit."""
    e = essai()
    e.pilote.connecter()
    limites = {j: a.limite / 1000 * SERVOS[a.modele].calage for j, a in AXES.items()}
    assert {j: a.limite / 1000 * SERVOS[a.modele].courant <= a.ampere for j, a in AXES.items()} == dict.fromkeys(AXES, True)
    pire = dict.fromkeys(AXES, 0.0)
    for but in (0, 60):
        fin = time.monotonic() + 2.5
        while time.monotonic() < fin:
            e.pilote.viser({**POSES["repos"], "j2": but / 2, "j3": but, "j4": -120 + but / 2})
            pire = {j: max(pire[j], abs(e.nano.mesures[j]["couple"])) for j in AXES}
            time.sleep(0.005)
    assert all(pire[j] < 1.15 * limites[j] for j in AXES), pire


def test_la_pince_serre_et_garde(essai):
    e = essai()
    e.nano.corps.butee_doigt = 15.0
    e.pilote.connecter()
    fin, serre = time.monotonic() + 3, 0.0
    while time.monotonic() < fin:
        tenir(e, 0.1, {**POSES["repos"], "j7": 0})
        serre = max(serre, -e.nano.mesures["j7"]["charge"])
    assert not e.pilote.arret and 0.3 < serre < 0.4  # squeezes at 0.35, then holds at 0.20: a motor that squeezes gets hot
    assert e.nano.servos["j7"].lire("torque_limit") == 200
    assert e.nano.corps.etape({}, 0.001)["j7"]["charge"] < -0.15
    with e.pilote.verrou:
        e.pilote._arreter("essai")
    time.sleep(0.5)
    assert e.nano.corps.etape({}, 0.001)["j7"]["charge"] < -0.15  # a stop does not drop the glass


# ---- the computer
def test_le_pi_redemarre(essai):
    """The program dies, a new one starts: the arm has held, nobody is asked anything, nothing jumps."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 3, {**POSES["repos"], "j2": 30})
    e.pilote._fin.set(), e.pilote.fil.join()
    e.pilote._fermer_bus(), e.pilote.bouton.fermer(), e.pilote.garde.prise.close()  # what the end of a process does
    avant = e.nano.angles
    e.pilote = e.nouveau(choisir=False).connecter()
    time.sleep(0.5)
    assert max(abs(v - avant[j]) for j, v in e.nano.angles.items()) < 1
    assert e.ecart() < 1


PROGRAMME = """
import sys, time
from nano_s.origine import Fichier
from nano_s.pilote import Pilote
from pathlib import Path
from nano_s import garde
p = Pilote(fichier=Fichier(Path(sys.argv[1])), garde=garde.Garde()).connecter()
while True:
    p.viser(base=(0.1, 0, 0)); time.sleep(.02)
"""


SANS_GARDE = """
from nano_s import garde
class Rien:
    battre = dormir = couper = lambda *a: True
garde.Garde = Rien
"""


@pytest.mark.parametrize(("signal_", "avec_garde"), [(signal.SIGKILL, True), (signal.SIGSTOP, True), (signal.SIGKILL, False)])
def test_programme_tue_ou_fige(essai, tmp_path, signal_, avec_garde):
    """Counter-test, without the guardian: the wheels must run on. Otherwise this test proves nothing."""
    e = essai()
    e.pilote.connecter(), e.pilote.fermer()  # the turns are known from here on
    programme = PROGRAMME if avec_garde else SANS_GARDE + PROGRAMME
    if not avec_garde:
        e.nano.relais.write_text("1")
    p = subprocess.Popen([sys.executable, "-c", programme, str(tmp_path)])
    try:
        assert attendre(lambda: e.nano.corps.base[0] > 0.05, 15)
        os.kill(p.pid, signal_)
        arretees = attendre(lambda: roues_arretees(e), garde.PATIENCE + 2)
        assert arretees is avec_garde
    finally:
        p.kill(), p.wait()


def test_j1_a_l_envers(essai):
    """Someone answered « gauche » for « droite » while calibrating. Folded after a power cut, J1 reads 34° away: refused, nothing moves."""
    e = essai(pose="replie")
    cal = e.fichier.lire()
    decalage, sens = e.nano.montage["j1"]
    from nano_s.origine import calibrer

    cal["j1"] = calibrer(AXES["j1"], decalage, -sens)
    e.fichier.ecrire(cal)
    e.nano.servos["j1"].ecrire("homing_offset", cal["j1"].homing_offset)
    e.nano.servos["j1"].oublier_tours()
    with pytest.raises(NanoErreur, match="J1 .* n’est pas à sa place"):
        e.pilote.connecter()
    assert abs(e.nano.angles["j1"] - 180) < 2


def test_la_garde_meurt_la_premiere(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, base=(0.1, 0, 0))
    e.nano.garde.kill()
    assert attendre(lambda: e.pilote.arret and roues_arretees(e))
    e.pilote.reprendre()
    tenir(e, 1, {**POSES["repos"], "j4": -100}, (0.1, 0, 0))
    assert roues_arretees(e) and e.nano.angles["j4"] > -115  # started again, it leaves the relay open: the motors are live


def test_la_garde_et_le_programme_tues_ensemble(essai, tmp_path):
    """The Raspberry Pi leaves a pin as it was: the service, started again, opens the relay before anything else."""
    e = essai()
    e.pilote.connecter(), e.pilote.fermer()
    p = subprocess.Popen([sys.executable, "-c", PROGRAMME, str(tmp_path)])
    try:
        assert attendre(lambda: e.nano.corps.base[0] > 0.05, 15)
        ancienne = e.nano.garde
        p.kill(), ancienne.kill()
        assert e.nano.relais.read_text() == "1"  # nobody left to open it: this is the defect
        assert attendre(lambda: roues_arretees(e) and e.nano.relais.read_text() == "0", 3)
        assert e.nano.garde.pid != ancienne.pid
    finally:
        p.kill(), p.wait()


def test_une_garde_figee_est_relancee(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5, base=(0.1, 0, 0))
    e.nano.garde.send_signal(signal.SIGSTOP)
    assert attendre(lambda: e.pilote.arret and e.nano.relais.read_text() == "0", 6)


def test_un_seul_programme_a_la_fois(essai):
    e = essai()
    e.pilote.connecter()
    with pytest.raises(NanoErreur, match="un autre programme"):
        garde.Garde()
    tenir(e, 1, base=(0.1, 0, 0))
    assert not roues_arretees(e)  # and the first one has not noticed


@pytest.mark.parametrize("volts", [12.2, 10.8])
def test_se_leve_dix_pour_cent_plus_lourd(essai, volts):
    """The torque left to J1 on the path is short: it must still do for a heavier Nano, and an almost empty battery."""
    e = essai(pose="replie")
    e.nano.corps.m.body_mass *= 1.1
    e.nano.corps.tension_batterie = volts
    e.pilote.connecter()
    e.pilote.suivre(DEPLIAGE)
    assert max(abs(e.nano.angles[j] - v) for j, v in POSES["repos"].items() if j != "j7") < 3
    assert (e.pilote.pire < pilote.LIBRE * 2).all()


@pytest.mark.parametrize("sens", ["lever", "plier"])
def test_quelqu_un_dans_le_chemin_du_s(essai, monkeypatch, sens):
    """A forearm (20 N/mm) 10 cm from the axis of J1, the S at 90°. 120 N at most, nothing left after a second."""
    monkeypatch.setattr(pilote, "ALLURE", 0.5)  # as delivered
    chemin, signe = (DEPLIAGE, -1) if sens == "lever" else (DEPLIAGE[::-1], 1)
    e = essai(pose="replie" if sens == "lever" else "repos")
    e.pilote.connecter()
    dit = []

    def va():
        with pytest.raises(NanoErreur) as x:
            e.pilote.suivre(chemin)
        dit.append(str(x.value))

    fil = threading.Thread(target=va)
    fil.start()
    assert attendre(lambda: (e.nano.angles["j1"] - 90) * signe > 0, 40)
    e.nano.corps.mur = (math.radians(e.nano.angles["j1"]), signe, 200.0)
    pousse, fin = [], time.monotonic() + 4
    while time.monotonic() < fin:
        pousse.append(e.nano.corps.pousse / 0.1)
        time.sleep(0.005)
    fil.join()
    assert max(pousse) < 120 and max(pousse[-100:]) < 5, max(pousse)
    assert "a buté sur quelque chose" in dit[0]
    e.nano.corps.mur = None
    e.pilote.reprendre()  # and it goes on, once the way is free
    assert abs(e.nano.angles["j1"] - 90) < 15


def test_les_roues_calees_restent_sous_six_amperes(essai):
    """Their servo board says "MAX: 6A". At full torque the four of them would take 10.8."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 1, base=(0.15, 0, 0))
    vite = max(map(abs, e.nano.corps.vitesse_roue.values()))
    assert vite > 0.95 * 0.15 * pilote.ALLURE / pilote.RAYON_ROUE  # free, they are not slowed down
    e.nano.corps.calees = set(ROUES)
    courants = []
    for _ in range(50):
        tenir(e, 0.02, base=(0.15, 0, 0))
        courants.append(sum(e.nano.mesures[r]["courant"] for r in ROUES))
    assert 3 < max(courants[15:]) <= 6.0  # their speed goes first, in a tenth of a second
