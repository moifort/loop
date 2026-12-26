"""Nano never moves, lets go or squeezes without being asked. Most of these were found red by the counter-expert (12)."""
import errno
import json
import math
import threading
import time

import pytest
from test_lerobot import port_libre
from test_pannes import attendre, roues_arretees
from test_pilote import tenir

from nano_s import hote, outils, pilote
from nano_s.commande import Clavier
from nano_s.config import AXES, POSES
from nano_s.garde import Garde
from nano_s.geometrie import jeu
from nano_s.moteurs import NanoErreur
from nano_s.origine import Fichier
from nano_s.pilote import Pilote
from nano_s.robot import vers_lerobot
from nano_s.virtuel import bus as virtuel

REPOS = POSES["repos"]


def journal(monkeypatch, retard=lambda demande: 0.0):
    """What the servos are told to write: (id, address, bytes). `retard`: s before the answer."""
    vrai, ecrits = virtuel.repondre, []

    def repondre(servos, d):
        if d[4] == 3:
            ecrits.append((d[2], d[5], bytes(d[6:-1])))
        time.sleep(retard(d))
        return vrai(servos, d)

    monkeypatch.setattr(virtuel, "repondre", repondre)
    return ecrits


# ---- orders
@pytest.mark.parametrize("ordre", [({"j3": math.nan}, None), (None, (math.nan, 0, 0)), ({"j7": math.inf}, None)])
def test_un_ordre_qui_n_est_pas_un_nombre(essai, ordre):
    """A policy that diverges gives NaN: refused, and Nano goes on with the order before."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.3)
    with pytest.raises(ValueError, match="pas un nombre"):
        e.pilote.viser(*ordre)
    tenir(e, 0.5)
    assert abs(e.pilote.cible[2] - REPOS["j3"]) < 2 and not e.pilote.arret


class Touche(Clavier):
    """The real keyboard without its terminal: a key held down comes thirty times a second."""

    def __init__(self):
        super().__init__()
        self.fin = threading.Event()

    def ouvrir(self): ...

    def fermer(self): ...

    def lire(self, cible, dt):
        rendu = super().lire(cible, dt)
        if self.fin.is_set():
            self.commandes.append("x")
        return rendu

    def tenir(self, touche, secondes):
        fin = time.monotonic() + secondes
        while time.monotonic() < fin:
            self.recevoir(touche, time.monotonic())
            time.sleep(1 / 30)


@pytest.mark.parametrize(("chaud", "espace"), [(None, False), (57.0, True), (57.0, False)])
def test_lacher_arrete_le_bras(essai, monkeypatch, chaud, espace):
    """A hot Nano moves five times slower than the key asks: the order must not run ahead, nor the arm go on by itself."""
    e = essai()
    monkeypatch.setattr(pilote, "ALLURE", 0.5)
    e.pilote.connecter()
    if chaud:
        e.nano.corps.temperature["j4"], e.nano.corps.chauffe = chaud, 0
        tenir(e, 2)
    c = Touche()
    fil = threading.Thread(target=outils._conduire, args=(e.pilote, c))
    fil.start()
    try:
        c.tenir("k", 3)
        if espace:
            c.recevoir(" ", time.monotonic())
        time.sleep(0.25)  # the end of the keyboard's repetition
        la = e.nano.angles["j2"]
        time.sleep(3)
        assert la > 3 and abs(e.nano.angles["j2"] - la) < 1.7  # 1.2 of them take up the play of J2
    finally:
        c.fin.set(), fil.join(5)


def test_le_temps_restant_se_redit(monkeypatch):
    """Same message, other numbers: not at every change, but again after a while. The pause of the wheels counts down on the screen."""
    monkeypatch.setattr(outils, "REDIT", 0.5)
    c, dits, debut = Touche(), [], time.monotonic()
    threading.Timer(1.8, c.fin.set).start()
    outils.piloter(c, lambda: dict(REPOS), lambda *_: None, lambda: None, lambda: ("", f"repartent dans {20 - 5 * (time.monotonic() - debut):.0f} s"), dits.append)
    assert dits[0].endswith("dans 20 s") and 3 <= len(dits) <= 5 and len(set(dits)) == len(dits), dits


def test_reseau_coupe_puis_revenu(essai, monkeypatch, capsys):
    """The person holds a key while the Wi-Fi is away, sees it said, lets go: nothing moves when it comes back."""
    ports, fin, porte = (port_libre(), port_libre()), threading.Event(), threading.Event()
    e = essai()
    e.pilote.connecter()
    vrai = hote.observer
    porte.set()
    monkeypatch.setattr(hote, "observer", lambda p: porte.wait() and vrai(p))  # the host's loop hangs: nothing comes in or out
    monkeypatch.setattr(hote, "PORT_ORDRES", ports[0]), monkeypatch.setattr(hote, "PORT_MESURES", ports[1])
    host = threading.Thread(target=hote.servir, args=(e.pilote, {}, fin, 30, ports))
    c = Touche()
    distant = threading.Thread(target=outils._piloter_a_distance, args=(c, "127.0.0.1"))
    host.start(), distant.start()
    try:
        time.sleep(1.5)
        porte.clear()
        c.tenir("k", 2.5)
        time.sleep(0.3)
        assert "le réseau est coupé" in capsys.readouterr().out
        avant = e.nano.angles["j2"]
        porte.set()
        time.sleep(2)
        assert abs(e.nano.angles["j2"] - avant) < 3
        c.tenir("k", 1)
        assert e.nano.angles["j2"] - avant > 4  # and it is there again when asked
    finally:
        porte.set(), c.fin.set(), distant.join(5), fin.set(), host.join(3)


def test_un_ordre_lointain_n_emporte_pas_le_bras(essai):
    """The other computer is still sending when `nano-s --reseau` starts."""
    import zmq

    ports, fin, dits, contexte = (port_libre(), port_libre()), threading.Event(), [], zmq.Context()
    e = essai()
    e.pilote.connecter()
    host = threading.Thread(target=hote.servir, args=(e.pilote, {}, fin, 30, ports, dits.append))
    host.start()
    s = contexte.socket(zmq.PUSH)
    s.connect(f"tcp://127.0.0.1:{ports[0]}")

    def demander(angle, secondes):
        t = time.monotonic()
        while time.monotonic() - t < secondes:
            s.send_string(json.dumps(vers_lerobot({**REPOS, "j2": angle}, (0, 0, 0))))
            time.sleep(0.03)

    try:
        demander(60, 1.5)
        assert abs(e.nano.angles["j2"]) < 1 and "à 60° d’ici" in dits[0]
        demander(5, 0.5), demander(30, 4)  # once in step, it follows
        assert e.nano.angles["j2"] > 10
    finally:
        fin.set(), host.join(3), contexte.destroy(linger=0)


# ---- waking up
def test_un_reglage_change_ne_lache_pas_un_bras_tenu(essai, monkeypatch):
    e = essai()
    e.pilote.connecter(), e.pilote.fermer()
    s = e.nano.servos["j3"]
    s.ecrire("lock", 0), s.ecrire("max_torque_limit", 250), s.ecrire("lock", 1)
    ecrits = journal(monkeypatch)
    with pytest.raises(NanoErreur, match="anciens réglages → soutiens"):
        e.nouveau(choisir=False).connecter()
    assert not [x for x in ecrits if x[1] == 40 and x[2] == b"\0"] and s.lire("torque_enable") == 1


@pytest.mark.parametrize("rangs", [range(0, 10), range(10, 20), range(20, 30)], ids=str)
def test_un_retard_au_reveil_n_ecrit_rien_de_faux(essai, monkeypatch, rangs):
    """One answer 30 ms late, at every place among the first readings of J1. The arm holds: no torque cut, no setting written."""
    e = essai()
    e.pilote.connecter(), e.pilote.fermer()
    for rang in rangs:
        vus = [0]

        def retard(d, rang=rang, vus=vus):
            vus[0] += d[2] == 1 and d[4] == 2
            return 0.03 if vus[0] == rang + 1 and d[2] == 1 and d[4] == 2 else 0

        with monkeypatch.context() as m:
            ecrits = journal(m, retard)
            e.nouveau(choisir=False).connecter().fermer()
        assert not [x for x in ecrits if x[0] == 1 and (x[1] < 40 or (x[1] == 40 and x[2] == b"\0"))], rang


def test_calibrer_previent_avant_de_lacher(essai, monkeypatch, tmp_path):
    e = essai(pose={"j3": 20, "j4": -60})
    e.pilote.connecter(), e.pilote.fermer()
    monkeypatch.setattr("nano_s.origine.DOSSIER", tmp_path)
    vus = []

    def lire(question):
        time.sleep(1)
        vus.append((question, e.nano.servos["j3"].lire("torque_enable")))
        raise KeyboardInterrupt

    with pytest.raises(SystemExit):
        outils.calibrer_axes(["j3"], lire)
    assert vus[0][1] == 1 and "soutiens" in vus[0][0]


# ---- folding and rising
def test_replier_un_bras_reste_en_l_air(essai, capsys):
    """S half down, arm out of its fold: it is taken there before the S goes on and anything is let go."""
    e = essai(pose={**POSES["replie"], "j1": 90, "j4": -110})
    e.pilote.connecter()
    outils.replier(e.pilote, lambda _: "")
    assert abs(e.nano.angles["j4"] + 129.2) < 2 and "relâchés" in capsys.readouterr().out


def test_replier_refuse_un_chemin_occupe(essai):
    e = essai(pose={"j1": 172, "j2": -17, "j3": 79, "j4": -62, "j5": 7, "j6": -171, "j7": 0})
    e.pilote.connecter()
    with pytest.raises(NanoErreur, match="le chemin n’est pas libre → soutiens le S"):
        outils.replier(e.pilote, lambda _: "")
    assert e.nano.servos["j3"].lire("torque_enable") == 1


def test_replier_s_couche_bras_dehors(essai):
    """After `nano-s --sol`, whatever the arm was doing: back by the way it came out."""
    e = essai(pose={**POSES["sol"], "j2": 25, "j3": 60, "j4": -98, "j5": -52})
    e.pilote.connecter()
    outils.replier(e.pilote, lambda _: "")
    assert max(abs(e.nano.angles[j] - v) for j, v in POSES["replie"].items() if j != "j7") < 2


@pytest.mark.parametrize("vers", ["lever", "replier"])
def test_interrompu_a_mi_chemin(essai, vers):
    """Ctrl-C with the S at 90°: both commands can finish the move."""
    e = essai(pose={**POSES["replie"], "j1": 90})
    e.pilote.connecter()
    getattr(outils, vers)(e.pilote, lambda _: "")
    assert abs(e.nano.angles["j1"] - (0 if vers == "lever" else 180)) < 3


# ---- while moving
def test_un_servo_redemarre_sans_changer_d_angle(essai):
    """A flash of a power cut: it has forgotten its top speed, and would go at full speed to the next order."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5)
    with e.nano.verrou:
        e.nano.servos["j4"].couper(), e.nano.servos["j4"].allumer()
    assert attendre(lambda: "J4 (coude) a perdu le courant" in e.pilote.arret, 1)
    e.pilote.reprendre()
    assert e.demandes == 1 and e.nano.servos["j4"].lire("goal_velocity") > 0  # no turn to confirm: J4 has no gearbox


def test_arret_d_urgence_effleure(essai):
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5)
    e.nano.arret_urgence()
    time.sleep(0.03)
    e.nano.arret_urgence(False)
    assert attendre(lambda: e.pilote.arret, 1.5)


def test_carte_pleine(essai, monkeypatch):
    """In motion it changes nothing; at the start it is said for what it is."""

    def plein(*_, **__):
        raise OSError(errno.ENOSPC, "No space left on device")

    e = essai()
    e.pilote.connecter()
    monkeypatch.setattr("pathlib.Path.write_text", plein)
    tenir(e, 3.5, {**REPOS, "j2": 30}, (0.05, 0, 0))
    assert not e.pilote.arret and not roues_arretees(e)
    e.pilote.fermer()
    with pytest.raises(NanoErreur, match="fais de la place"):
        Fichier(e.fichier.dossier).noter({}, REPOS)
    e.pilote = e.nouveau(choisir=False)  # started again, the arm in the air: it must still be able to fold
    e.pilote.connecter()
    tenir(e, 0.5)
    assert not e.pilote.arret


def test_calibration_illisible(essai):
    e = essai()
    e.fichier.chemin.write_text('{"j1": {"id": 1, "dri')
    with pytest.raises(NanoErreur, match="illisible"):
        e.pilote.connecter()


def test_une_erreur_du_programme_arrete_et_se_dit(essai, monkeypatch, capsys):
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.5, base=(0.1, 0, 0))
    monkeypatch.setattr(e.pilote, "_avancer", lambda dt: 1 / 0)
    assert attendre(lambda: "ZeroDivisionError" in e.pilote.arret, 1) and attendre(lambda: roues_arretees(e), 1)
    assert e.pilote.fil.is_alive() and "Traceback" in capsys.readouterr().err


def test_l_arret_rend_la_limite_de_couple(essai):
    """In motion the limit of J4 to J7 is raised by what the speed eats. Once stopped nothing is written any more: it must be back."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 1.2, {**REPOS, "j5": 80})
    haut = e.nano.servos["j5"].lire("torque_limit")
    with e.pilote.verrou:
        e.pilote._arreter("essai")
    time.sleep(0.5)
    assert haut > 1.05 * AXES["j5"].limite
    assert all(e.nano.servos[j].lire("torque_limit") <= a.limite for j, a in AXES.items())


def test_un_obstacle_sur_le_s_l_arrete_vite(essai, monkeypatch):
    """Something is caught in the S while it rises: under half a second of push."""
    e = essai(pose={**POSES["replie"], "j1": 150})
    monkeypatch.setattr(pilote, "ALLURE", 0.5)
    e.pilote.connecter()
    fil = threading.Thread(target=lambda: pytest.raises(NanoErreur, e.pilote.suivre, [{**POSES["replie"], "j1": 0}]))
    fil.start()
    assert attendre(lambda: e.nano.angles["j1"] < 140, 10)
    e.nano.corps.m.dof_damping[0] = 1e6
    fort, fin = [], time.monotonic() + 4
    while not e.pilote.arret and time.monotonic() < fin:
        if abs(e.nano.mesures["j1"]["couple"]) * AXES["j1"].reduction > 20:
            fort.append(time.monotonic())
        time.sleep(0.01)
    fil.join(3)
    assert "J1" in e.pilote.arret and (not fort or fort[-1] - fort[0] < 0.7)


def test_deux_programmes_a_la_fois(essai):
    e = essai()
    e.pilote.connecter()
    with pytest.raises(NanoErreur, match="autre programme"):
        Garde()
    with pytest.raises(NanoErreur, match="autre programme"):
        Pilote(e.ports, e.fichier).connecter()  # without wheels: the button's wire is taken too
    with pytest.raises(SystemExit, match="autre programme"):
        outils.check([], lambda _: "")
    tenir(e, 1, {**REPOS, "j2": 5}, (0.05, 0, 0))
    assert not e.pilote.arret


def test_peu_d_ecritures_sur_la_carte_sd(essai, monkeypatch):
    e = essai()
    e.pilote.connecter()
    n, vrai = [], Fichier.noter
    monkeypatch.setattr(Fichier, "noter", lambda *a: n.append(1) or vrai(*a))
    t = time.monotonic()
    while time.monotonic() - t < 5:
        e.pilote.viser({**REPOS, "j2": 40 * math.sin(time.monotonic())})
        time.sleep(0.02)
    assert 1 <= len(n) <= 3


def test_le_chemin_du_pli_est_verifie():
    """Straight to the fold from anywhere would cross the base half of the time: hence the check."""
    q, but = {"j1": 180, "j2": -17, "j3": 79, "j4": -62, "j5": 7, "j6": -171, "j7": 0}, POSES["replie"]
    assert min(jeu({j: q[j] + (but[j] - q[j]) * t / 40 for j in q})[0] for t in range(41)) < 1
