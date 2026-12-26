"""The virtual Nano: a /dev of its own with two servo adapters, a LiDAR and two GPIO wires, eleven servos and a body.
The driver opens all this like the real thing. The hub sits on the motors' supply: the arm's adapter leaves with it."""

import math
import os
import random
import select
import socket
import subprocess
import sys
import tempfile
import termios
import threading
import time
import tty
from pathlib import Path

from lerobot.motors import MotorCalibration

from ..config import AXES, BOUTON, RELAIS, ROUES
from ..origine import calibrer
from .corps import Corps
from .servo import Servo, repondre

TOUR = 4096 / (2 * math.pi)  # encoder steps per radian

class BusVirtuel:
    """A serial port that speaks FT-SCS. `perte` and `brouillage`: share of the answers lost or damaged."""

    def __init__(self, servos: list[Servo], lien: Path, verrou: threading.RLock):
        self.servos, self.lien, self.verrou = servos, lien, verrou
        self.perte = self.brouillage = 0.0
        self.trames: list[bytes] = []  # last requests, for the tests
        self.maitre = -1
        self.brancher()

    def brancher(self) -> None:
        self.maitre, esclave = os.openpty()
        tty.setraw(esclave)
        self.lien.unlink(missing_ok=True)
        self.lien.symlink_to(os.ttyname(esclave))
        self._esclave = esclave
        self.fil = threading.Thread(target=self._servir, args=(self.maitre,), daemon=True)
        self.fil.start()

    def debrancher(self) -> None:
        """Pull the USB cable: the port vanishes, the servos keep their power and their last order."""
        self.lien.unlink(missing_ok=True)
        maitre, self.maitre = self.maitre, -1
        self.fil.join(2)  # macOS can hang for ever on closing a terminal that is being read, or not yet emptied
        termios.tcflush(self._esclave, termios.TCIOFLUSH)
        os.close(self._esclave)
        os.close(maitre)

    def _servir(self, maitre: int) -> None:
        tampon = b""
        while self.maitre == maitre:
            try:
                if not select.select([maitre], [], [], 0.1)[0]:
                    continue
                recu = os.read(maitre, 4096)
            except OSError:
                return
            if not recu:
                return
            tampon += recu
            while (debut := tampon.find(b"\xff\xff")) >= 0:
                tampon = tampon[debut:]
                while tampon[2:3] == b"\xff":
                    tampon = tampon[1:]
                if len(tampon) < 4 or len(tampon) < tampon[3] + 4:
                    break
                demande, tampon = tampon[: tampon[3] + 4], tampon[tampon[3] + 4 :]
                self._echanger(maitre, demande)

    def _echanger(self, maitre: int, demande: bytes) -> None:
        with self.verrou:
            reponse = repondre(self.servos, demande)
            self.trames = [*self.trames[-199:], demande]
            retard = max((s.lire("return_delay_time") for s in self.servos if s.alimente), default=0) * 2e-6
        if not reponse or random.random() < self.perte:
            return
        if random.random() < self.brouillage:
            i = random.randrange(len(reponse))
            reponse = reponse[:i] + bytes([reponse[i] ^ 1 << random.randrange(8)]) + reponse[i + 1 :]
        time.sleep(1e-3 + retard + (len(demande) + len(reponse)) * 1e-5)  # USB adapter, servo, then 10 bits a byte at 1 Mbit/s
        try:
            os.write(maitre, reponse)
        except OSError:
            pass


class NanoVirtuel:
    """`montage`: {motor: (offset in steps, direction)}, unknown to the driver. Drawn at random when not given."""

    def __init__(self, corps=None, montage: dict | None = None, neufs: bool = False, graine: int = 0, **options):
        hasard = random.Random(graine)
        self.corps = corps or Corps(**options)
        self.verrou = threading.RLock()
        court = None if len(tempfile.gettempdir()) < 60 else "/tmp"  # the name of a socket holds in 104 letters  # noqa: S108
        self.dossier = Path(tempfile.mkdtemp(prefix="nano-", dir=court))
        os.environ["NANO_DEV"] = str(self.dossier)  # for this process and its children
        self.usb = self.dossier / "serial" / "by-id"
        self.usb.mkdir(parents=True)
        self.lidar = self.usb / "usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller"
        self.lidar.touch()
        (cam := self.dossier / "v4l" / "by-path").mkdir(parents=True)
        self.cameras = [cam / f"platform-xhci-hcd.1-usb-0:1.{n}:1.0-video-index0" for n in (1, 2)]
        self._cameras(True)
        self.relais, self.bouton = (self.dossier / f"gpio{b}" for b in (RELAIS, BOUTON))
        self.relais.write_text(str(int(neufs))), self.bouton.write_text("1")
        self.table = neufs  # new motors, plugged straight on the arm's board: the wheels' relay is not there yet
        self.urgence, self.relais_colle = False, False  # pressed; the big relay no longer opens
        self.montage = {j: (hasard.randrange(4096), hasard.choice((1, -1))) for j in {**AXES, **ROUES}} | (montage or {})
        self.servos = {
            j: Servo(1 if neufs else a.id, a.modele, *self.montage[j]) for j, a in {**AXES, **ROUES}.items()
        }
        mesures = self.corps.etape({}, 0.001)
        for j, s in self.servos.items():
            s.pas = self._vers_pas(j, mesures[j]["position"])
            s.couper()
            if j in AXES:
                s.allumer()
        self.mesures, self.envoye = mesures, {}
        self._relire()
        self.bus = {
            nom: BusVirtuel([self.servos[j] for j in axes], self.usb / f"usb-1a86_USB_Single_Serial_{nom}", self.verrou)
            for nom, axes in (("bras", AXES), ("roues", ROUES))
        }
        self.marche, self.garde = True, None
        self.fil = threading.Thread(target=self._vivre, daemon=True)
        self.fil.start()
        self.systemd = threading.Thread(target=self._relancer, daemon=True)
        self.systemd.start()

    def _relancer(self) -> None:
        """What systemd does on the Raspberry Pi: the wheels' guardian starts again each time it dies, or says nothing for long."""
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as nouvelles:
            nouvelles.bind(ou := str(self.dossier / "systemd"))
            nouvelles.settimeout(0.05)
            while self.marche:
                self.garde = subprocess.Popen([sys.executable, "-m", "nano_s.garde"], start_new_session=True, env={**os.environ, "NANO_DEV": str(self.dossier), "NOTIFY_SOCKET": ou})  # noqa: S603
                vu = time.monotonic() + 10
                while self.marche and self.garde.poll() is None:
                    try:
                        nouvelles.recv(64)
                        vu = time.monotonic()
                    except TimeoutError:
                        if time.monotonic() - vu > 2.5:
                            self.garde.kill(), self.garde.wait()
            if self.garde:
                self.garde.terminate(), self.garde.wait()

    # ---- between the servo's registers and the body
    def _vers_pas(self, j: str, rad: float) -> int:
        decalage, sens = self.montage[j]
        return round(decalage + sens * rad * TOUR)

    def _vers_rad(self, j: str, pas: float) -> float:
        decalage, sens = self.montage[j]
        return (pas - decalage) * sens / TOUR

    def _consigne(self, j: str, s: Servo) -> dict:
        actif = s.alimente and s.lire("torque_enable") == 1
        ordre = dict(actif=actif, limite=s.lire("torque_limit") / 1000, accel=s.lire("acceleration") * 100 / TOUR)
        mode = s.lire("operating_mode")
        if mode == 1:
            return {**ordre, "mode": "vitesse", "cible": s.vitesse_pas() * s.sens / TOUR}
        ordre |= dict(mode="position", vitesse=abs(s.vitesse_pas()) / TOUR)
        if mode == 3:  # step mode: the goal is a displacement from here, taken once
            if s.nouvelle_consigne:
                s.nouvelle_consigne = False
                ordre["cible"] = self._vers_rad(j, s.pas + s.lire("goal_position"))
            return ordre
        return {**ordre, "cible": self._vers_rad(j, s.cible_pas())} if actif else ordre

    def _relire(self) -> None:
        for j, s in self.servos.items():
            m = self.mesures[j]
            if s.alimente:
                s.mesurer(self._vers_pas(j, m["position"]), m["vitesse"] * s.sens * TOUR, m["charge"] * s.sens, m["tension"], m["temperature"], m["courant"], m["en_mouvement"], m["protection"] == "surcharge")  # fmt: skip

    def avancer(self, dt: float = 0.005) -> None:
        self._relais_des_roues()
        with self.verrou:
            consignes = {j: self._consigne(j, s) for j, s in self.servos.items()}
            neuves = {j: {k: v for k, v in c.items() if self.envoye.get((j, k)) != v} for j, c in consignes.items()}
            self.envoye |= {(j, k): v for j, c in neuves.items() for k, v in c.items()}
            self.mesures = self.corps.etape(neuves, dt)  # only what changed, as on a real servo: a mode sent again restarts it
            self._relire()

    def _vivre(self) -> None:
        horloge = time.monotonic()
        while self.marche:
            self.avancer()
            horloge = max(horloge + 0.005, time.monotonic() - 0.05)  # late by more than 50 ms: let it go
            time.sleep(max(0.0, horloge - time.monotonic()))

    # ---- what happens to a robot
    def arret_urgence(self, appuye: bool = True) -> None:
        """The red button: it cuts the big relay, hence the eleven servos and the hub, and tells the computer, which stays on."""
        self.urgence = appuye
        self.bouton.write_text(str(int(not appuye)))
        if self.relais_colle:
            return
        with self.verrou:
            self.corps.alim_moteurs = not appuye
            for j in AXES:
                self.servos[j].couper() if appuye else self.servos[j].allumer()
        if appuye and self.bus["bras"].maitre >= 0:
            self.bus["bras"].debrancher()
            self._cameras(False)
        elif not appuye and self.bus["bras"].maitre < 0:
            threading.Timer(1.0, lambda: (self.bus["bras"].brancher(), self._cameras(True))).start()  # the hub starts up again

    def _cameras(self, vues: bool) -> None:
        for c in self.cameras:
            c.touch() if vues else c.unlink(missing_ok=True)

    def _relais_des_roues(self) -> None:
        """The wheels need both relays."""
        ferme = (self.table or self.relais.read_text() == "1") and self.corps.alim_moteurs
        for r in ROUES:
            if ferme != (s := self.servos[r]).alimente:
                s.allumer() if ferme else s.couper()

    @property
    def angles(self) -> dict[str, float]:
        """True joint angles, in degrees. The driver never sees them."""
        with self.verrou:
            return {j: math.degrees(self.mesures[j]["position"]) / a.reduction for j, a in AXES.items()}

    def calibration(self) -> dict[str, MotorCalibration]:
        """What a careful person would find with nano-calibrer: the true mounting. Written to the servos too."""
        cal = {r: MotorCalibration(a.id, int(self.montage[r][1] < 0), 0, 0, 4095) for r, a in ROUES.items()}
        for j, a in AXES.items():
            decalage, sens = self.montage[j]
            cal[j] = calibrer(a, round(decalage + sens * a.repere * a.reduction * 4096 / 360) % 4096, sens)
            with self.verrou:
                self.servos[j].ecrire("lock", 0), self.servos[j].ecrire("homing_offset", cal[j].homing_offset)
                self.servos[j].oublier_tours()
        return cal

    @property
    def ports(self) -> dict[str, str]:
        return {nom: str(b.lien) for nom, b in self.bus.items()}

    def fermer(self) -> None:
        self.marche = False
        self.fil.join(1), self.systemd.join(5)
        for b in self.bus.values():
            if b.maitre >= 0:
                b.debrancher()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.fermer()


