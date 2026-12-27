# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy", "pyvista", "pillow", "manifold3d", "matplotlib"]
# ///
"""Pictures of the charging station for the README, from the CAD command's --built file.

uv run --no-project 3d-builds/recharge/source/rendu.py BUILT.json [arrivee coupe recepteur]
uv run --no-project 3d-builds/recharge/source/rendu.py BUILT.json dessous         the --built file of the recessed version, see variante.py
uv run --no-project 3d-builds/recharge/source/rendu.py compare                    both versions cut through the coil and its wires, from the saved solids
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
        n = b["id"].split("#")[-1]; s = d["shapes"][b["shape"]]; f = ICI / "project" / f"{b['file']}.txt"; v = ICI / "encastree" / f.name; f = v if v.exists() and (not f.exists() or "ecran" in str(d["bodies"])) else f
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
    for pos, i in (((-600, -900, 1400), .75), ((900, -300, 500), .35), ((-300, 900, 700), .6), ((200, -500, -900), .7 if cam[0][2] < 0 else 0)): p.add_light(pv.Light(position=pos, focal_point=(0, 0, 80), intensity=i, positional=False))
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
    "dessous": dict(taille=(1400, 800), cam=((330, -620, -760), (15, -25, 30), (0, 0, 1)), angle=27, sans=tuple(STATION) + ("nano_corps",)),
    "recepteur": dict(taille=(1300, 900), cam=((70, 330, 480), (48, 36, 88), (0, 0, 1)), angle=25, sans=("nano_corps",)),
}


def compare(y=1.7):
    """section along Nano, through one wire of the coil: today's tray above, the recessed coil below"""
    import manifold3d as m3
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as Trace
    lit = lambda f: {k[:-2]: m3.Manifold(m3.Mesh(z[k], z[k[:-2] + "|f"])) for z in [np.load(ICI / f)] for k in z.files if k.endswith("|v")}
    A = lit("solides.npz"); versions = (("Aujourd’hui : la bobine sous le plancher", "6,5 mm", 21.5, A), ("Variante : la bobine dans le plancher", "3 mm", 25., {**A, **lit("encastree.npz")}))
    teintes = {"lest": "#7b828a", "chassis": "#c3cad2", "berceau_batterie": "#f0b429", "batterie": "#2b6cb0", "barre_acier": "#979ea6", "plaque": "#b9b3a6", "semelle": "#565d66", "bobine_emettrice": "#b8693a", "bac_recepteur": "#e8c07d", "bobine_receptrice": "#b8693a", "ecran": "#1f7a8c", "passe_fil": "#d9480f", "cables_recepteur": "#8a4a22"}
    plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]; f, axes = plt.subplots(2, 1, figsize=(12, 8.6)); f.patch.set_facecolor("white")
    for ax, (titre, bosse, bas, K) in zip(axes, versions):
        for n, c in teintes.items():
            if n not in K: continue
            for p in [K[n].rotate([90, 0, 0]).slice(y).to_polygons()]:       # y becomes the height, z becomes -y
                if not p: continue
                q = [np.array(a) * [1, -1] for a in p]; ax.add_patch(PathPatch(Trace(np.concatenate([np.r_[a, a[:1]] for a in q]), np.concatenate([[1] + [2] * (len(a) - 1) + [79] for a in q])), fc=c, ec="#20252b", lw=.6))
        ax.axhline(0, color="#20252b", lw=1.5); ax.set(xlim=(-160, 62), ylim=(-6, 66), aspect="equal"); ax.axis("off"); ax.set_title(titre, loc="left", fontsize=15, fontweight="bold")
        mot = lambda t, x, z, a, b: ax.annotate(t, xy=(a, b), xytext=(x, z), fontsize=11, va="center", ha="center", color="#20252b", arrowprops=dict(arrowstyle="-", color="#20252b", lw=.8), bbox=dict(fc="white", ec="none", pad=1.5, alpha=.9))
        ax.text(-112, 41, "lest, acier, 17 mm", color="white", fontsize=11, ha="center", va="center"); ax.text(-40, 58, "batterie", color="white", fontsize=11, ha="center", va="center"); ax.text(46, 58, "barre", color="white", fontsize=11, ha="center", va="center")
        mot("plancher, alu 4 mm", 46, 18.5, 40, 29.5); mot("fils", 21, 14.5, 12, bas + 3.2); mot("bobine et ferrite", -72, 14.5, -88, bas + 3.2); ax.text(24, 4.5, "plaque au sol", fontsize=11, va="center", color="#20252b")
        if "ecran" in K: mot("feuille d’alu 0,5 mm", -100, 21, -104, 31.7)
        ax.annotate("", xy=(-150, bas), xytext=(-150, 28), arrowprops=dict(arrowstyle="<->", color="#c62f1d", lw=1.4, shrinkA=0, shrinkB=0)); ax.plot([-152, -130], [bas, bas], color="#c62f1d", lw=.8); ax.text(-150, bas - 3.2, f"bosse {bosse}", color="#c62f1d", fontsize=12, fontweight="bold", ha="center", va="center")
    f.tight_layout(); f.savefig(ICI / "encastree.png", dpi=110); plt.close(f); Image.open(ICI / "encastree.png").convert("RGB").save(ICI / "encastree.jpg", quality=88); (ICI / "encastree.png").unlink(); print("encastree", (ICI / "encastree.jpg").stat().st_size // 1000, "ko")


if __name__ == "__main__":
    if sys.argv[1] == "compare": sys.exit(compare())
    P = charge(sys.argv[1])
    for n in sys.argv[2:] or [v for v in VUES if v != "dessous"]: image(P, n, **VUES[n])
