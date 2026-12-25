# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Does the latest Nano meet its requirements, and what should be measured first?

uv run banc/sante.py                              check: fails on a new or worsened gap
uv run banc/sante.py --noter "S3 redessinée: s3+=0.05"   add a design version to the history
uv run banc/sante.py --write                      refresh the figures shown by the bench page

The other checks compare a result with the published one. This one compares it with the target.
"""
import argparse
import csv
import json
from pathlib import Path
import sys
import time

from banc import SETTINGS, defaults, load_reference, parse_variant, run

HERE = Path(__file__).resolve().parent
HISTORY = HERE / "historique.csv"
FIGURES = ["masse", "marge_arret", "marge_freinage", "j1", "j2", "j3", "j4", "j5", "charge_max"]


def figures(r):
    use = [round(100 * max(a, b)) for a, b in zip(r["use"], r["use_motion"], strict=True)]
    reach = min(x or 0 for x in (r["front"], r["side"]))
    return dict(zip(FIGURES, [round(r["empty"], 2), *(round(float(m), 1) for m in r["margins"][1:]), *use,
                              round(reach, 2)], strict=True))


def history():
    with HISTORY.open(encoding="utf-8", newline="") as f:
        return [{k: float(v) if k in FIGURES and v else v or None for k, v in row.items()}
                for row in csv.DictReader(f, delimiter=";")]


def requirements(rows):
    """Each target against its latest known value. An accepted gap may shrink, never grow."""
    out = []
    for e in json.loads((HERE / "exigences.json").read_text(encoding="utf-8")):
        if "cle" in e:
            row = next(r for r in reversed(rows) if r[e["cle"]] is not None)
            e |= dict(valeur=row[e["cle"]], date=row["date"], source=row["source"], version=row["version"])
        sign = 1 if e["sens"] == "min" else -1
        e["tenu"] = sign * (e["valeur"] - e["cible"]) >= 0
        e["pire"] = not e["tenu"] and ("accepte" not in e or sign * (e["valeur"] - e["accepte"]) < 0)
        out.append(e)
    return out


def measurements(base, ref, targets):
    """Rank what is still estimated: doable soonest first, then most able to change a verdict."""
    items = json.loads((HERE / "mesures.json").read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in targets}
    jobs = []
    for m in items:
        for sign in (1, -1) if m.get("reglages") else ():
            p = dict(base)
            for s in m["reglages"]:
                p[SETTINGS[s][0]] *= 1 + sign * m["ecart"] / 100
            jobs.append((m["id"], p))
    results = {}
    for (key, _), r in zip(jobs, run([(k, p) for k, p in jobs]), strict=True):
        results.setdefault(key, []).append(figures(r))
    for m in items:
        got, m["effets"], score = results.get(m["id"]), [], 0
        for e in (by_id[i] for i in m["exigences"]):
            if not got:
                # Outside the bench: nothing is known until it is measured, so a missed target counts fully.
                score += not e["tenu"]
                continue
            swing = round(max(abs(g[e["cle"]] - ref[e["cle"]]) for g in got), 1)
            m["effets"].append(dict(id=e["id"], ecart=swing, unite=e["unite"]))
            score += min(1, swing / max(abs(e["valeur"] - e["cible"]), .1))
        m["score"] = round(score, 2)
        if got:
            m["estime"] = round(sum(base[SETTINGS[s][0]] for s in m["reglages"]), 3)
            if m.get("mesure") is not None:
                m["erreur"] = round(100 * (m["mesure"] / m["estime"] - 1), 1)
    return sorted(items, key=lambda m: (m.get("mesure") is not None, m["etape"], -m["score"]))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--noter", metavar="VERSION", help='"Nom: réglage+=valeur", réglages de banc.py')
    cli.add_argument("--write", action="store_true", help="met à jour sante-data.js")
    args = cli.parse_args()
    base = defaults(load_reference())
    ref = figures(run([("ref", base)])[0])
    rows = history()
    published = next(r for r in reversed(rows) if r["source"] == "banc, référence")
    moved = [k for k in FIGURES if abs(published[k] - ref[k]) > 1e-9]
    if args.noter:
        try:
            name, p = parse_variant(args.noter, base)
        except ValueError as error:
            cli.error(str(error))
        reference = p == base
        source = "banc, référence" if reference else "banc : " + args.noter.rpartition(":")[2].strip()
        row = dict(date=time.strftime("%Y-%m-%d"), version=name or args.noter, source=source.replace(";", ","),
                   **figures(run([(name, p)])[0]))
        with HISTORY.open("a", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, row, delimiter=";", lineterminator="\n").writerow(row)
        rows, moved = history(), [] if reference else moved
    targets = requirements(rows)
    for e in targets:
        state = "ÉCHEC " if e["pire"] else "OK    " if e["tenu"] else "ÉCART "
        sign = "≥" if e["sens"] == "min" else "≤"
        print(f"{state}{e['nom']:46}{e['valeur']:g} {e['unite']} ({sign} {e['cible']:g})  {e['date']}")
    worse = [e["nom"] for e in targets if e["pire"]]
    known = [e for e in targets if not e["tenu"] and not e["pire"]]
    for e in targets:
        if e["tenu"] and "accepte" in e:
            print(f"À nettoyer : « {e['nom']} » est tenue, retirer accepte de exigences.json")
    print(f"\n{sum(e['tenu'] for e in targets)} exigences sur {len(targets)} tenues, {len(known)} écarts connus, "
          f"{sum(e['preuve'] == 'Mesuré' for e in targets)} mesurées.")
    if args.write:
        data = dict(date=time.strftime("%Y-%m-%d"), exigences=targets, mesures=measurements(base, ref, targets),
                    historique=rows)
        (HERE / "sante-data.js").write_text("const benchHealth = " + json.dumps(data, ensure_ascii=False, indent=1)
                                            + ";\n", encoding="utf-8")
        for m in data["mesures"][:3]:
            print("À mesurer :", m["nom"], "· attend :", m["attend"])
    if moved:
        print("Le Nano de référence a changé :", ", ".join(moved), "· noter une version avec --noter \"Nom:\"")
    if worse:
        print("Écart nouveau ou aggravé :", ", ".join(worse))
    return bool(worse or moved)


if __name__ == "__main__":
    sys.exit(main())
