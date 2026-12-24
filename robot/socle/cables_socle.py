"""Cables of the base, fitted to the printed gutters. Input: cables.json, the centre lines of the 3D plan.

Run from robot/: uv run --python 3.13 --with numpy python socle/cables_socle.py <output folder>
Writes the four cables_socle_*.stl.txt of the 3D Builds project and lignes.json, the adjusted centre lines.
"""
import base64, json, struct, sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
NAME = {"P": "puissance", "B": "bus", "U": "usb", "V": "capteurs"}


def soft_floor(z, low, k=1.5):
    return low + k * np.logaddexp(0, (z - low) / k)


def fade(P, start, vec, reach):
    """Move one end of a cable by vec, fading along its length."""
    Q = P if start else P[::-1]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    w = np.clip(1 - s / reach, 0, 1)
    w = w * w * (3 - 2 * w)
    Q = Q + w[:, None] * np.array(vec, float)
    return Q if start else Q[::-1]


def curve(points, step=3.0):
    """Centripetal spline through control points."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        t = np.cumsum([0] + [np.linalg.norm(v) ** 0.5 + 1e-9 for v in (b - a, c - b, d - c)])
        for u in np.linspace(t[1], t[2], max(2, int(np.linalg.norm(c - b) / step)), endpoint=False):
            m = lambda x, y, i, j: ((t[j] - u) * x + (u - t[i]) * y) / (t[j] - t[i])
            e, f, g = m(a, b, 0, 1), m(b, c, 1, 2), m(c, d, 2, 3)
            out.append(m(m(e, f, 0, 2), m(f, g, 1, 3), 1, 2))
    return np.array(out + [p[-2]])


def fit(n, r, P):
    x, y, z = P.T
    sx, sy = (np.sign(P[len(P) // 2]) + (P[len(P) // 2] == 0))[:2]
    if n in (50, 51, 54, 55):  # corner probes moved in
        P = fade(P, False, [2.6 * np.sign(x[-1]), -2.6 * np.sign(y[-1]), 0], 30)
    if n in (52, 53, 56, 57):  # side probes moved in
        P = fade(P, True, [0, -3.8 * np.sign(y[0]), 0], 16)
    if n == 36:
        P = P.copy()
        P[:, 0] = np.linspace(-50, -61, len(P))
    if n == 37:
        P = fade(P, True, [6, 0, 0], 40)
    if n in (32, 33, 34, 35, 44, 45, 46, 47):  # spare length so that a wheel unit comes out with its plugs
        m = np.array([1 if n in (32, 33, 44, 45) else -1, 1, 1])
        P = spare(n, P * m) * m
    if n == 59:
        P = curve(PATH59)
    if n == 38:  # over the rail of the inertial unit
        w = np.clip(1 - np.linalg.norm((P[:, :2] - [158, 44]) / [14, 22], axis=1) ** 2, 0, 1)
        P = P + np.c_[0 * w, 0 * w, 5 * w]
    if n == 40:
        i = np.nonzero(P[:, 1] > 80)[0][0]
        P = np.vstack([P[:i], curve([P[i], [-206, 92, 93], [-203, 100.5, 93.7], [-198.5, 101.8, 93.7], [-194.5, 100.5, 93.7]])])
    if n == 58:  # down the front wall, then under the spare loops
        P = np.vstack([curve(PATH58), P[(P[:, 0] < 209) & ((P[:, 1] > 22) | (P[:, 0] < 195)) & (np.arange(len(P)) > len(P) // 9)]])
        q = (P[:, 0] > 212) & (np.abs(P[:, 1]) < 8) & (P[:, 2] < 45)
        P[q, 2] = soft_floor(P[q, 2], 35.2 + r, 0.4)
    P = np.array(P, float)
    a = np.abs(P)
    # floor of the gutters, then the thicker floor in front of the wheels
    g = (a[:, 1] > 79) & (a[:, 1] < 106) & (a[:, 0] < 187)
    P[g, 2] = soft_floor(P[g, 2], 33.7 + r, 0.6)
    if n in (52, 53):  # above the bridge of the rear cassette
        w = np.clip((30 - a[:, 1]) / 10, 0, 1) * (P[:, 0] < -180)
        P[:, 2] += w * np.maximum(0, 55.6 - P[:, 2])
    return P


def loop(z, side):
    """Spare length for one motor: along the middle bay, 12 mm radius turn through the front windows, back to the motor
    on that side. The wheel unit can then come out 65 mm, plugs still on. x and z from the front left corner."""
    a = np.radians
    arc = lambda x, y, t0, t1: [[x + 12 * np.cos(a(t)), y + 12 * np.sin(a(t)), z] for t in np.linspace(t0, t1, int(abs(t1 - t0) / 11) + 2)]
    k = np.degrees(np.arcsin(16 / 24))
    P = [[250, -4, z]] + arc(256.1, -16, 90, k)[1:] + arc(274, 0, k - 180, 180 - k)[1:] + arc(256.1, 16, -k, -90)[1:] + arc(250, 16, -90, -180)
    return np.array(P) * [1, side, 1]


def spare(n, P):
    """Motor cables of one cassette, front coordinates."""
    if n in (32, 34):  # power in, to the right motor
        i = np.nonzero(np.abs(P[:, 0]) > 203)[0][0]
        i = np.nonzero((np.abs(P[:, 0]) > 203) & (P[:, 1] > -30))[0][0]
        L = loop(41.5, -1)
        return np.vstack([P[:i], curve([P[i], [206.5, -13, 41.5], [214, -2, 41.5], [230, 4, 41.5], L[0]]), L[1:-1], [[238, -18, 43]]])
    if n in (44, 46):  # data in, to the left motor
        i = np.nonzero((P[:, 0] > 200) & (P[:, 1] < 30))[0][0]
        L = loop(55.5, 1)
        return np.vstack([P[:i], curve([P[i], [208, 13, 43], [218, 0, 46], [234, -4, 53], L[0]]), L[1:-1], [[238, 18, 55]]])
    L = loop(46.4 if n in (33, 35) else 51, 1)  # right motor to left motor
    E = L[np.nonzero(L[:, 0] > 250)[0][-1] + 1 :]  # last bend, up to the motor
    return np.vstack([E[::-1] * [1, -1, 1], L[1:]])


PATH58 = [[301.5, 4, 69], [297, 4, 64], [295.3, 4, 57], [295.2, 3, 47], [292, 2, 40], [284, 0, 37], [262, 0, 37], [240, 0, 37], [224, 0, 37], [214, 2, 37.5], [207, 9, 38.5], [203.5, 18, 39.5]]
PATH59 = [[-301.5, 4, 69], [-297, 4, 64], [-295.3, 4, 57], [-295.2, 3, 47], [-292, 2, 40], [-284, 0, 37], [-262, 0, 37], [-240, 0, 37], [-222, 2, 37], [-208, 8, 38], [-200, 18, 41], [-196.5, 27, 50], [-197, 34, 62], [-192, 39, 74], [-184, 40, 79], [-176, 40, 78], [-172, 40, 67.7]]


def thin(P):
    o = [P[0]]
    for i in range(1, len(P) - 1):
        u, v = P[i] - o[-1], P[i + 1] - P[i]
        L = np.linalg.norm(u)
        if L < 0.05:
            continue
        if u @ v < np.cos(np.radians(5)) * L * np.linalg.norm(v) or L > 60:
            o.append(P[i])
    return np.array(o + [P[-1]])


def tube(P, r, n=8):
    P = thin(P)
    t0, t1 = P[0] - P[1], P[-1] - P[-2]
    C = np.vstack([P[0] + t0 / np.linalg.norm(t0) * r * 0.7, P, P[-1] + t1 / np.linalg.norm(t1) * r * 0.7])
    R = np.r_[r * 0.7, np.full(len(P), r), r * 0.7]
    side, V = None, []
    for i, c in enumerate(C):
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]
        t = t / np.linalg.norm(t)
        side = np.cross(t, [0, 0, 1] if abs(t[2]) < 0.8 else [1, 0, 0]) if side is None else side - t * (side @ t)
        side = side / np.linalg.norm(side)
        q = 2 * np.pi * np.arange(n) / n
        V.append(c + R[i] * (np.cos(q)[:, None] * side + np.sin(q)[:, None] * np.cross(t, side)))
    T = []
    for a, b in zip(V, V[1:]):
        for j in range(n):
            k = (j + 1) % n
            T += [[a[j], a[k], b[j]], [a[k], b[k], b[j]]]
    for j in range(1, n - 1):
        T += [[V[0][0], V[0][j + 1], V[0][j]], [V[-1][0], V[-1][j], V[-1][j + 1]]]
    T = np.array(T)
    if np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0:
        T = T[:, ::-1]
    return T


def main():
    groups, lines = {}, []
    for s in json.loads((Path(__file__).parent / "cables.json").read_text()):
        P = np.array(s["pts"], float)
        if 20 <= s["n"] < 60:
            P = fit(s["n"], s["r"], P)
        groups.setdefault(s["type"], []).append(tube(P, s["r"]))
        lines.append({**s, "pts": np.round(P, 2).tolist()})
    for k, g in groups.items():
        T = np.concatenate(g)
        rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["v"] = T
        data = bytes(80) + struct.pack("<I", len(T)) + rec.tobytes()
        (OUT / f"cables_socle_{NAME[k]}.stl.txt").write_text(base64.b64encode(data).decode())
    (OUT / "lignes.json").write_text(json.dumps(lines))


main()
