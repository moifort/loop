# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "scipy", "pyamg", "matplotlib"]
# ///
"""Charging study of Nano: coils next to the metal base, heat on the pad, energy over a day.

uv run --no-project 3d-builds/recharge/source/etude.py            fails when a target is missed or a published value moves
uv run --no-project 3d-builds/recharge/source/etude.py --write    accepts the new values and redraws the figures
"""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import energie as en  # noqa: E402
from bobines import Bobines, decalage, verifie  # noqa: E402
from chaleur import Nano  # noqa: E402

REF = HERE.parent / "resultats.json"
PIECES = {"piece_5c": (10.6, 1.67, 6e6, 100), "piece_1e": (11.6, 2.33, 5e6, 1), "feuille_alu": (30, .03, 3.5e7, 1)}
PLEIN = 4 * 29.2                          # W, the module at full current on this pack: bound when it does not lower its coil current
BLOC = 60 * .85                           # W, the same module behind the 60 W supply of the station
ALLUME = dict(calculateur=3., carte_mere=3.7, petites_cartes=5.7)


def watts(b, amperes, k=1, allume=False, bride=True):
    """Heat of each part. Coil and plate from the field model, the rest of the module loss split between its two boards."""
    p, total = en.pertes(amperes, k); m = b.marche(p if bride else PLEIN)
    cartes = max(0., total - m["cu1"] - m["cu2"] - m["alu"]) / 2
    w = dict(bobine_sol=m["cu1"], bobine=m["cu2"], plancher=m["alu"], recepteur=cartes, batterie=.05 + .07 * (p / 25.6) ** 2)
    return {**w, **(ALLUME if allume else {})}, cartes


def coupure(w, seuil=60.):
    """Hottest a 6 cm foil gets before one of the seven sensors under the cover reaches `seuil`, wherever it lies on the pad, room at 20 °C.
    The foil is given the heat it takes at the centre of the coil. Worst orientation of the six sensors, 40 mm from the centre."""
    pire = 0.
    for x in (0, 30, 55):
        c = Nano({"piece": w}, 0., piece=(x + .01, .886 * 30, .5)).permanent(); feuille = c.lire()["piece"][0]
        lu = lambda a, b: c.T[c.id[tuple(np.searchsorted(g, v) - 1 for g, v in ((c.x, a), (c.y, b), (c.z, 7.5)))]]
        sonde = min(max([lu(.5, .5)] + [lu(40 * np.cos(d + k * np.pi / 3) + .3, 40 * np.sin(d + k * np.pi / 3) + .3) for k in range(6)]) for d in (0, np.pi / 6))
        pire = max(pire, 20 + feuille * (seuil - 20) / sonde)
    return pire


def boitier(cartes, bloc, piece):
    """Air in the two halves of the single box, °C: boards, sealed supply. Skin: 8 W/m2K inside and outside, floor left out.
    Boards: slots on three sides, 60 of them. Supply: chimney from the slots under it to the grille above. The two halves exchange heat through the partition and the supply's end."""
    from scipy.optimize import fsolve
    g = 9.81 / 300; rho = 1.2 * 1005; fente = 2.6e-3 * 20.2e-3
    a1, a2 = .163 * .111 + (.163 + 2 * .111) * .037, .163 * .061 + (.163 + 2 * .061) * .037
    bas, haut = 4 * 43e-3 * 3e-3, 19 * 48e-3 * 2.6e-3; s = bas * haut / np.hypot(bas, haut)
    air1 = lambda d: 4 * a1 + rho * .2 * 60 * fente * np.sqrt(g * max(d, .1) * 20.2e-3); air2 = lambda d: 4 * a2 + rho * .6 * s * np.sqrt(2 * g * max(d, .1) * .032)
    x = fsolve(lambda d: (cartes - air1(d[0]) * d[0] + .025 * (d[1] - d[0]), bloc - air2(d[1]) * d[1] - .025 * (d[1] - d[0])), (12., 20.))
    return piece + x[0], piece + x[1]


def fil(b, p, metres=.6, tours=11, ecart=3.3, diametre=3.):
    """The coil's two wires, lengthened to reach the box: inductance added, % of the coil's own, and heat, W"""
    ajout = 4e-7 * metres * (np.log(2 * ecart / diametre) + .25); r = 1.72e-8 * 1.12 * 1.4 / (np.pi * (diametre * 5e-4) ** 2 * .45) * 2 * metres
    return 100 * ajout / (b.L[0, 0] * tours ** 2), r * (b.marche(p)["ni"] / tours) ** 2


def etude():
    R, b = {}, Bobines()
    m = b.marche(en.pertes(1, 1)[0]); ni = m["ni"]
    R["bobines"] = dict(
        controle_maxwell=100 * verifie(), couplage=b.k, couplage_sans_metal=Bobines(socle_metal=False).k,
        couplage_sans_ferrite=Bobines(ferrite=1e-3).k, plancher_W=m["alu"], cuivre_W=m["cu1"] + m["cu2"],
        plancher_sans_ferrite_W=Bobines(ferrite=1e-3).marche(en.pertes(1, 1)[0])["alu"],
        couplage_ecart_25=Bobines(ecart=25).k, reste_a_15mm=decalage(15)[1],
        champ_bord_uT=1e6 * b.B(ni, -1j * ni, 135, 14), champ_bord_plein_uT=1e6 * b.B(ni, -1j * ni, 135, 14) * np.sqrt(PLEIN / en.pertes(1, 1)[0]))
    objets = {}
    for n, p in PIECES.items():
        c = Bobines(piece=p); objets[n] = (c.marche(en.pertes(1, 1)[0])["piece"], c.marche(PLEIN)["piece"])
        R["bobines"][n + "_W"], R["bobines"][n + "_plein_W"] = objets[n]
    CAS = {
        "nuit_normale": (dict(amperes=1), dict(ambiante=20.)),
        "canicule": (dict(amperes=1), dict(ambiante=35.)),
        "charge_2A": (dict(amperes=2), dict(ambiante=20.)),
        "pire_cas": (dict(amperes=1, k=0, allume=True, bride=False), dict(ambiante=35., housse=True, film=.7, sol="tapis")),
    }
    vues = {}
    for n, (a, o) in CAS.items():
        w, sol = watts(b, **a); c = Nano(w, **o).permanent(); assert abs(c.bilan) < 1e-4, n; t = c.lire(); vues[n] = c
        R[n] = dict(chaleur_robot_W=sum(v for k, v in w.items() if k != "bobine_sol"), circuit_mural_W=sol,
                    dessus_plaque=t["dessus_plaque"][0], bobine=t["bobine"][0], plancher=t["plancher"][0], lest=t["lest"][1],
                    batterie=t["batterie"][0], recepteur=t["recepteur"][0])
    f = fil(b, en.pertes(1, 1)[0]); R["boitier"] = dict(fil_inductance_pct=f[0], fil_chaleur_W=f[1], **{f"{q}_{n}": v for n, k, T in (("nuit_normale", 1, 20), ("canicule", 1, 35), ("pire_cas", 0, 35)) for p, total in (en.pertes(1, k),)
                                                                                                        for q, v in zip(("cartes", "bloc"), boitier(R[n]["circuit_mural_W"], (p + total) * (1 / en.ETA_SECTEUR - 1), T))})
    for n, p in PIECES.items():
        for i, s in enumerate(("", "_plein")):
            c = Nano({"piece": objets[n][i]}, 20., piece=(0, .886 * p[0], max(p[1], .5))).permanent(); R["bobines"][f"{n}{s}_C"] = c.lire()["piece"][0]
    p = PIECES["feuille_alu"]; R["bobines"]["feuille_alu_bloc_60W_C"] = Nano({"piece": Bobines(piece=p).marche(BLOC)["piece"]}, 20., piece=(0, .886 * p[0], max(p[1], .5))).permanent().lire()["piece"][0]
    R["bobines"]["feuille_alu_a_la_coupure_C"] = coupure(objets["feuille_alu"][0])
    fin = Nano(watts(b, 1)[0], 20., fin=.5).permanent().lire(); R["controle_maille_C"] = max(abs(fin[k][0] - vues["nuit_normale"].lire()[k][0]) for k in ("batterie", "plancher", "bobine", "recepteur"))
    montee = Nano(watts(b, 1)[0], 20., fin=1.5).montee(12, 1200)
    r = [q["recepteur"][0] - 20 for _, q in montee]; R["montee"] = dict(recepteur_95pct_h=next(h for (h, _), v in zip(montee, r) if v > .95 * r[-1]), batterie_12h=montee[-1][1]["batterie"][0])
    e = R["energie"] = {}
    for n, c in en.MENAGE.items():
        for i, s in enumerate(("bas", "probable", "haut")):
            e[f"{n}_{s}_traite_h"] = en.autonomie(c[i]); e[f"{n}_{s}_sur12h_1A_h"] = en.journee(c[i], 1)[0]; e[f"{n}_{s}_sur12h_2A_h"] = en.journee(c[i], 2)[0]
    for a in (1, 2): e[f"recharge_{a}A_h"] = en.duree(a, en.BAS); e[f"recharge_{a}A_allume_h"] = en.duree(a, en.BAS, conso=en.VEILLE["allume"])
    e["veille_jours"] = en.PACK * en.BAS / en.VEILLE["endormi"] / 24; e["prise_nuit_Wh"] = en.PACK * (en.HAUT - en.BAS) / en.ETA_PACK / en.ETA_MODULE[1] / en.ETA_SECTEUR
    return R, vues


CIBLES = [
    ("Couplage des bobines sous le plancher", ("bobines", "couplage"), ">=", .4), ("Chaleur dans le plancher, W", ("bobines", "plancher_W"), "<=", .5),
    ("Champ au bord de Nano, µT", ("bobines", "champ_bord_plein_uT"), "<=", 27), ("Batterie, nuit normale, °C", ("nuit_normale", "batterie"), "<=", 25),
    ("Batterie, pire cas, °C", ("pire_cas", "batterie"), "<=", 45), ("Dessus de la plaque, pire cas, °C", ("pire_cas", "dessus_plaque"), "<=", 48),
    ("Circuit de Nano, nuit normale, °C", ("nuit_normale", "recepteur"), "<=", 55), ("Recharge à 1 A, h", ("energie", "recharge_1A_h"), "<=", 12),
    ("Boîtier, air des cartes, pire cas, °C", ("boitier", "cartes_pire_cas"), "<=", 55), ("Boîtier, air du bloc, pire cas, °C", ("boitier", "bloc_pire_cas"), "<=", 66),
    ("Inductance ajoutée par 60 cm de fil, %", ("boitier", "fil_inductance_pct"), "<=", 3),
    ("Papier aluminium quand les sondes coupent, °C", ("bobines", "feuille_alu_a_la_coupure_C"), "<=", 85),
    ("Écart avec la formule de Maxwell, %", ("bobines", "controle_maxwell"), "<=", 3), ("Effet de la maille, °C", ("controle_maille_C",), "<=", .5),
]


def dessine(vues):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap as L
    carte = L.from_list("nano", ["#4f86c6", "#a9cbe0", "#f4d779", "#ea8a3a", "#c62f1d"])
    f, ax = plt.subplots(2, 1, figsize=(10, 5.9)); f.patch.set_facecolor("white")
    for a, (n, t) in zip(ax, (("nuit_normale", "Nuit normale · pièce à 20 °C, charge de 27 W, Nano endormi"), ("pire_cas", "Pire cas · 35 °C, housse, tapis, Nano allumé, module mal réglé"))):
        c = vues[n]; x, z, g = c.coupe(2.); p = a.pcolormesh(x, z, g.T, cmap=carte, vmin=20, vmax=65); a.set(xlim=(-270, 390), ylim=(-20, 150), aspect="equal", title=t, ylabel="mm"); f.colorbar(p, ax=a, label="°C", pad=.01)
        l = c.lire()
        for k, u, x0, z0 in (("batterie", "batterie", 60, 88), ("lest", "lest", 200, 41), ("recepteur", "circuit", -99, 100), ("dessus_plaque", "plaque", 0, 4)): a.text(x0, z0, f"{u}\n{l[k][0]:.0f} °C" if k in ("batterie", "recepteur") else f"{u} {l[k][0]:.0f} °C", color="white", ha="center", va="center", fontsize=8, bbox=dict(fc="#000000aa", ec="none", pad=1.2))
    f.tight_layout(); f.savefig(HERE.parent / "chaleur.png", dpi=110); plt.close(f)


def main():
    ecrire = "--write" in sys.argv; R, vues = etude()
    R = json.loads(json.dumps(R, default=float)); ok = True
    for nom, cle, sens, cible in CIBLES:
        v = R
        for k in cle: v = v[k]
        bon = v >= cible if sens == ">=" else v <= cible; ok &= bon; print("OK    " if bon else "ÉCHEC ", f"{nom:42s} {v:8.2f}  {sens} {cible}")
    plat = lambda d, p="": {k2: v2 for k, v in d.items() for k2, v2 in (plat(v, p + k + ".").items() if isinstance(v, dict) else [(p + k, v)])}
    if ecrire:
        REF.write_text(json.dumps({k: {q: round(x, 3) for q, x in v.items()} if isinstance(v, dict) else round(v, 3) for k, v in R.items()}, ensure_ascii=False, indent=1) + "\n"); dessine(vues)
    else:
        a, b = plat(R), plat(json.loads(REF.read_text()))
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b or abs(a[k] - b[k]) > max(.02, .01 * abs(b[k])): ok = False; print("ÉCART ", k, b.get(k), "->", a.get(k))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
