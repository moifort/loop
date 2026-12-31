# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "manifold3d", "trimesh", "scipy", "pyamg"]
# ///
"""Do the charging station and its receiver fit Nano? Contacts, arrival, removal, wire bends, and the boxes of the heat model.

uv run --no-project 3d-builds/recharge/source/place.py                              fails on a contact, a tight bend or a wrong box
uv run --no-project 3d-builds/recharge/source/place.py --maj BUILT.json BASE.pkl    takes new solids: the CAD command's --built file, and Nano's base as {name: (vertices, faces)}
uv run --no-project 3d-builds/recharge/source/place.py --maj-station BUILT.json     same for the station alone, when neither Nano nor its receiver moved
uv run --no-project 3d-builds/recharge/source/place.py --maj-encastree BUILT.json   same for the recessed version, whose project comes from variante.py

solides.npz holds both sets of meshes, in Nano's own axes (mm, front +X, left +Y, floor Z 0). encastree.npz holds only the parts that the recessed version replaces.
"""
import base64
import hashlib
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

ENCASTREE, REMPLACE = HERE.parent / "station/encastree.npz", HERE.parent / "station/encastree"
SOLIDES, PROJET, EMPREINTE = HERE.parent / "station/solides.npz", HERE.parent / "station/project", HERE.parent / "station/base.json"
NANO_S = HERE.parents[2] / "archives/prototype-20261225/neuf/project"                                    # latest Nano, on one computer only
STATION = ["plaque", "semelle", "bobine_emettrice", "cable_plaque", "repere", "boitier_fond", "boitier_capot", "circuit_emetteur", "carte_coupure", "pieds", "fils_boitier", "vis_station", "alimentation"]
RECEPTEUR = ["bac_recepteur", "bobine_receptrice", "support_recepteur", "circuit_recepteur", "cables_recepteur", "carte_protection", "thermostat", "passe_fil", "vis_recepteur"]
NANO_PERCE = {"plancher": "chassis", "lest": "lest", "berceau": "berceau_batterie", "nano_sangles": "sangles"}      # parts of Nano redrawn by the station: three get holes, one strap goes over the support
FILETS = {("vis_recepteur", "chassis"), ("boitier_capot", "vis_station")}      # threads cut or formed by the screw
# box of the heat model -> solid it stands for, and the largest difference accepted, mm
ROUES, NANO, CAMERA = (202, 298, 121), 135, (1140, 1280 / 2 / np.tan(np.radians(43)))              # wheels: |X| from, to, |Y|. Half width of Nano, shell on. Gemini 335: height, pixels per radian at 1280 px
BOITES = {"batterie": ("batterie", 6.1), "barre": ("barre_acier", 1), "recepteur": ("circuit_recepteur", 1), "lest": ("lest", 2), "convertisseur": ("convertisseur_5v", 1), "relais": ("relais", 1), "calculateur": ("calculateur", 1)}   # battery: its lugs stick out 6 mm


def empreinte(noms):
    """hash of every file of the latest Nano that draws its base, so that the receiver is never checked against an old one"""
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in sorted(NANO_S.glob("*.txt")) if f.name == "main.asm.txt" or (f.name.endswith((".part.txt", ".stl.txt", ".step.txt")) and any(f.name.startswith(n) for n in noms))}


def lit(built, noms):
    import trimesh
    d, out = json.loads(Path(built).read_text()), {}
    for b in d["bodies"]:
        n = b["id"].split("#")[-1]
        if n not in noms: continue
        s = d["shapes"][b["shape"]]; v = np.frombuffer(base64.b64decode(s["positions"]), np.float32).reshape(-1, 3).astype(float)
        M = np.array(b["matrix"]).reshape(4, 4); M = M if abs(M[3, :3]).sum() == 0 else M.T
        t = trimesh.Trimesh(v @ M[:3, :3].T + M[:3, 3] - [DX, 0, 0], np.frombuffer(base64.b64decode(s["indices"]), np.uint32).reshape(-1, 3)); t.merge_vertices(digits_vertex=4)
        out[NANO_PERCE.get(n, n)] = (t.vertices, t.faces)
    return out


def garde(chemin, out):
    np.savez_compressed(chemin, **{f"{n}|{k}": a.astype(t) for n, vf in out.items() for k, a, t in zip("vf", vf, (np.float32, np.uint32))}); print(len(out), "solides,", chemin.stat().st_size // 1000, "ko")


def maj(built, base):
    out = lit(built, STATION + RECEPTEUR + list(NANO_PERCE))
    for n, (v, f) in pickle.load(open(base, "rb")).items():
        v = np.asarray(v)
        if n in out or v[:, 2].min() > 168 or n.startswith("roue_"): continue                     # wheels: checked by their inner edge below
        out[n] = (v, np.asarray(f))
    EMPREINTE.write_text(json.dumps(empreinte(set(out) - set(STATION + RECEPTEUR) | {"equerre_pied", "essieu_roue", "palier_roue"}), indent=0) + "\n")
    garde(SOLIDES, out)


def solides(chemin):
    z = np.load(chemin); return {k[:-2]: m3.Manifold(m3.Mesh(z[k], z[k[:-2] + "|f"])) for k in z.files if k.endswith("|v")}


def main():
    if "--maj" in sys.argv: i = sys.argv.index("--maj"); maj(*sys.argv[i + 1:i + 3])
    if "--maj-station" in sys.argv: z = np.load(SOLIDES); garde(SOLIDES, {k[:-2]: (z[k], z[k[:-2] + "|f"]) for k in z.files if k.endswith("|v")} | lit(sys.argv[sys.argv.index("--maj-station") + 1], STATION))
    if "--maj-encastree" in sys.argv: garde(ENCASTREE, lit(sys.argv[sys.argv.index("--maj-encastree") + 1], [f.name.split(".")[0] for f in REMPLACE.glob("*.part.txt")]))
    K = solides(SOLIDES); ok = controle(K)
    print("\nBobine encastrée dans le plancher"); ok &= controle({**K, **solides(ENCASTREE)}, True)
    return not ok


def controle(K, encastre=False):
    RECEPTEUR = globals()["RECEPTEUR"] + ["ecran"] * encastre; base = {n: k for n, k in K.items() if n not in STATION + RECEPTEUR}; ok = True

    def dit(bon, texte): nonlocal ok; ok &= bool(bon); print("OK    " if bon else "ÉCHEC ", texte)
    B = {n: np.array(k.bounding_box()) for n, k in K.items()}
    pres = lambda a, b, e=0: (a[:3] <= b[3:] + e).all() and (b[:3] <= a[3:] + e).all()
    if NANO_S.exists(): lu, vu = json.loads(EMPREINTE.read_text()), empreinte(set(base) | {"equerre_pied", "essieu_roue", "palier_roue"}); T = sorted(k for k in set(lu) | set(vu) if lu.get(k) != vu.get(k)); dit(not T, f"socle comparé au dernier « Nano S », {len(lu)} fichiers {T or ''}")
    else: print("NON VU  le dernier « Nano S » n’est pas sur cet ordinateur : socle du 27 décembre")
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
    r = ROUES[0] - max(abs(B["cable_plaque"][[0, 3]])); dit(r >= 30, f"{r:.0f} mm entre les roues et le câble, 30 visés")
    r = B["boitier_capot"][1] - NANO; dit(r >= 29.9, f"{r:.0f} mm entre Nano garé, sa coque comprise, et le boîtier, 30 visés")
    v = (K["cable_plaque"] ^ m3.Manifold.cube([900, 88, 90]).translate([-450, 76, -1])).bounding_box(); dit(v[3] - v[0] <= 9.5, f"câble droit de la plaque au boîtier, {v[3] - v[0]:.1f} mm de large, 9,5 au plus")
    c, a = B["boitier_capot"], B["alimentation"]; bloc = (K["alimentation"] ^ m3.Manifold.cube([125, 60, 90]).translate([-DX - 116, 275, -1])).bounding_box(); dit(c[5] <= 40.1 and c[0] < bloc[0] and bloc[5] < c[5], f"un seul boîtier de {c[3] - c[0]:.0f} × {c[4] - c[1]:.0f} × {c[5]:.0f} mm, bloc d’alimentation dedans, fermé")
    px = [CAMERA[1] * 12 / np.hypot(CAMERA[0], d) * CAMERA[0] / np.hypot(CAMERA[0], d) for d in (400, 1000)]; dit(px[1] >= 3, f"repère : une case fait {px[0]:.1f} pixels à 0,4 m et {px[1]:.1f} à 1 m, 3 visés, image de 1280 pixels")
    def sort(pieces, contre, chemin):
        return sorted({(n, *c, m) for n in pieces for c in chemin for s in [K[n].translate([0, *c])] for b in [np.array(s.bounding_box())] for m in contre if pres(b, B[m]) and (s ^ K[m]).volume() > .05})
    T = sort(("support_recepteur", "circuit_recepteur", "carte_protection"), [n for n in base if n not in ("sangles", "faisceau_charge")], [(0, h) for h in range(2, 45, 6)] + [(y, 44) for y in range(0, 171, 10)]); dit(not T, f"support et cartes sortent, S replié : 44 mm vers le haut, puis par la gauche, sangle de la barre ouverte et fils de charge débranchés {T or ''}")
    T = sort(("batterie",), [n for n in RECEPTEUR if n != "thermostat"], [(0, h) for h in range(2, 100, 6)]); dit(not T, f"la batterie sort sans toucher au récepteur, thermostat débranché {T or ''}")
    g = min(k.bounding_box()[2] for n, k in base.items() if n in ("s3_2", "s1_4", "bras", "moteur_j3")) - max(B[n][5] for n in RECEPTEUR); dit(g >= 30, f"{g:.0f} mm entre le récepteur et le S replié, 30 visés")
    g = B["circuit_recepteur"][0] - B["batterie"][3]; dit(g >= 7, f"{g:.1f} mm entre le circuit et la batterie, 7 visés")
    g = K["thermostat"].min_gap(K["batterie"], 5); dit(g <= .2, f"le thermostat touche la batterie, à {g:.2f} mm près")
    g = min(K["cables_recepteur"].min_gap(K[n], 20) for n in ("berceau_batterie", "barre_acier", "lest", "chassis", "batterie")); dit(g >= 1.5, f"{g:.1f} mm entre les fils et les tôles, la barre et la batterie, 1,5 visé")
    clips = [(K["support_recepteur"] ^ m3.Manifold.cube([15, 20, 1]).translate([72, y, 94])).bounding_box() for y in (-15, 5)]; g = clips[1][1] - clips[0][4]; dit(g >= 16, f"{g:.1f} mm pour le doigt entre les clips des deux cartes, 16 visés")
    for f in ("cable_plaque", "fils_boitier", "cables_recepteur", "thermostat"):
        L = re.findall(r"(\w+) = tube\(.*d: ([\d.]+) mm, bend: ([\d.]+) mm\)", ((REMPLACE if encastre and (REMPLACE / f"{f}.part.txt").exists() else PROJET) / f"{f}.part.txt").read_text()); mauvais = [n for n, d, r in L if float(r) < 3 * float(d) - 1e-9]
        dit(L and not mauvais, f"{f} : {len(L)} fils pliés à 3 fois leur diamètre au moins {mauvais or ''}")
    for nom, (piece, tol) in BOITES.items():
        b = np.array([[x0, y0, z0, x1, y1, z1] for n, _, x0, x1, y0, y1, z0, z1 in boites(encastre=encastre) if n == nom][0], float) - [DX, 0, 0, DX, 0, 0]
        r = B[piece].copy()
        e = abs(b - r).max(); dit(e <= tol, f"modèle de chaleur, {nom} : {e:.1f} mm d’écart avec la pièce dessinée, {tol} admis")
    if encastre:
        g = K["bobine_receptrice"].min_gap(K["ecran"], 5) + K["ecran"].min_gap(K["lest"], 5) + K["bac_recepteur"].min_gap(K["bobine_receptrice"], 5) - .5; dit(abs(g) <= .1, f"bobine serrée entre la peau, la feuille d’aluminium et le lest, {abs(g):.2f} mm de jeu")      # .5: the coil's resin, part of its 5.5 mm but not drawn
        g = K["bobine_receptrice"].min_gap(K["chassis"], 20); dit(g >= 6, f"{g:.1f} mm entre la bobine et le bord de la fenêtre, 6 visés")
        g = 28 - B["bac_recepteur"][2]; dit(g <= 3.05, f"{g:.1f} mm de bosse sous le plancher, 3 au plus")
    print("À RELEVER  implantation du circuit TE03 et place des cosses de la batterie : aucune fiche ne les donne. À vérifier sur les pièces reçues")
    return ok


if __name__ == "__main__":
    sys.exit(main())
