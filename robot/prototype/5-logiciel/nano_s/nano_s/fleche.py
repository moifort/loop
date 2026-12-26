"""How much Nano bends under its own weight, and the joint angles that lift the hand back.

Stiffness of the printed sections: `raideurs.json`, copied as it is from 02-structure (glued sleeves, new PETG, 23 °C).
Gearboxes and motors: estimated there too. What the hand carries is unknown to the driver, hence not corrected.
"""

import json
from importlib.resources import files

import numpy as np

from .config import MASSES
from .geometrie import CHAINE, reperes

RAIDEUR = {"j1": 2500, "j2": 2500, "j3": 2500, "j4": 600, "j5": 150}  # N·m/rad, motor and gearbox. Estimated
JEU = {"j1": 0.45, "j2": 0.45, "j3": 0.45}  # °, play of the gearbox, which the weight takes up. Estimated, 0.3 to 0.6
PINCE = (0.150, 0.0, 0.0)  # m, between the fingers, from J6
_L = json.loads((files(__package__) / "raideurs.json").read_text())["troncons"]
_T = np.diag([-1, -1, 1, -1, -1, 1.0])  # 02 draws the arm towards -X, the kinematics towards +X
_S = {k: np.array(t["souplesse"]) for k, t in _L.items()}
# Under each joint, the compliance of the section that carries it, in the frame of the link it belongs to.
SOUPLESSE = {"j1": _S["pied"] + _S["s1haut"], "j2": _S["s2"], "j3": _S["s3"], "j4": _T @ _S["bras"] @ _T, "j5": _T @ _S["avbras"] @ _T}
_LIENS = [c[0] for c in CHAINE]
_POIDS = [(_LIENS.index(k), kg * 9.81, np.array([*p, 1e3]) / 1e3) for k, points in MASSES.items() for kg, p in points]
CORRIGES = ("j2", "j3", "j4", "j5")
LEVE_MAX = 6.0  # °, whatever the sum says: Nano gives by 2 to 3°


def _bras(q: dict[str, float]):
    """Joint origins (m), joint axes, link rotations and the point between the fingers, in the robot's frame."""
    r = {k: m.copy() for k, m in reperes(q).items()}
    for m in r.values():
        m[:3, 3] /= 1e3
    origines = {j: r[corps][:3, 3] for corps, j, *_ in CHAINE}
    axes = {j: r[corps][:3, :3] @ u for corps, j, _, _, u in CHAINE}
    return r, origines, axes, (r["main"] @ (*PINCE, 1))[:3]


def fleche(q: dict[str, float], charge: float = 0.0, bras=None) -> tuple[np.ndarray, np.ndarray]:
    """How far (m) and by what angle (rad) the hand moves away from where a rigid Nano would hold it. `charge`: kg held."""
    r, origines, axes, main = bras or _bras(q)
    poids = [(i, n, (r[_LIENS[i]] @ p)[:3]) for i, n, p in _POIDS] + [(5, 9.81 * charge, main)]
    d, angle = np.zeros(3), np.zeros(3)
    for i, (_, j, parent, *_) in enumerate(CHAINE[:5]):
        o, porte = origines[j], [(n, x) for k, n, x in poids if k >= i]
        force = np.array([0, 0, -sum(n for n, _ in porte)])
        moment = sum((np.cross(x - o, (0, 0, -n)) for n, x in porte), np.zeros(3))
        rot = r[parent or "fixe"][:3, :3]
        w = SOUPLESSE[j] @ np.r_[rot.T @ force, rot.T @ moment]
        autour = float(axes[j] @ moment)  # what the gearbox feels; its play closes smoothly around zero
        tourne = rot @ w[3:] + axes[j] * (autour / RAIDEUR[j] + np.radians(JEU.get(j, 0) / 2) * np.tanh(autour))
        d += rot @ w[:3] + np.cross(tourne, main - o)
        angle += tourne
    return d, angle


def couples(q: dict[str, float], charge: float = 0.0) -> dict[str, float]:
    """N·m that the weight of the arm puts on J1 to J5. `charge`: kg held."""
    r, origines, axes, main = _bras(q)
    poids = [(i, n, (r[_LIENS[i]] @ p)[:3]) for i, n, p in _POIDS] + [(5, 9.81 * charge, main)]
    return {j: float(axes[j] @ sum((np.cross(x - origines[j], (0, 0, -n)) for k, n, x in poids if k >= i), np.zeros(3))) for i, j in enumerate(origines) if i < 5}


def correction(q: dict[str, float], part: float = 1.0) -> dict[str, float]:
    """Degrees to add to each joint so that the bent arm holds the hand where the pose `q` puts it. Fades out as the S leans:
    folding follows a path checked as it is. A straight elbow cannot bring the hand back along the arm: the sum is damped, so
    that it leaves these few millimetres there instead of asking for 48° (12-contre-logiciel)."""
    debout = max(0.0, 1 - abs(q["j1"]) / 10)
    if not debout:
        return dict.fromkeys(q, 0.0)
    _, origines, axes, main = b = _bras(q)
    d, angle = fleche(q, bras=b)
    j = np.array([np.r_[np.cross(axes[a], main - origines[a]), 0.1 * axes[a]] for a in CORRIGES]).T
    dq = np.linalg.solve(j.T @ j + 1e-2 * np.eye(4), -j.T @ np.r_[d, 0.1 * angle])
    return dict.fromkeys(q, 0.0) | {a: float(np.clip(part * debout * np.degrees(v), -LEVE_MAX, LEVE_MAX)) for a, v in zip(CORRIGES, dq, strict=True)}
