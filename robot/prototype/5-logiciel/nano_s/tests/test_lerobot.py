"""Nano through LeRobot's own doors: plugin, recording, LeKiwi's network client."""
import contextlib
import ctypes
import json
import math
import re
import shlex
import socket
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest
import zmq
from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.robots import RobotConfig
from lerobot.robots.lekiwi import LeKiwiClient, LeKiwiClientConfig
from lerobot.robots.utils import make_robot_from_config
from lerobot.teleoperators import TeleoperatorConfig
from lerobot.utils.constants import HF_LEROBOT_HOME
from lerobot.utils.errors import DeviceNotConnectedError
from lerobot.utils.import_utils import register_third_party_plugins

from nano_s import hote, outils
from nano_s.garde import Garde
from nano_s.config import POSES
from nano_s.moteurs import NanoErreur
from nano_s.robot import NanoSCommande, NanoSCommandeConfig, de_lerobot, vers_lerobot

ATTENDUES = {"arm_shoulder_pan.pos", "arm_shoulder_lift.pos", "arm_elbow_flex.pos", "arm_wrist_flex.pos", "arm_wrist_roll.pos", "arm_gripper.pos", "x.vel", "y.vel", "theta.vel"}  # fmt: skip


@pytest.fixture
def robot(essai, tmp_path):
    """Connected once by hand, so that LeRobot finds the turns already known."""
    e = essai()
    e.pilote.connecter(), e.pilote.fermer()
    register_third_party_plugins()
    config = RobotConfig.get_choice_class("nano_s")(calibration_dir=tmp_path, port_bras=e.ports["bras"], port_roues=e.ports["roues"])
    r = make_robot_from_config(config)
    r.essai = e
    r.pilote.garde = Garde()  # as if the emergency stop had just been tried
    yield r
    if r.is_connected:
        r.disconnect()


def test_allers_retours():
    angles, base = de_lerobot(vers_lerobot(POSES["repos"], (0.1, -0.05, 0.3)))
    assert angles == pytest.approx({j: v for j, v in POSES["repos"].items() if j != "j1"}) and base == pytest.approx((0.1, -0.05, 0.3))


def test_memes_cles_que_lekiwi(robot):
    assert set(robot.action_features) == ATTENDUES == set(LeKiwiClient(LeKiwiClientConfig(remote_ip="x", cameras={})).action_features)
    leader = NanoSCommande(NanoSCommandeConfig(source="leader"))
    assert {f"{robot.arm_action_prefix}{c}" for c in leader.action_features} | {"x.vel", "y.vel", "theta.vel"} == ATTENDUES


@TeleoperatorConfig.register_subclass("nano_s_vague")
@dataclass(kw_only=True)
class VagueConfig(TeleoperatorConfig): ...


class Vague(NanoSCommande):
    """A hand that waves the elbow."""

    name = "nano_s_vague"

    def __init__(self, config):
        super().__init__(NanoSCommandeConfig())

    def connect(self, calibrate=True):
        self.ouverte, self.debut = True, time.monotonic()

    def get_action(self):
        t = time.monotonic() - self.debut
        return vers_lerobot({**POSES["repos"], "j4": -110 + 10 * math.cos(t) - 20}, (0.05, 0, 0))

    def disconnect(self):
        self.ouverte = False


def test_enregistrement_lerobot(robot, tmp_path, monkeypatch):
    from lerobot.scripts import lerobot_record as R

    monkeypatch.setattr(R, "make_teleoperator_from_config", lambda *a, **k: Vague(None))
    d = R.DatasetRecordConfig(repo_id="essai/nano", single_task="agite le coude", root=tmp_path / "jeu", fps=30, episode_time_s=3, reset_time_s=0, num_episodes=1, push_to_hub=False)  # fmt: skip
    jeu = R.record(R.RecordConfig(robot=robot.config, dataset=d, teleop=VagueConfig(), play_sounds=False))
    assert 50 <= jeu.num_frames <= 91  # 90 on a free machine
    noms = jeu.features["observation.state"]["names"]
    assert set(noms) == ATTENDUES
    coude = [float(jeu[i]["observation.state"][noms.index("arm_elbow_flex.pos")]) for i in range(0, len(jeu), 10)]
    assert max(coude) - min(coude) > 3
    s = robot.essai.nano.servos["j4"]
    assert s.lire("torque_enable") == 1  # the end of a recording does not drop the arm


class CameraPerdue:
    def connect(self): ...

    def read_latest(self):
        raise TimeoutError("latest frame is too old")

    def disconnect(self): ...


def port_libre():
    with socket.socket() as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def test_wifi_perdu_puis_revenu(robot):
    """LeKiwi's own client, unchanged. It goes silent as if the Wi-Fi had dropped."""
    ports, fin = (port_libre(), port_libre()), threading.Event()
    robot.connect()
    fil = threading.Thread(target=hote.servir, args=(robot.pilote, {"main": CameraPerdue()}, fin, 30, ports))
    fil.start()
    client = LeKiwiClient(LeKiwiClientConfig(remote_ip="127.0.0.1", port_zmq_cmd=ports[0], port_zmq_observations=ports[1], cameras={}))
    corps = robot.essai.nano.corps
    try:
        client.connect()
        ordre = vers_lerobot(POSES["repos"], (0.1, 0, 0))
        for _ in range(45):
            client.send_action(ordre), client.get_observation()
            time.sleep(0.03)
        assert corps.vitesse_roue["roue_avg"] > 1.5
        time.sleep(1.2)  # nothing on the air
        assert max(map(abs, corps.vitesse_roue.values())) < 0.05 and not robot.pilote.arret
        client.send_action(ordre)
        time.sleep(0.4)
        assert corps.vitesse_roue["roue_avg"] > 0.3
    finally:
        client.disconnect()
        fin.set(), fil.join()


class CameraQuiChange(CameraPerdue):
    def read_latest(self):
        return np.full((480, 640, 3), int(time.monotonic() * 50) % 200 + 20, np.uint8)


class BrasLeader:
    """What the SO-101 leader answers when a hand waves its elbow."""

    def __init__(self, config=None): ...

    def connect(self): ...

    def disconnect(self): ...

    def get_action(self):
        repos = {"shoulder_pan": 0.0, "shoulder_lift": 0.0, "elbow_flex": 0.0, "wrist_flex": 0.0, "wrist_roll": 0.0, "gripper": 30.0}
        return {f"{n}.pos": v for n, v in (repos | {"elbow_flex": 15 * math.sin(2 * time.monotonic())}).items()}


class Ecoute(threading.Thread):
    """pynput's listener, with a finger already on Z. The real one listens to the whole computer."""

    IS_TRUSTED = True

    def __init__(self, on_press=None, on_release=None, **_):
        super().__init__(daemon=True)
        self.on_press, self.fin = on_press, threading.Event()

    def run(self):
        while not self.fin.wait(0.05):
            self.on_press(self.touche)

    def stop(self):
        self.fin.set()


class Sourde(Ecoute):
    run = lambda self: self.fin.wait()  # noqa: E731


class FausseManette(threading.Thread):
    """A gamepad made of nothing, plugged into SDL itself (its own virtual joystick) with a DualSense's numbers: everything
    after the cable is real, from SDL's table of known gamepads to `Manette`. The right thumb waves the elbow, the left one
    goes forward."""

    def __init__(self):
        import pygame
        from pygame._sdl2 import controller

        super().__init__(daemon=True)
        ici = Path(pygame.__file__).parent
        self.sdl = ctypes.CDLL(str([*ici.glob(".dylibs/libSDL2-2*"), *ici.parent.glob("pygame_ce.libs/libSDL2-2*")][0]))
        self.sdl.SDL_JoystickOpen.restype = ctypes.c_void_p
        pygame.init(), controller.init()

        class Desc(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint16) for n in ("version", "type", "naxes", "nbuttons", "nhats", "vendor", "product", "padding")]
            _fields_ += [("button_mask", ctypes.c_uint32), ("axis_mask", ctypes.c_uint32), ("name", ctypes.c_char_p)] + [(f"f{i}", ctypes.c_void_p) for i in range(9)]

        self.desc, self.fin, self.boutons = Desc(version=1, type=1, naxes=6, nbuttons=15, vendor=0x054C, product=0x0CE6, name=b"essai"), threading.Event(), []
        self.brancher()

    def brancher(self):
        self.i = self.sdl.SDL_JoystickAttachVirtualEx(ctypes.byref(self.desc))
        self.j = ctypes.c_void_p(self.sdl.SDL_JoystickOpen(self.i))

    def debrancher(self):
        assert self.sdl.SDL_JoystickDetachVirtual(self.i) == 0

    def axe(self, n, v):
        self.sdl.SDL_JoystickSetVirtualAxis(self.j, n, ctypes.c_int16(int(32767 * v)))

    def bouton(self, n, bas):
        self.sdl.SDL_JoystickSetVirtualButton(self.j, n, int(bas))

    def run(self):
        while not self.fin.wait(0.02):
            self.axe(2, math.sin(2 * time.monotonic())), self.axe(1, -0.8)


@pytest.fixture
def fausse_manette(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    m = FausseManette()
    yield m
    m.fin.set()
    if m.is_alive():
        m.join()
    import pygame

    pygame.quit()


def ligne_du_guide(debut="lerobot-record --robot.type"):
    guide = (Path(__file__).parents[2] / "GUIDE.md").read_text()
    return shlex.split(guide[guide.index(debut) :].split("```")[0].split("\n\n")[0].replace("\\\n", " "))


@contextlib.contextmanager
def hote_en_marche(robot):
    """`nano-s --reseau`, with two cameras. Gives the options that replace the address of the real one."""
    ports, fin = (port_libre(), port_libre()), threading.Event()
    robot.connect()
    fil = threading.Thread(target=hote.servir, args=(robot.pilote, {"main": CameraQuiChange(), "front": CameraQuiChange()}, fin, 30, ports))
    fil.start()
    try:
        yield ["--robot.remote_ip=127.0.0.1", f"--robot.port_zmq_cmd={ports[0]}", f"--robot.port_zmq_observations={ports[1]}"]
    finally:
        fin.set(), fil.join()


def taper(monkeypatch, ligne, ici):
    remplaces = {a.split("=")[0] for a in ici}
    monkeypatch.setattr("sys.argv", [a for a in ligne if a.split("=")[0] not in remplaces] + ici)


COURT = ["--dataset.num_episodes=2", "--dataset.episode_time_s=4", "--dataset.reset_time_s=1", "--play_sounds=false"]


def relire(robot, dossier):
    """Read back from the disk: two episodes, two cameras, the elbow and the wheels that moved."""
    jeu = LeRobotDataset("maison/verre", root=dossier)
    assert jeu.num_episodes == 2 and 170 <= jeu.num_frames <= 242  # 240 on a free machine
    assert set(jeu.meta.camera_keys) == {"observation.images.main", "observation.images.front"}
    noms = jeu.features["action"]["names"]
    assert set(noms) == ATTENDUES
    actions, etats = (np.array([jeu[i][c].numpy() for i in range(0, len(jeu), 6)]) for c in ("action", "observation.state"))
    coude, avance = noms.index("arm_elbow_flex.pos"), noms.index("x.vel")
    assert np.ptp(actions[:, coude]) > 10 and np.ptp(etats[:, coude]) > 5  # the hand's elbow, then Nano's
    assert abs(actions[:, avance]).max() > 0.05 and robot.essai.nano.corps.angle_roue["roue_avg"] > 1
    assert np.ptp([float(jeu[i]["observation.images.front"].mean()) for i in range(0, len(jeu), 12)]) > 0.05


def test_la_ligne_du_guide_enregistre_a_la_manette(robot, tmp_path, monkeypatch, fausse_manette):
    """The first lerobot-record line of GUIDE.md, really run: its own command, a gamepad, its network client, Nano's host, the
    virtual bus. Then the guide's two other lines: played again by Nano, and turned into a film to look at."""
    from lerobot.scripts import lerobot_dataset_viz, lerobot_record, lerobot_replay

    monkeypatch.setattr("pynput.keyboard.Listener", Sourde)  # the arrows typed on this Mac meanwhile, in any window, would end the episodes
    ligne = ligne_du_guide()
    assert "--teleop.type=nano_s_commande" in ligne and not any("leader" in a for a in ligne)
    fausse_manette.start()
    with hote_en_marche(robot) as ici:
        taper(monkeypatch, ligne, [*ici, *COURT])
        lerobot_record.main()
        relire(robot, HF_LEROBOT_HOME / "maison/verre")  # the folder that the guide names
        time.sleep(hote.LIBRE_APRES + 0.5)  # the time to type the next line
        robot.pilote.viser(POSES["repos"], (0, 0, 0))  # what starting nano-s --reseau again does
        fin = time.monotonic() + 15
        while abs(robot.pilote.pose["j4"] - POSES["repos"]["j4"]) > 2 and time.monotonic() < fin:
            time.sleep(0.05)
        vus = []
        monkeypatch.setattr(robot.pilote, "viser", lambda a, b, vrai=robot.pilote.viser: (vus.append(a["j4"]), vrai(a, b)))
        taper(monkeypatch, ligne_du_guide("lerobot-replay"), ici)
        lerobot_replay.main()
        assert len(vus) > 40 and np.ptp(vus) > 10 and not robot.pilote.arret
    taper(monkeypatch, ligne_du_guide("lerobot-dataset-viz"), [])
    monkeypatch.setattr("sys.argv", [*sys.argv, "--save", "1", "--output-dir", str(tmp_path / "film")])
    lerobot_dataset_viz.main()
    assert [f.stat().st_size > 10_000 for f in (tmp_path / "film").glob("*.rrd")] == [True]


def test_la_manette_arrete_et_reprend(fausse_manette):
    """B holds everything, whatever the thumbs do, and Start goes on. Start travels to Nano: it also ends a stop of its own."""
    t = NanoSCommande(NanoSCommandeConfig())
    t.connect()
    m = fausse_manette

    def presser(bouton):
        m.bouton(bouton, True), time.sleep(0.03)
        premier = t.get_action()
        m.bouton(bouton, False), time.sleep(0.03), t.get_action()
        return premier

    m.axe(1, -0.8), m.axe(2, 0.8), time.sleep(0.03), t.get_action()
    time.sleep(0.1)
    a, b = t.get_action(), (time.sleep(0.1), t.get_action())[1]
    assert a["x.vel"] > 0.05 and b["arm_elbow_flex.pos"] > a["arm_elbow_flex.pos"] and "reprendre" not in b
    presser(1)
    c, d = t.get_action(), (time.sleep(0.1), t.get_action())[1]
    assert c == d and d["x.vel"] == 0
    assert presser(6)["reprendre"] == 1.0
    e = (time.sleep(0.1), t.get_action())[1]
    assert e["x.vel"] > 0.05 and e["arm_elbow_flex.pos"] > d["arm_elbow_flex.pos"] and "reprendre" not in e
    t.disconnect()


def test_manette_perdue_puis_rebranchee(fausse_manette, capsys):
    """Its battery is flat, or the cable came out: nothing ends, all stops, and Start goes on once it is back."""
    from nano_s.commande import Manette

    c, m, vus, dit = Manette().ouvrir(), fausse_manette, [], []
    pose = {**POSES["repos"]}
    fil = threading.Thread(target=outils.piloter, args=(c, lambda: dict(pose), lambda q, b: vus.append(b), lambda: None, lambda: ("", ""), dit.append), daemon=True)
    m.axe(1, -0.8), fil.start()
    time.sleep(0.3)
    assert vus[-1][0] > 0.05
    m.debrancher(), time.sleep(0.3)
    assert fil.is_alive() and tuple(vus[-1]) == (0.0, 0.0, 0.0) and capsys.readouterr().out.count("la manette a disparu") == 1
    m.brancher(), m.axe(1, -0.8), time.sleep(0.3)
    assert tuple(vus[-1]) == (0.0, 0.0, 0.0)  # back, thumb on the stick: not without Start
    m.bouton(6, True), time.sleep(0.1), m.bouton(6, False), time.sleep(0.2)
    assert vus[-1][0] > 0.05
    m.bouton(4, True), time.sleep(0.1)
    fil.join(1)
    assert not fil.is_alive()


def test_l_option_bras_maitre_enregistre_aussi(robot, tmp_path, monkeypatch):
    """The same line, with what the guide says to put instead of the gamepad for an SO-101 leader arm."""
    from lerobot.scripts import lerobot_record
    from lerobot.teleoperators import so_leader
    from pynput import keyboard

    guide = (Path(__file__).parents[2] / "GUIDE.md").read_text()
    option = shlex.split(next(b for b in re.findall(r"`([^`\n]+)`", guide) if b.startswith("--teleop.type=composite")))
    Ecoute.touche = keyboard.KeyCode.from_char("z")
    monkeypatch.setattr(keyboard, "Listener", Ecoute)
    monkeypatch.setattr(so_leader, "SO101Leader", BrasLeader)
    monkeypatch.setattr("nano_s.commande.trouver_leader", lambda: "/dev/leader")
    with hote_en_marche(robot) as ici:
        taper(monkeypatch, ligne_du_guide(), [*ici, *COURT, *option, f"--dataset.root={tmp_path / 'jeu'}"])
        lerobot_record.main()
    relire(robot, tmp_path / "jeu")


def test_deux_ordinateurs_le_premier_garde_la_main(robot, monkeypatch, capsys):
    """The first one comes by IPv6, the second by IPv4: two addresses on a single machine."""
    ports, fin, dit = (port_libre(), port_libre()), threading.Event(), []
    robot.connect()
    fil = threading.Thread(target=hote.servir, args=(robot.pilote, {}, fin, 30, ports, dit.append))
    fil.start()
    contexte = zmq.Context()
    premier, vues = contexte.socket(zmq.PUSH), contexte.socket(zmq.PULL)
    premier.ipv6 = vues.ipv6 = True
    premier.connect(f"tcp://[::1]:{ports[0]}"), vues.connect(f"tcp://[::1]:{ports[1]}")
    parle = threading.Event()

    def parler():
        while not parle.is_set():
            premier.send_string(json.dumps(vers_lerobot({**POSES["repos"], "j4": -110}, (0.1, 0, 0))))
            time.sleep(0.03)

    voix = threading.Thread(target=parler)
    voix.start()
    try:
        assert vues.poll(3000)
        second = LeKiwiClient(LeKiwiClientConfig(remote_ip="127.0.0.1", port_zmq_cmd=ports[0], port_zmq_observations=ports[1], cameras={}, connect_timeout_s=2))
        with pytest.raises(DeviceNotConnectedError):  # lerobot-record ends there
            second.connect()
        monkeypatch.setattr(hote, "PORT_ORDRES", ports[0]), monkeypatch.setattr(hote, "PORT_MESURES", ports[1])
        with pytest.raises(NanoErreur, match="un autre ordinateur le pilote déjà"):  # and nano-s --distant here
            outils._piloter_a_distance(None, "127.0.0.1")
        assert any("127.0.0.1) veut piloter Nano : refusé, ::1 le tient déjà" in d for d in dit)
        assert abs(robot.essai.nano.angles["j4"] + 110) < 3 and robot.essai.nano.corps.vitesse_roue["roue_avg"] > 1.5  # the first still drives
        parle.set(), voix.join()
        time.sleep(hote.LIBRE_APRES + 0.2)
        second = LeKiwiClient(second.config)
        second.connect()  # the place is free again
        second.disconnect()
    finally:
        parle.set(), voix.join()
        fin.set(), fil.join()
        contexte.destroy(linger=0)


def test_les_coupures_de_camera_se_comptent():
    """E9 reads two numbers per camera on Nano's own screen: how many cuts, how many images a second."""
    dit, vue = [], CameraQuiChange()
    images = hote.Images({"main": vue, "front": CameraQuiChange()})
    images.debut -= 7200 - 1  # two hours ago, less the second that follows
    for i in range(30):
        vue.read_latest = CameraPerdue().read_latest if 10 <= i < 20 else CameraQuiChange().read_latest
        images.lire(dit.append)
        time.sleep(1 / 30)
    main, front = images.bilan()
    assert main.startswith("caméra « main » : 2 h 00, 1 coupure, ") and front.startswith("caméra « front » : 2 h 00, 0 coupure, ") and front.endswith(" images/s")
    assert [("ne donne plus d’image → renfonce sa prise" in d, "est revenue" in d) for d in dit] == [(True, False), (False, True)]
    images.debut, images.vues = time.monotonic() - 10, {"main": 298, "front": 200}
    assert [b.split(", ")[-1] for b in images.bilan()] == ["29,8 images/s", "20,0 images/s"]


def test_le_second_terminal_est_prevenu(robot, monkeypatch):
    """Two terminals of the same Mac: the second one is told that its keys do nothing, and which one to close."""
    ports, fin, dit = (port_libre(), port_libre()), threading.Event(), []
    robot.connect()
    fil = threading.Thread(target=hote.servir, args=(robot.pilote, {}, fin, 30, ports, dit.append))
    fil.start()
    monkeypatch.setattr(hote, "PORT_ORDRES", ports[0]), monkeypatch.setattr(hote, "PORT_MESURES", ports[1])
    ecrans, finis = {"premier": [], "second": []}, threading.Event()

    class Doigt:
        aide, envers = "", False

        def __init__(self):
            self.commandes = []

        def ouvrir(self): ...

        def fermer(self): ...

        def lire(self, cible, dt):
            if finis.is_set():
                self.commandes.append("x")
            return cible, (0.05, 0.0, 0.0)

    vrai = outils.piloter
    monkeypatch.setattr(outils, "piloter", lambda *a, **k: vrai(*a, **{**k, "dire": ecrans[threading.current_thread().name].append}))
    fils = [threading.Thread(target=outils._piloter_a_distance, args=(Doigt(), "127.0.0.1"), name=nom) for nom in ecrans]
    try:
        fils[0].start(), time.sleep(1.5), fils[1].start(), time.sleep(4)
    finally:
        finis.set()
        for f in fils:
            f.join()
        fin.set(), fil.join()
    assert any("tes touches ne font rien → ferme-le" in x for x in ecrans["second"]), ecrans
    assert not any("un autre programme" in x for x in ecrans["premier"]), ecrans


def test_deux_programmes_du_meme_ordinateur(robot):
    """Their addresses are the same: only the first connection is listened to, and Nano's terminal says so."""
    ports, fin, dit = (port_libre(), port_libre()), threading.Event(), []
    robot.connect()
    fil = threading.Thread(target=hote.servir, args=(robot.pilote, {}, fin, 30, ports, dit.append))
    fil.start()
    contexte, vus = zmq.Context(), []
    a, b = contexte.socket(zmq.PUSH), contexte.socket(zmq.PUSH)
    try:
        for i in range(60):
            for s, j4 in ((a, -115), (b, -125)):
                if s is a or i > 10:
                    if i in (0, 11):
                        s.connect(f"tcp://127.0.0.1:{ports[0]}")
                    s.send_string(json.dumps(vers_lerobot({**POSES["repos"], "j4": j4}, (0, 0, 0))))
            time.sleep(0.03)
            vus.append(float(robot.pilote.cible[3]))
        assert min(vus[15:]) > -121 and any("seul le premier est écouté" in d for d in dit)
    finally:
        fin.set(), fil.join()
        contexte.destroy(linger=0)
