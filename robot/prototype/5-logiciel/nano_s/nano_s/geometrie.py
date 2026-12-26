"""Where Nano's parts are, how far the arm is from the rest of the robot, and the wheels' arithmetic."""

from importlib.resources import files

import numpy as np

from .config import DEMI_EMPATTEMENT, DEMI_VOIE, PRISE_JEU, RAYON_ROUE, ROUES, SOL_MAX, VITESSE_ROUE
from .moteurs import NanoErreur

# Link, its joint, the link it hangs on, joint origin in the parent's frame (mm), axis. From the frozen 3D.
CHAINE = [
    ("s2", "j1", None, (0, 0, 723), (1, 0, 0)),
    ("s3", "j2", "s2", (-261, 0, 261), (0, 0, -1)),
    ("bras", "j3", "s3", (261, 0, 261), (0, 1, 0)),
    ("avant_bras", "j4", "bras", (380, 0, 0), (0, 1, 0)),
    ("poignet", "j5", "avant_bras", (340, 0, 0), (0, 1, 0)),
    ("main", "j6", "poignet", (0, 0, 0), (-1, 0, 0)),
    ("doigt", "j7", "main", (116.5, 0, -21.5), (0, 1, 0)),
]
# Which links are watched against which. Neighbours are left out: their joint limits already keep them apart.
PAIRES = {
    "fixe": ("s3", "bras", "avant_bras", "poignet", "main", "doigt"),
    "s2": ("bras", "avant_bras", "poignet", "main", "doigt"),
    "s3": ("avant_bras", "poignet", "main", "doigt"),
    "bras": ("poignet", "main", "doigt"),
}
_D = np.load(files(__package__) / "distances.npz")  # built by etudes/enveloppes.py from the exact solids
_POINTS = {k: np.c_[_D[f"points_{k}"], np.ones(len(_D[f"points_{k}"]))].T for k, *_ in CHAINE}
_CARTES = {k: (_D[f"carte_{k}"], _D[f"coin_{k}"]) for k in PAIRES}
_PAS, LOIN = 10.0, 80.0
FOND_PINCE = (148.0, 0.0, 11.5)  # mm, middle of the pad of the fixed jaw, in the hand's frame


def _tourne(origine, axe, degres) -> np.ndarray:
    a, (x, y, z) = np.radians(degres), axe
    c, s = np.cos(a), np.sin(a)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + s * k + (1 - c) * k @ k
    m[:3, 3] = origine
    return m


def reperes(q: dict[str, float]) -> dict[str, np.ndarray]:
    """Frame of every link in the robot's frame, for joint angles in degrees."""
    r = {"fixe": np.eye(4)}
    for corps, axe, parent, origine, u in CHAINE:
        r[corps] = r[parent or "fixe"] @ _tourne(origine, u, q[axe])
    return r


def jeu(q: dict[str, float]) -> tuple[float, tuple[str, str]]:
    """Smallest distance (mm, capped at 80) between the moving parts and the rest of Nano or the floor, and between which."""
    r = reperes(q)
    pire, qui = LOIN, ("", "")
    monde = {k: r[k] @ _POINTS[k] for k in PAIRES["fixe"]}
    for corps, p in monde.items():
        if (sol := p[2].min()) < pire:
            pire, qui = sol, (corps, "sol")
    for obstacle, mobiles in PAIRES.items():
        carte, coin = _CARTES[obstacle]
        inverse = np.linalg.inv(r[obstacle])
        for corps in mobiles:
            i = np.rint(((inverse @ monde[corps])[:3].T - coin) / _PAS).astype(int)
            i = i[((i >= 0) & (i < carte.shape)).all(1)]
            if len(i) and (d := carte[i[:, 0], i[:, 1], i[:, 2]].min()) < pire:
                pire, qui = float(d), (corps, obstacle)
    return float(pire), qui


def place_objet(q: dict[str, float], diametre: float) -> np.ndarray:
    """Where the axis of a cylinder must be (mm, robot's frame) for the hand in pose `q` to arrive with its fixed jaw clear."""
    main = reperes(q)["main"]
    if diametre > SOL_MAX and q["j1"] > 90 and main[2, 0] < -0.7:
        raise NanoErreur(f"✗ un objet de {diametre:.0f} mm est trop gros pour être pris au sol par le dessus : {SOL_MAX} mm au plus → pose-le d’abord sur une table")
    return (main @ (*FOND_PINCE[:2], FOND_PINCE[2] - PRISE_JEU - diametre / 2, 1))[:3]


_L = DEMI_EMPATTEMENT + DEMI_VOIE
_MECANUM = np.array([[1, -1, -_L], [1, 1, _L], [1, 1, -_L], [1, -1, _L]]) / RAYON_ROUE  # rollers in an X seen from above
_SENS = np.array([r.sens for r in ROUES.values()])


def vers_roues(vx: float, vy: float, wz: float) -> dict[str, float]:
    """Wheel speeds (rad/s, at the servo) for a base speed in m/s and rad/s. Too fast: all slowed by the same share."""
    w = _MECANUM @ (vx, vy, wz)
    return dict(zip(ROUES, _SENS * w * min(1.0, VITESSE_ROUE / max(1e-9, abs(w).max())), strict=True))


def vers_base(roues: dict[str, float]) -> tuple[float, float, float]:
    return tuple(np.linalg.pinv(_MECANUM) @ (_SENS * [roues[r] for r in ROUES]))
