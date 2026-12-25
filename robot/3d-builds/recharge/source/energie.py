"""Energy of one day: what Nano spends, what the pad gives back. Watts at the battery, [low, likely, high].

The spending comes from the component budget of the base study of 25 December 2026 (datasheets and published measurements,
arm currents estimated from the 16 simulated gestures). Nothing was measured on Nano.
"""
PACK = 256.                              # Wh, 8 LiFePO4 cells, 10 Ah
HAUT, BAS = .90, .15                     # charge stops at 90 %, Nano goes home at 15 %
V_CHARGE = 26.8                          # V, mean pack voltage while charging at 1 or 2 A
ETA_PACK = .97                           # energy given back by the cells
MENAGE = dict(dessine=(22.2, 36.6, 69.0), econome=(16.3, 29.3, 58.0))   # as drawn today / with the frugal boards of the base study
VEILLE = dict(allume=14.6, endormi=.3)   # on the pad: everything on / motors, sensors and computer cut
ETA_MODULE = (.78, .85, .91)             # pad to battery at 1 A; the maker gives 91 % at 200 W only
ETA_SECTEUR = .88                        # 230 V to 48 V supply at light load


def pertes(amperes, k):
    """W lost in the charging module, k = 0 pessimistic, 1 likely, 2 optimistic. Slightly better at 2 A."""
    p = amperes * V_CHARGE; eta = min(ETA_MODULE[k] + (.02 if amperes > 1.5 else 0), .92); return p, p / eta - p


def duree(amperes, de=0., a=HAUT, conso=VEILLE["endormi"]):
    return PACK * (a - de) / ETA_PACK / (amperes * V_CHARGE - conso)


def autonomie(conso, de=HAUT, a=BAS):
    return PACK * (de - a) / conso


def journee(conso, amperes, fenetre=12., pause=.5):
    """24 h by minutes: work and short breaks on the pad during `fenetre` hours, then the night. Breaks as short as the pack allows."""
    net = (amperes * V_CHARGE - VEILLE["endormi"]) * ETA_PACK; utile = PACK * (HAUT - BAS)
    travail = min(fenetre, (utile + net * fenetre) / (conso + net)); n = max(1, round((fenetre - travail) / pause))
    e, out = PACK * HAUT, []; bloc = travail / (n + 1); cycle = bloc + (fenetre - travail) / n   # the day starts and ends with work
    for i in range(24 * 60):
        h = i / 60; actif = h < fenetre and (h % cycle) < bloc
        e = max(0, e - conso / 60) if actif else min(PACK * HAUT, e + net / 60); out.append((h, e / PACK, actif))
    return travail, n, out


if __name__ == "__main__":
    for n, c in MENAGE.items():
        print(n, "ménage W", c, "| d'une traite h", [round(autonomie(x), 1) for x in c], "| sur 12 h, 1 A", [round(journee(x, 1)[0], 1) for x in c], "2 A", [round(journee(x, 2)[0], 1) for x in c])
    for a in (1, 2):
        print(a, "A : 15 à 90 %% %.1f h, 0 à 90 %% %.1f h, allumé %.1f h" % (duree(a, BAS), duree(a), duree(a, BAS, conso=VEILLE["allume"])), "pertes", [round(pertes(a, k)[1], 1) for k in range(3)])
    print("réserve à 15 %% : %.1f jours en veille, %.1f h allumé" % (PACK * BAS / VEILLE["endormi"] / 24, PACK * BAS / VEILLE["allume"]))
    prise = PACK * (HAUT - BAS) / ETA_PACK / ETA_MODULE[1] / ETA_SECTEUR; print("à la prise %.0f Wh par nuit complète, %.0f kWh par an" % (prise, prise * .365))
