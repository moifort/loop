# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy", "pyvista", "pillow"]
# ///
"""Pictures of the charging station for the README, from the CAD command's --built file.

uv run --no-project 3d-builds/recharge/source/rendu.py BUILT.json [arrivee coupe recepteur]
"""
import base64
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image
import pyvista as pv

ICI = Path(__file__).resolve().parent.parent / "station"
STATION = {"plaque", "semelle", "bobine_emettrice", "cable_plaque", "repere", "boitier_fond", "boitier_capot", "circuit_emetteur", "carte_coupure", "pieds", "fils_boitier", "vis_station", "alimentation"}


def charge(built):
    d, out = json.loads(Path(built).read_text()), {}
    for b in d["bodies"]:
        n = b["id"].split("#")[-1]; s = d["shapes"][b["shape"]]; f = ICI / "project" / f"{b['file']}.txt"
        teinte = dict(re.findall(r'color (\w+) "(#[0-9a-f]+)"', f.read_text()))
        v = np.frombuffer(base64.b64decode(s["positions"]), np.float32).reshape(-1, 3).astype(float); i = np.frombuffer(base64.b64decode(s["indices"]), np.uint32).reshape(-1, 3)
        M = np.array(b["matrix"], float).reshape(4, 4); M = M if abs(M[3, :3]).sum() == 0 else M.T
        m = pv.PolyData(v @ M[:3, :3].T + M[:3, 3] - [60, 0, 0], np.c_[np.full(len(i), 3), i])
        c = np.array([pv.Color(b["color"]).int_rgb] * len(i), np.uint8); prem = min(q["first"] for q in s["faces"]); div = 3 if max(q["first"] + q["count"] for q in s["faces"]) > len(i) + prem else 1
        for q, w in zip(s["faces"], b["faces"]):
            for k in w.get("features", []):
                if k in teinte: c[q["first"] // div:(q["first"] + q["count"]) // div] = pv.Color(teinte[k]).int_rgb
        m.cell_data["c"] = c; out[n] = m
    return out


def image(P, nom, taille, cam, angle, sans=(), decale=0, coupe=None, clair=()):
    p = pv.Plotter(off_screen=True, window_size=[2 * t for t in taille], lighting="none"); p.set_background("#ffffff")
    p.enable_anti_aliasing("ssaa")
    for pos, i in (((-600, -900, 1400), .75), ((900, -300, 500), .35), ((-300, 900, 700), .6)): p.add_light(pv.Light(position=pos, focal_point=(0, 0, 80), intensity=i, positional=False))
    for n, m in P.items():
        if n in sans: continue
        if decale and n not in STATION: m = m.translate((0, decale, 0))
        if coupe is not None and n not in ("cables_recepteur", "carte_protection", "thermostat"): m = m.clip("y", origin=(0, coupe, 0), invert=False)
        if not m.n_cells: continue
        p.add_mesh(m, scalars="c", rgb=True, ambient=.3, diffuse=.75, specular=.08, opacity=.25 if n in clair else 1, smooth_shading=False)
        e = m.extract_feature_edges(35, boundary_edges=coupe is not None, non_manifold_edges=False, manifold_edges=False)
        if e.n_points and n != "nano_corps": p.add_mesh(e, color="#20252b", line_width=1.2, opacity=.35)
    p.camera_position = cam; p.camera.view_angle = angle; p.show(auto_close=False)
    im = Image.fromarray(p.screenshot(return_img=True)).resize(taille, Image.LANCZOS); im.save(ICI / f"{nom}.jpg", quality=86); p.close(); print(nom, (ICI / f"{nom}.jpg").stat().st_size // 1000, "ko")


VUES = {
    "arrivee": dict(taille=(1500, 1059), cam=((-900, 1700, 1050), (-190, -60, 300), (0, 0, 1)), angle=33, decale=-330),
    "coupe": dict(taille=(1500, 560), cam=((-5, -1500, 95), (-5, 0, 74), (0, 0, 1)), angle=7, sans=("nano_corps", "nano_cables", "nano_sangles", "boitier_fond", "boitier_capot", "alimentation"), coupe=-3.5),
    "recepteur": dict(taille=(1300, 900), cam=((70, 330, 480), (48, 36, 88), (0, 0, 1)), angle=25, sans=("nano_corps",)),
}
if __name__ == "__main__":
    P = charge(sys.argv[1])
    for n in sys.argv[2:] or VUES: image(P, n, **VUES[n])
