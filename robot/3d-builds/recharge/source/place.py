# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "manifold3d", "trimesh", "scipy", "pyamg"]
# ///
"""Do the charging station and its receiver fit Nano? Contacts, arrival, removal, wire bends, and the boxes of the heat model.

uv run --no-project 3d-builds/recharge/source/place.py                              fails on a contact, a tight bend or a wrong box
uv run --no-project 3d-builds/recharge/source/place.py --maj BUILT.json BASE.pkl    takes new solids: the CAD command's --built file, and Nano's base as {name: (vertices, faces)}

solides.npz holds both sets of meshes, in Nano's own axes (mm, front +X, left +Y, floor Z 0).
"""
import base64
import json
from pathlib import Path
import pickle
import re
import sys

import manifold3d as m3
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from chaleur import DX, boites  # noqa: E402

SOLIDES, PROJET = HERE.parent / "station/solides.npz", HERE.parent / "station/project"
STATION = ["plaque", "semelle", "bobine_emettrice", "cable_plaque", "repere", "boitier_fond", "boitier_capot", "circuit_emetteur", "carte_coupure", "pieds", "fils_boitier", "vis_station", "alimentation"]
RECEPTEUR = ["bac_recepteur", "bobine_receptrice", "support_recepteur", "circuit_recepteur", "cables_recepteur", "passe_fil", "vis_recepteur"]
FILETS = {("vis_recepteur", "chassis"), ("boitier_capot", "vis_station")}      # threads cut or formed by the screw
# box of the heat model -> solid it stands for, and the largest difference accepted, mm
ROUES, NANO, CAMERA = (202, 298, 121), 325, (1140, 1280 / 2 / np.tan(np.radians(43)))              # wheels: |X| from, to, |Y|. Half length of Nano. Gemini 335: height, pixels per radian at 1280 px
BOITES = {"batterie": ("batterie", 3), "recepteur": ("circuit_recepteur", 2), "mur": ("G:mur_froid", 1), "lest": ("lest", 2)}


def maj(built, base):
    import trimesh
    d, out = json.loads(Path(built).read_text()), {}
    for b in d["bodies"]:
        n = b["id"].split("#")[-1]
        if n not in STATION + RECEPTEUR + ["plancher", "lest"]: continue
        s = d["shapes"][b["shape"]]; v = np.frombuffer(base64.b64decode(s["positions"]), np.float32).reshape(-1, 3).astype(float)
        M = np.array(b["matrix"]).reshape(4, 4); M = M if abs(M[3, :3]).sum() == 0 else M.T
        t = trimesh.Trimesh(v @ M[:3, :3].T + M[:3, 3] - [DX, 0, 0], np.frombuffer(base64.b64decode(s["indices"]), np.uint32).reshape(-1, 3)); t.merge_vertices(digits_vertex=4)
        out[{"plancher": "chassis"}.get(n, n)] = (t.vertices, t.faces)
    for n, (v, f) in pickle.load(open(base, "rb")).items():
        v = np.asarray(v)
        if n in out or v[:, 2].min() > 168 or n.startswith("roue_"): continue                     # wheels: checked by their inner edge below
        out[n] = (v, np.asarray(f))
    np.savez_compressed(SOLIDES, **{f"{n}|{k}": a.astype(t) for n, vf in out.items() for k, a, t in zip("vf", vf, (np.float32, np.uint32))})
    print(len(out), "solides,", SOLIDES.stat().st_size // 1000, "ko")


def main():
    if "--maj" in sys.argv: i = sys.argv.index("--maj"); maj(*sys.argv[i + 1:i + 3])
    z = np.load(SOLIDES); K = {k[:-2]: m3.Manifold(m3.Mesh(z[k], z[k[:-2] + "|f"])) for k in z.files if k.endswith("|v")}
    base = {n: k for n, k in K.items() if n not in STATION + RECEPTEUR}; ok = True

    def dit(bon, texte): nonlocal ok; ok &= bool(bon); print("OK    " if bon else "ÉCHEC ", texte)
    B = {n: np.array(k.bounding_box()) for n, k in K.items()}
    pres = lambda a, b, e=0: (a[:3] <= b[3:] + e).all() and (b[:3] <= a[3:] + e).all()
    creux = [n for n, k in K.items() if k.is_empty()]; dit(not creux, f"{len(K)} solides fermés {creux or ''}")
    T = [(a, b, round((K[a] ^ K[b]).volume(), 2)) for i, a in enumerate(STATION + RECEPTEUR) for b in (STATION + RECEPTEUR)[i + 1:] + list(base)
         if (a, b) not in FILETS and pres(B[a], B[b])]
    T = [t for t in T if t[2] > .05]; dit(not T, f"aucun contact, Nano posé {T or ''}")
    st = m3.Manifold.batch_boolean([K[n] for n in STATION], m3.OpType.Add); nano = {**base, **{n: K[n] for n in RECEPTEUR}}; T = set()
    for y in range(15, 331, 15):
        s = st.translate([0, y, 0]); b = np.array(s.bounding_box()); T |= {(y, n) for n, k in nano.items() if pres(b, B[n]) and (s ^ k).volume() > .05}
    dit(not T, f"aucun contact pendant l’arrivée de côté, sur 330 mm {sorted(T) or ''}")
    g = B["bac_recepteur"][2] - B["plaque"][5]; dit(g >= 12, f"{g:.1f} mm libres entre la plaque et Nano, 12 visés")
    roue = 202 - max(abs(B["plaque"][[0, 3]])); dit(roue >= 15, f"{roue:.0f} mm entre la plaque et les roues, 15 visés pour se décaler")
    dit(B["plaque"][5] + .3 <= 9.4 and abs(B["plaque"][[0, 1, 3, 4]] - [-DX, 0, -DX, 0]).max() <= 135, f"plaque de {B['plaque'][5]:.1f} mm d’épaisseur, entièrement cachée sous Nano")
    r = (K["cable_plaque"] ^ m3.Manifold.cube([ROUES[1] - ROUES[0] + 30, 900, 90]).translate([-ROUES[1] - 15, -300, -1])).bounding_box()[1] - ROUES[2]; dit(r >= 30, f"{r:.0f} mm entre les roues et le câble, 30 visés")
    r = -NANO - B["boitier_capot"][3]; dit(r >= 30, f"{r:.0f} mm entre Nano garé et le boîtier, 30 visés")
    c, a = B["boitier_capot"], B["alimentation"]; bloc = (K["alimentation"] ^ m3.Manifold.cube([125, 60, 90]).translate([-DX - 460, 134, -1])).bounding_box(); dit(c[5] <= 40.1 and c[0] < bloc[0] and bloc[5] < c[5], f"un seul boîtier de {c[3] - c[0]:.0f} × {c[4] - c[1]:.0f} × {c[5]:.0f} mm, bloc d’alimentation dedans, fermé")
    px = [CAMERA[1] * 12 / np.hypot(CAMERA[0], d) * CAMERA[0] / np.hypot(CAMERA[0], d) for d in (400, 1000)]; dit(px[1] >= 3, f"repère : une case fait {px[0]:.1f} pixels à 0,4 m et {px[1]:.1f} à 1 m, 3 visés, image de 1280 pixels")
    T = set()
    for n in ("support_recepteur", "circuit_recepteur"):
        for h in range(2, 150, 6):
            s = K[n].translate([0, 0, h]); b = np.array(s.bounding_box()); T |= {(n, h, m) for m, k in base.items() if pres(b, B[m]) and (s ^ k).volume() > .05}
    dit(not T, f"support et circuit sortent par le haut {sorted(T) or ''}")
    for f in ("cable_plaque", "fils_boitier", "cables_recepteur"):
        L = re.findall(r"(\w+) = tube\(.*d: ([\d.]+) mm, bend: ([\d.]+) mm\)", (PROJET / f"{f}.part.txt").read_text()); mauvais = [n for n, d, r in L if float(r) < 3 * float(d) - 1e-9]
        dit(L and not mauvais, f"{f} : {len(L)} fils pliés à 3 fois leur diamètre au moins {mauvais or ''}")
    for nom, (piece, tol) in BOITES.items():
        b = np.array([[x0, y0, z0, x1, y1, z1] for n, _, x0, x1, y0, y1, z0, z1 in boites() if n == nom][0], float) - [DX, 0, 0, DX, 0, 0]
        v = np.array([B[n] for n in K if n.startswith(piece)]); r = np.r_[v[:, :3].min(0), v[:, 3:].max(0)]
        if nom == "mur": r[[1, 4]] = b[[1, 4]]                                                      # its bent feet are left out of the model
        e = abs(b - r).max(); dit(e <= tol, f"modèle de chaleur, {nom} : {e:.1f} mm d’écart avec la pièce dessinée, {tol} admis")
    print("À REFAIRE  fil de sortie du récepteur : tracé pour la base du 25 décembre au matin, il touche le convertisseur de la base actuelle")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
