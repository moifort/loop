"""From encoder steps to joint angles, and back to the right turn after a power cut.

A servo knows its angle within one turn as soon as it is powered, but forgets how many turns it has made. Behind a
gearbox one turn is only 79° at the joint: too far apart to be mistaken by eye, not something to guess alone.
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from lerobot.motors import MotorCalibration
from lerobot.utils.constants import HF_LEROBOT_CALIBRATION

from .config import AXES, NOMS, POSES, Axe
from .moteurs import NanoErreur

DOSSIER = HF_LEROBOT_CALIBRATION / "robots" / "nano_s"


def calibrer(a: Axe, brut: int, sens: int) -> MotorCalibration:
    """`brut`: encoder steps, without offset, with the joint on its mark. The middle of the travel is made to read 2048."""
    k = 4096 / 360 * a.reduction * sens
    milieu = brut + ((a.mini + a.maxi) / 2 - a.repere) * k
    offset = max(-2047, round(milieu) % 4096 - 2048)  # 11 bits and a sign: -2048 does not exist
    centre, demi = (milieu - offset) % 4096, (a.maxi - a.mini) / 2 * abs(k)
    return MotorCalibration(a.id, int(sens < 0), offset, round(centre - demi), round(centre + demi))


class Echelle:
    """Steps reported by a servo <-> degrees at the joint."""

    def __init__(self, a: Axe, cal: MotorCalibration):
        self.cal, sens = cal, -1 if cal.drive_mode else 1
        self.k = 4096 / 360 * a.reduction * sens
        self.zero = (cal.range_min + cal.range_max) / 2 - (a.mini + a.maxi) / 2 * self.k

    def degres(self, pas: float) -> float:
        return (pas - self.zero) / self.k

    def pas(self, degres: float) -> int:
        return round(self.zero + degres * self.k)


@dataclass
class Fichier:
    """LeRobot's own calibration file, and next to it what must survive a restart of the computer."""

    dossier: Path | None = None  # DOSSIER, looked up when needed: the virtual Nano has its own
    nom: str = "nano"

    @property
    def chemin(self) -> Path:
        return (self.dossier or DOSSIER) / f"{self.nom}.json"

    def lire(self) -> dict[str, MotorCalibration]:
        if not self.chemin.exists():
            return {}
        try:
            return {j: MotorCalibration(**c) for j, c in json.loads(self.chemin.read_text()).items()}
        except (ValueError, TypeError, AttributeError) as e:
            raise NanoErreur(f"✗ la calibration est illisible ({self.chemin}) → efface ce fichier, puis lance nano-calibrer") from e

    def ecrire(self, cal: dict[str, MotorCalibration]) -> None:
        self._poser(self.chemin, {j: asdict(c) for j, c in cal.items()})

    def etat(self) -> dict:
        """{"tours": whole servo turns to add per joint, "pose": last angles}. Empty when unknown."""
        try:
            return json.loads(self.chemin.with_suffix(".etat.json").read_text())
        except (OSError, ValueError):
            return {}

    def noter(self, tours: dict[str, int], pose: dict[str, float]) -> None:
        self._poser(self.chemin.with_suffix(".etat.json"), {"tours": tours, "pose": {j: round(v, 1) for j, v in pose.items()}})

    def _poser(self, chemin: Path, contenu: dict) -> None:
        brouillon = chemin.with_suffix(".tmp")
        try:
            chemin.parent.mkdir(parents=True, exist_ok=True)
            brouillon.write_text(json.dumps(contenu, indent=1))
            brouillon.replace(chemin)  # never half a file, even when the power goes
        except OSError as e:
            raise NanoErreur(f"✗ je ne peux pas écrire dans {chemin.parent} ({e.strerror}) → fais de la place sur la carte : rm -r ~/.cache/uv, puis relance") from e


CONNUES = {"replie": "replié : S couché, bras dans son pli", "repos": "debout, bras rangé : S droit sur ses deux tiges, avant-bras relevé vers l’avant"}


def au_plus_pres(nom: str, lus: dict[str, float], surs: set[str]) -> dict[str, float]:
    """The pose the servos may be describing that is nearest to the known one. `surs`: joints whose turns are known."""
    tour = {j: 0 if j in surs or not a.multitour else 360 / a.reduction for j, a in AXES.items()}
    return {j: v + (tour[j] and tour[j] * round((POSES[nom][j] - v) / tour[j])) for j, v in lus.items()}


def loin(pose: dict[str, float]) -> str:
    """What keeps this pose from being one of the two known ones, or "". One turn is 79° at J1 to J3: 15° away, no doubt is left."""

    def ecarts(nom: str) -> dict[str, float]:
        return {j: abs(pose[j] - v) - (15 if AXES[j].multitour else 30) for j, v in POSES[nom].items() if j != "j7"}

    j, trop = min((max(ecarts(nom).items(), key=lambda e: e[1]) for nom in CONNUES), key=lambda e: e[1])
    return f"{NOMS[j]} n’est pas à sa place" if trop > 0 else ""
