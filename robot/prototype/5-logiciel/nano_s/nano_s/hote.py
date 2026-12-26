"""On the Raspberry Pi: Nano behind two network ports, in LeKiwi's own format. The laptop uses LeRobot's `lekiwi_client`
as it is. Wi-Fi lost: no order comes any more, and the driver stops Nano by itself after half a second."""

import contextlib
import json
import threading
import time

import cv2
import zmq

from .moteurs import NanoErreur
from .pilote import Pilote
from .robot import de_lerobot, observer

PORT_ORDRES, PORT_MESURES = 5555, 5556
LIBRE_APRES = 5.0  # s of silence before another computer may take Nano
PROCHE = 15.0  # °, how close the first order must be to where Nano is


class Images:
    """The cameras. They sit on the hub, which the emergency stop switches off: one that is lost is opened again."""

    def __init__(self, cameras: dict):
        self.cameras, self.essai = cameras, dict.fromkeys(cameras, 0.0)
        self.debut, self.vues, self.derniere = time.monotonic(), dict.fromkeys(cameras, 0), dict.fromkeys(cameras)
        self.coupures, self.perdue = dict.fromkeys(cameras, 0), {}  # {name: since when}

    def lire(self, dire=lambda _: None) -> tuple[dict[str, bytes], str]:
        images, alerte = {}, ""
        for nom, c in self.cameras.items():
            try:
                image = c.read_latest()
                images[nom] = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes()
                self.vues[nom] += image is not self.derniere[nom]  # the same one twice counts once
                self.derniere[nom] = image
                if depuis := self.perdue.pop(nom, 0):
                    dire(f"{time.strftime('%H:%M:%S')} la caméra « {nom} » est revenue, après {time.monotonic() - depuis:.0f} s")
            except (OSError, RuntimeError):
                alerte = f"la caméra « {nom} » ne donne plus d’image"
                if nom not in self.perdue:
                    self.perdue[nom], self.coupures[nom] = time.monotonic(), self.coupures[nom] + 1
                    dire(f"{time.strftime('%H:%M:%S')} {alerte} → renfonce sa prise au hub, en haut du S")
                if time.monotonic() > self.essai[nom]:
                    self.essai[nom] = time.monotonic() + 3
                    threading.Thread(target=self._rouvrir, args=(c,), daemon=True).start()  # opening takes a second or two
        return images, alerte

    @staticmethod
    def _rouvrir(c) -> None:
        with contextlib.suppress(OSError, RuntimeError):
            c.disconnect()
        with contextlib.suppress(OSError, RuntimeError):
            c.connect()

    def bilan(self) -> list[str]:
        """What E9 of the plan asks for: how long, how many cuts, how many images a second really left."""
        t = time.monotonic() - self.debut
        duree = f"{t // 3600:.0f} h {t % 3600 // 60:02.0f}" if t >= 3600 else f"{t // 60:.0f} min {t % 60:02.0f} s"
        return [f"caméra « {n} » : {duree}, {self.coupures[n]} coupure{'s' * (self.coupures[n] > 1)}, {self.vues[n] / max(t, 1e-3):.1f} images/s".replace(".", ",") for n in self.cameras]

    def fermer(self) -> None:
        for c in self.cameras.values():
            with contextlib.suppress(OSError, RuntimeError):
                c.disconnect()


class Portier:
    """The first computer keeps Nano, the next ones are turned away at the door: their connection never opens, whatever
    program they run. The place is free again once the first has been silent for a while."""

    def __init__(self, contexte: zmq.Context, *portes):
        self.maitre, self.vu, self.dit = "", 0.0, 0.0
        self.fil, self.ordre = 0, 0.0  # the connection that gives the orders, and when it last did
        self.prise = contexte.socket(zmq.REP)
        self.prise.bind("inproc://zeromq.zap.01")  # where ZeroMQ asks before it accepts anyone (its RFC 27)
        for p in portes:
            p.zap_domain, p.ipv6 = b"nano", True

    def veiller(self, dire) -> None:
        while self.prise.poll(0):
            version, demande, _, adresse, *_ = self.prise.recv_multipart()
            oui = self.accepter(adresse.decode())
            self.prise.send_multipart([version, demande, *((b"200", b"OK") if oui else (b"400", b"Nano est pris")), b"", b""])
            if not oui:
                self.dire(dire, f"un autre ordinateur ({_ip(adresse.decode())}) veut piloter Nano : refusé, {_ip(self.maitre)} le tient déjà")

    def dire(self, dire, texte: str) -> None:
        if time.monotonic() - self.dit > 5:
            self.dit = time.monotonic()
            dire(texte)

    def ecouter(self, adresse: str, fil: int, dire) -> bool:
        """An order: from the master, and from one of its programs only."""
        if not self.accepter(adresse):
            return False
        t = time.monotonic()
        if fil != self.fil and t - self.ordre < 1:
            self.dire(dire, f"deux programmes de {_ip(adresse)} pilotent Nano : seul le premier est écouté, ferme l’autre")
            return False
        self.fil, self.ordre = fil, t
        return True

    def accepter(self, adresse: str) -> bool:
        """Also for each order: a computer that comes back after another has taken its place is not listened to."""
        if adresse != self.maitre and time.monotonic() - self.vu < LIBRE_APRES:
            return False
        self.maitre, self.vu = adresse, time.monotonic()
        return True


def _dernier(ordres: zmq.Socket, portier: Portier, dire) -> bytes | None:
    """Only the last order counts."""
    dernier = None
    with contextlib.suppress(zmq.Again):
        while True:
            recu = ordres.recv(zmq.NOBLOCK, copy=False)
            if portier.ecouter(recu.get("Peer-Address"), recu.get(zmq.SRCFD), dire):
                dernier = recu.bytes
    return dernier


def _ip(adresse: str) -> str:
    return adresse.removeprefix("::ffff:")


def servir(
    pilote: Pilote, cameras: dict, fin: threading.Event | None = None, cadence: int = 30, ports=(PORT_ORDRES, PORT_MESURES), dire=print, reprise=lambda: False
) -> None:
    """`reprise()`: someone at the robot's own terminal has pressed Enter."""
    fin, images = fin or threading.Event(), Images(cameras)
    contexte = zmq.Context()
    ordres, mesures = contexte.socket(zmq.PULL), contexte.socket(zmq.PUSH)
    mesures.setsockopt(zmq.SNDHWM, 2)
    portier = Portier(contexte, ordres, mesures)
    ordres.bind(f"tcp://*:{ports[0]}"), mesures.bind(f"tcp://*:{ports[1]}")
    dit, accord, qui = "", False, ""  # qui: the program that is listened to, by the name it gives itself
    try:
        while not fin.is_set():
            debut = time.monotonic()
            try:
                if reprise():
                    pilote.reprendre()
                portier.veiller(dire)
                if (ordre := _dernier(ordres, portier, dire)) is None:
                    raise zmq.Again
                ordre = json.loads(ordre)
                qui = ordre.pop("qui", "LeRobot")
                if ordre.pop("reprendre", 0):
                    pilote.reprendre()
                angles, base = de_lerobot(ordre)
                loin = max((abs(angles[j] - pilote.pose[j]) for j in angles if j != "j7"), default=0.0)
                accord = (accord or loin < PROCHE) and not pilote.arret
                if not accord and not pilote.arret:  # someone was already sending when Nano started, or while it was stopped
                    raise NanoErreur(f"l’autre ordinateur demande une pose à {loin:.0f}° d’ici → arrête sa commande, et relance-la")
                pilote.viser(angles, base)
            except zmq.Again:
                pass
            except (NanoErreur, ValueError) as e:  # stopped, or an order that makes no sense: Nano holds
                if str(e) != dit:
                    dire(dit := str(e))
            vues, alerte = images.lire(dire)
            entete = {"_cams": list(vues), "pilote": _ip(portier.maitre), "qui": qui, "envers": bool(pilote.mesure[0] > 90), "arret": pilote.arret, "alerte": pilote.alerte or alerte, **observer(pilote)}
            with contextlib.suppress(zmq.Again):  # nobody listens
                mesures.send_multipart([json.dumps(entete).encode(), *vues.values()], flags=zmq.NOBLOCK)
            time.sleep(max(0.0, 1 / cadence - (time.monotonic() - debut)))
    finally:
        for ligne in images.bilan():
            dire(ligne)
        images.fermer()
        contexte.destroy(linger=0)
