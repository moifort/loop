"""Run every Nano check from one place and report what still holds.

python3 banc/controles.py                 every check, one heavy computation at a time
python3 banc/controles.py --rapide        only the checks that take a few seconds
python3 banc/controles.py --famille prise --seul a06,motion
python3 banc/controles.py --liste

Nothing here rewrites a reference: each script compares its fresh result with the published one.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / ".rapport"
UV = ["uv", "run", "--no-project"]
CAD = ["uv", "run", "--no-project", "--python", "3.13", "--with", "numpy", "--with", "scipy", "--with", "shapely",
       "--with", "trimesh"]
MESH = [*CAD, "--with", "scikit-image", "--with", "numba", "--with", "mapbox-earcut", "--with", "manifold3d", "python"]
SOLID = [*CAD, "--with", "cadquery==2.7.0", "--with", "networkx", "--with", "rtree", "python"]
FAMILIES = {
    "equilibre": "Équilibre et couples", "mouvement": "Mouvement et moteurs", "prise": "Prise et contact",
    "ia": "Perception et IA", "geometrie": "Géométrie et encombrement", "pages": "Pages du site",
}
# id, family, kind, question answered, command. {poses} is the shared pose extraction.
CHECKS = [
    ("banc", "equilibre", "calcul", "Le banc retrouve-t-il les marges et les couples du simulateur ?", [*UV, "banc/test_banc.py"]),
    ("curseurs", "equilibre", "calcul", "Les curseurs de la page donnent-ils les mêmes résultats que le banc ?", ["node", "banc/test_calcul.cjs"]),
    ("feetech", "equilibre", "calcul", "L'étude des moteurs correspond-elle toujours au simulateur ?", ["node", "feetech/check.cjs"]),
    ("sante", "equilibre", "calcul", "La dernière version de Nano s'éloigne-t-elle de ses exigences ?", [*UV, "banc/sante.py"]),
    ("moteurs", "mouvement", "simulation", "Le résultat tient-il avec un pas de calcul divisé par deux ?", [*UV, "mujoco/check_forward.py", "{poses}"]),
    ("salon", "mouvement", "simulation", "Le trajet cuisine-salon donne-t-il toujours le même résultat ?", [*UV, "mujoco/salon.py"]),
    ("effort", "prise", "simulation", "Peut-on estimer l'effort avec le courant des moteurs ?", [*UV, "mujoco/effort.py", "--poses", "{poses}"]),
    ("control", "prise", "simulation", "La pince sait-elle qu'elle tient, et l'appui sur la vitre reste-t-il régulier ?", [*UV, "mujoco/control.py", "--poses", "{poses}"]),
    ("domestic", "prise", "simulation", "Nano prend-il huit objets du quotidien ?", [*UV, "mujoco/domestic.py", "--poses", "{poses}"]),
    ("grip_trials", "prise", "simulation", "Les réglages de prise tiennent-ils hors des cas choisis ?", [*UV, "mujoco/grip_trials.py"]),
    ("special", "prise", "simulation", "Anses, verre et linge : que donne la prise ?", [*UV, "mujoco/special.py"]),
    ("fused", "prise", "simulation", "La caméra du haut confirme-t-elle la levée ?", [*UV, "mujoco/fused.py"]),
    ("recovery", "prise", "simulation", "Nano peut-il reposer l'objet et recommencer ?", [*UV, "mujoco/recovery.py"]),
    ("adaptive", "prise", "simulation", "Adapter le geste à l'objet aide-t-il ?", [*UV, "mujoco/adaptive.py"]),
    ("profiles", "prise", "simulation", "Quelle forme de pince porte le mieux ?", [*UV, "mujoco/profiles.py"]),
    ("motion", "prise", "simulation", "Les doigts dessinés entrent-ils sans heurter l'objet ?", [*UV, "mujoco/motion.py"]),
    ("a06", "prise", "simulation", "La pince retenue lève-t-elle et transporte-t-elle ?", [*UV, "mujoco/a06.py"]),
    ("touch", "prise", "simulation", "L'embout tactile change-t-il la prise ?", [*UV, "mujoco/test_touch.py"]),
    ("reach", "ia", "simulation", "Le bras atteint-il les 128 cibles ?", [*UV, "ai/check.py"]),
    ("drive", "ia", "simulation", "Le socle réussit-il les 48 trajets ?", [*UV, "ai/check_drive.py"]),
    ("rollers", "ia", "simulation", "Les roues à galets passent-elles tapis et seuils ?", [*UV, "ai/check_rollers.py"]),
    ("vision", "ia", "simulation", "La caméra suffit-elle à trouver la cible ?", [*UV, "ai/check_vision.py"]),
    ("perception", "ia", "simulation", "Nano évite-t-il un obstacle imprévu ?", ["node", "ai/test_perception.cjs"]),
    ("home", "ia", "simulation", "Traverse-t-il l'appartement et s'arrête-t-il au bord d'une marche ?", ["node", "ai/test_home.cjs"]),
    ("memory", "ia", "simulation", "La carte fait-elle gagner du temps ?", ["node", "ai/test_memory.cjs"]),
    ("fusion", "ia", "simulation", "La carte 3D montre-t-elle ce qui gêne le passage ?", ["node", "ai/test_fusion.cjs"]),
    ("discovery", "ia", "simulation", "Nano explore-t-il sans carte de départ ?", ["node", "ai/test_fusion.cjs", "--discovery"]),
    ("pieces", "geometrie", "calcul", "S1, S2 et S3 sont-elles des pièces fermées, d'un seul tenant ?", [*UV, "banc/pieces.py"]),
    ("cables", "geometrie", "calcul", "Les câbles gardent-ils un rayon de pliage suffisant ?", ["node", "banc/cables.cjs"]),
    ("pince_cad", "geometrie", "calcul", "La pince s'ouvre-t-elle sans se toucher ?", [*MESH, "check_gripper.py"]),
    ("pince", "geometrie", "calcul", "La nouvelle pince tient-elle les objets de 8 à 75 mm sans casser ?",
     [*MESH[:-1], "--with", "scikit-image", "--with", "pyamg", "--with", "networkx", "python", "3d-builds/pince/source/controle.py"]),
    ("recharge", "equilibre", "calcul", "La recharge sans contact tient-elle ses cibles de chaleur et de durée ?", [*UV, "3d-builds/recharge/source/etude.py"]),
    ("station", "geometrie", "calcul", "La station et son récepteur entrent-ils dans Nano sans rien toucher ?", [*UV, "3d-builds/recharge/source/place.py"]),
    ("socle_chaud", "equilibre", "calcul", "Le socle reste-t-il assez froid sans ventilateur ?", [*UV, "3d-builds/thermique-cablage/source/thermique.py"]),
    ("socle_marge", "equilibre", "calcul", "Nano garde-t-il ses marges avec l'électronique à sa vraie place ?", [*UV, "3d-builds/thermique-cablage/source/equilibre.py"]),
    ("montage", "geometrie", "calcul", "Nano se monte-t-il et se répare-t-il, pièce par pièce, du socle au bras ?", [*UV, "3d-builds/montage/source/controle.py"]),
    ("scans", "geometrie", "calcul", "Le LiDAR tient-il dans le socle aux neuf positions ?", [*SOLID, "socle/check_scans.py"]),
    ("p_simulateur", "pages", "page", "Le simulateur rejoue-t-il les seize trajets ?", ["node", "mujoco/test.cjs"]),
    *[(f"p_{k}", "pages", "page", f"La page {title} s'affiche-t-elle avec les bons chiffres ?", ["node", f"mujoco/test_{k}.cjs"])
      for k, title in [("effort", "Efforts virtuels"), ("control", "Prise et appui"), ("domestic", "Approche et objets"),
                       ("special", "Prises spéciales"), ("recovery", "Reprise automatique"), ("adaptive", "Prise par objet"),
                       ("motion", "Geste complet"), ("profiles", "Profils de pince"), ("a06", "Pince A06")]],
    ("p_reach", "pages", "page", "La page Atteindre une cible fonctionne-t-elle ?", ["node", "ai/test.cjs"]),
    ("p_vision", "pages", "page", "La page Caméra RGB-D fonctionne-t-elle ?", ["node", "ai/test_vision.cjs"]),
    ("p_drive", "pages", "page", "La page Se déplacer retrouve-t-elle MuJoCo ?", ["node", "ai/test_drive.cjs"]),
    ("p_rollers", "pages", "page", "La page Roues et contacts fonctionne-t-elle ?", ["node", "ai/test_rollers.cjs"]),
    ("p_jumeau", "pages", "page", "Le jumeau numérique et le menu de toutes les pages fonctionnent-ils ?", ["node", "jumeau/test.cjs"]),
    ("p_banc", "pages", "page", "La page du banc fonctionne-t-elle ?", ["node", "banc/test_page.cjs"]),
]
REPORT = HERE / "controles-data.js"


def previous():
    if not REPORT.exists():
        return {}
    text = REPORT.read_text(encoding="utf-8")
    return {r["id"]: r for r in json.loads(text[text.index("=") + 1:text.rindex(";")])["rows"]}


def run(check, env, poses, limit):
    key, family, kind, question, command = check
    command = [str(poses) if c == "{poses}" else c for c in command]
    start = time.monotonic()
    log = WORK / f"{key}.log"
    with log.open("w") as out:
        # Its own process group: a timeout must also stop Chrome and the worker pools.
        p = subprocess.Popen(["nice", "-n", "10", *command], cwd=ROOT, env=env, stdout=out,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            state = "ok" if p.wait(limit) == 0 else "echec"
        except subprocess.TimeoutExpired:
            state = "trop long"
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
    seconds = round(time.monotonic() - start)
    print(f"{ {'ok': 'OK    ', 'echec': 'ÉCHEC ', 'trop long': 'LONG  '}[state] }{key:14}{seconds:5} s  {question}", flush=True)
    if state != "ok":
        for line in log.read_text(errors="replace").strip().splitlines()[-4:]:
            print("      ", line[:180], flush=True)
    return dict(id=key, state=state, seconds=seconds, date=time.strftime("%Y-%m-%d"))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--famille", choices=FAMILIES)
    cli.add_argument("--seul", help="identifiants séparés par des virgules")
    cli.add_argument("--rapide", action="store_true", help="équilibre et pages, sans les simulations")
    cli.add_argument("--liste", action="store_true")
    cli.add_argument("--limite", type=int, default=1200, help="secondes par contrôle")
    args = cli.parse_args()
    chosen = [c for c in CHECKS if (not args.famille or c[1] == args.famille)
              and (not args.rapide or c[2] == "page" or c[1] == "equilibre")]
    if args.seul:
        ids = args.seul.split(",")
        if unknown := set(ids) - {c[0] for c in CHECKS}:
            cli.error("Contrôle inconnu : " + ", ".join(sorted(unknown)))
        chosen = [c for c in chosen if c[0] in ids]
    if args.liste:
        for c in chosen:
            print(f"{c[0]:14}{FAMILIES[c[1]]:28}{c[3]}")
        return 0
    if not (HERE / "node_modules").exists():
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=HERE, check=True)
    for tool in ("uv", "node"):
        if not shutil.which(tool):
            sys.exit(f"Il manque {tool}.")
    WORK.mkdir(exist_ok=True)
    env = {**os.environ, "NODE_PATH": str(HERE / "node_modules")}
    poses = WORK / f"poses-{os.getpid()}.json"
    if any("{poses}" in c[4] for c in chosen):
        subprocess.run(["node", "mujoco/poses.cjs", str(poses)], cwd=ROOT, env=env, check=True)
    try:
        # Simulations already use several cores each: one at a time. Pages are light: two at a time.
        rows = [run(c, env, poses, args.limite) for c in chosen if c[2] != "page"]
        with ThreadPoolExecutor(2) as pool:
            rows += pool.map(lambda c: run(c, env, poses, args.limite), [c for c in chosen if c[2] == "page"])
    finally:
        poses.unlink(missing_ok=True)
    # Merge with the last known state, so a partial run never hides the others.
    known = {**previous(), **{r["id"]: r for r in rows}}
    table = [dict(id=k, family=f, kind=t, question=q, command=" ".join(c).replace("{poses}", "poses.json"),
                  **{x: known.get(k, {}).get(x) for x in ("state", "seconds", "date")}) for k, f, t, q, c in CHECKS]
    REPORT.write_text("const benchChecks = " + json.dumps(dict(families=FAMILIES, rows=table), ensure_ascii=False,
                                                            indent=1) + ";\n", encoding="utf-8")
    failed = [r["id"] for r in rows if r["state"] != "ok"]
    print(f"\n{len(rows) - len(failed)} contrôles sur {len(rows)} passent." + (f" À revoir : {', '.join(failed)}" if failed else ""))
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
