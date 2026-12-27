"""Energy of one day: what Nano spends, what the pad gives back. Watts at the battery, [low, likely, high].

Battery and charge rule of 26 December 2026: Rebelcell 12V30 AV, station stopped at 12.3 V and 2 A. The spending comes from the component budget
of the base study of 25 December (datasheets and published measurements, arm currents estimated from the 16 simulated gestures). Nothing was measured on Nano.
"""
AH, PACK = 29.9, 323.                    # 3 Li-ion cells in series, 10.8 V nominal
HAUT, BAS = .90, .15                     # 12.3 V and 10.8 V at rest, on the curve of nano_s/config.py, itself estimated
V_CHARGE = 11.6                          # V, mean pack voltage while charging from 15 to 90 %
MENAGE = (16.3, 29.3, 58.0)              # W, housework
VEILLE = dict(allume=14.6, nuit=3.5, eteint=.3)   # on the pad: everything on, arm held / motors cut, computer idle / computer off too
ETA_MODULE = (.73, .80, .86)             # pad to battery at 23 W. The maker gives 91 % at 200 W and 54 V; at 12 V its diodes alone cost 8 %
ETA_SECTEUR = .88                        # 230 V to 48 V supply at light load


def pertes(amperes, k):
    """W given to the battery, W lost in the charging module. k = 0 pessimistic, 1 likely, 2 optimistic"""
    p = amperes * V_CHARGE; return p, p / ETA_MODULE[k] - p


def duree(amperes, de=BAS, a=HAUT, conso=VEILLE["nuit"]):
    """h, without the slow end of the charge"""
    return AH * (a - de) / (amperes - conso / V_CHARGE)


def autonomie(conso, de=HAUT, a=BAS):
    return PACK * (de - a) / conso


def journee(conso, amperes, fenetre=12., pause=.5):
    """24 h by minutes: work and short breaks on the pad during `fenetre` hours, then the night. Breaks as short as the pack allows. Charge as a share of the pack."""
    net, use, utile = (amperes - VEILLE["nuit"] / V_CHARGE) / AH, conso / PACK, HAUT - BAS
    travail = min(fenetre, (utile + net * fenetre) / (use + net)); n = max(1, round((fenetre - travail) / pause))
    e, out = HAUT, []; bloc = travail / (n + 1); cycle = bloc + (fenetre - travail) / n             # the day starts and ends with work
    for i in range(24 * 60):
        h = i / 60; actif = h < fenetre and (h % cycle) < bloc
        e = max(0, e - use / 60) if actif else min(HAUT, e + net / 60); out.append((h, e, actif))
    return travail, n, out


if __name__ == "__main__":
    print("ménage W", MENAGE, "| d'une traite h", [round(autonomie(x), 1) for x in MENAGE])
    for a in (2, 3):
        print(a, "A : 15 à 90 %%, moteurs coupés %.1f h, éteint %.1f h, allumé %.1f h" % tuple(duree(a, conso=VEILLE[v]) for v in ("nuit", "eteint", "allume")),
              "| en 10 h, +%.0f %%" % (100 * 10 / duree(a) * (HAUT - BAS)), "| sur 12 h de journée", [round(journee(x, a)[0], 1) for x in MENAGE], "h de travail | pertes W", [round(pertes(a, k)[1], 1) for k in range(3)])
    print("réserve à 15 %% : %.0f h moteurs coupés, %.1f h allumé" % (PACK * BAS / VEILLE["nuit"], PACK * BAS / VEILLE["allume"]))
