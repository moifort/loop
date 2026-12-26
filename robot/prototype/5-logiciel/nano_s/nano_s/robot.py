"""Nano as LeRobot sees it: `--robot.type=nano_s`, with LeKiwi's nine actions, so LeKiwi's client drives it over Wi-Fi."""

import time
from dataclasses import dataclass, field

from lerobot.cameras import CameraConfig
from lerobot.cameras.utils import make_cameras_from_configs
from lerobot.robots import Robot, RobotConfig
from lerobot.teleoperators import Teleoperator, TeleoperatorConfig

from .commande import ANGLES, Leader, Manette
from .config import AXES, POSES
from .garde import SansGarde
from .moteurs import NanoErreur
from .origine import Fichier
from .pilote import Pilote

CLES = {j: f"{AXES[j].cle}.pos" for j in ANGLES}  # J1 is no action: tilting the S is the command `nano-s`'s job
VITESSES = ("x.vel", "y.vel", "theta.vel")  # m/s, m/s, °/s
_PINCE = 100 / AXES["j7"].maxi  # LeRobot counts a gripper from 0 to 100


def vers_lerobot(angles: dict[str, float], base) -> dict[str, float]:
    a = {CLES[j]: float(angles[j]) * (_PINCE if j == "j7" else 1) for j in ANGLES}
    return a | {"x.vel": float(base[0]), "y.vel": float(base[1]), "theta.vel": float(base[2]) * 57.29578}


def de_lerobot(action: dict) -> tuple[dict[str, float], tuple[float, float, float]]:
    angles = {j: float(action[c]) / (_PINCE if j == "j7" else 1) for j, c in CLES.items() if c in action}
    x, y, t = (float(action.get(v, 0.0)) for v in VITESSES)
    return angles, (x, y, t / 57.29578)


def observer(p: Pilote) -> dict[str, float]:
    return vers_lerobot(p.pose, p.base_mesuree)


@RobotConfig.register_subclass("nano_s")
@dataclass(kw_only=True)
class NanoSConfig(RobotConfig):
    id: str | None = "nano"
    port_bras: str | None = None  # found by itself when left out
    port_roues: str | None = None
    cameras: dict[str, CameraConfig] = field(default_factory=dict)


class NanoS(Robot):
    config_class = NanoSConfig
    name = "nano_s"
    arm_action_prefix = "arm_"
    record_sent_action = True  # what Nano was asked after its own limits, not what the hand wanted

    def __init__(self, config: NanoSConfig):
        super().__init__(config)
        self.config = config
        ports = {"bras": config.port_bras, "roues": config.port_roues} if config.port_bras and config.port_roues else None
        self.pilote = Pilote(ports, Fichier(self.calibration_dir, self.id or "nano"))
        self.cameras = make_cameras_from_configs(config.cameras)

    @property
    def action_features(self) -> dict[str, type]:
        return dict.fromkeys((*CLES.values(), *VITESSES), float)

    @property
    def observation_features(self) -> dict:
        return self.action_features | {n: (c.height, c.width, 3) for n, c in self.config.cameras.items()}

    @property
    def is_connected(self) -> bool:
        return self.pilote.fil is not None

    @property
    def is_calibrated(self) -> bool:
        return self.pilote.fichier.chemin.exists()

    def connect(self, calibrate: bool = True) -> None:
        """LeRobot's own calibration is never started: nano-calibrer does it, and the message says so."""
        if isinstance(self.pilote.garde, SansGarde):
            from .outils import mettre_sous_tension

            self.pilote.garde, *_ = mettre_sous_tension()
        self.pilote.connecter()
        try:
            for c in self.cameras.values():
                c.connect()
        except BaseException:
            self.pilote.fermer()
            raise

    def calibrate(self) -> None:
        raise NanoErreur("lance nano-calibrer")

    def configure(self) -> None: ...

    def get_observation(self) -> dict:
        return observer(self.pilote) | {n: c.read_latest() for n, c in self.cameras.items()}

    def send_action(self, action: dict) -> dict:
        self.pilote.viser(*de_lerobot(action))
        return vers_lerobot(dict(zip(AXES, self.pilote.cible, strict=True)), self.pilote.base_demandee)

    def disconnect(self) -> None:
        """The arm goes on holding: LeRobot's habit of cutting the torque would drop it."""
        self.pilote.fermer()
        for c in self.cameras.values():
            c.disconnect()


@TeleoperatorConfig.register_subclass("nano_s_commande")
@dataclass(kw_only=True)
class NanoSCommandeConfig(TeleoperatorConfig):
    """`manette`: the whole of Nano. `leader`: the arm only, to be paired with LeRobot's keyboard in a `composite`."""

    source: str = "manette"
    port: str | None = None  # of the leader arm
    sol: bool = False  # true when Nano was started with `nano-s --sol`


class NanoSCommande(Teleoperator):
    config_class = NanoSCommandeConfig
    name = "nano_s_commande"

    def __init__(self, config: NanoSCommandeConfig):
        super().__init__(config)
        if config.source not in ("manette", "leader"):
            raise ValueError("source : manette ou leader (LeRobot se sert déjà du clavier)")
        self.config = config
        self.leader = config.source == "leader"
        self.commande = Leader(config.port, clavier=False) if self.leader else Manette()
        self.commande.envers = config.sol
        self.cible = {j: POSES["sol" if config.sol else "repos"][j] for j in ANGLES}  # where the command `nano-s` leaves the arm
        self.ouverte = self.fige = False

    @property
    def action_features(self) -> dict[str, type]:
        return dict.fromkeys(self._cles(vers_lerobot(self.cible, (0, 0, 0))), float)

    feedback_features = property(lambda self: {})
    is_connected = property(lambda self: self.ouverte)
    is_calibrated = property(lambda self: True)

    def _cles(self, action: dict) -> dict:
        """A composite adds "arm_" itself."""
        return {c.removeprefix("arm_"): v for c, v in action.items() if c.startswith("arm_")} if self.leader else action

    def connect(self, calibrate: bool = True) -> None:
        self.commande.ouvrir()
        self.ouverte, self.vu = True, time.monotonic()

    def calibrate(self) -> None: ...

    def configure(self) -> None: ...

    def get_action(self) -> dict:
        """B stops everything and Start goes on, as with `nano-s`. Start also takes Nano out of a stop of its own: `reprendre`
        travels with the action to the Raspberry Pi, LeRobot records only the nine keys it knows."""
        t = time.monotonic()
        dt, self.vu = min(0.1, t - self.vu), t
        cible, base = self.commande.lire(self.cible, dt)
        demandes = {} if self.leader else set(self.commande.commandes)  # the leader has no keys here: LeRobot reads the keyboard
        reprend = "\n" in demandes
        self.fige = (self.fige or " " in demandes) and not reprend
        if not self.leader:
            self.commande.commandes.clear()
        if self.fige:
            base = (0.0, 0.0, 0.0)
        else:
            self.cible = cible
        return self._cles(vers_lerobot(self.cible, base)) | ({"reprendre": 1.0} if reprend else {})

    def send_feedback(self, feedback: dict) -> None: ...

    def disconnect(self) -> None:
        self.commande.fermer()
        self.ouverte = False
