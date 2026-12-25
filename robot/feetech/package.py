"""Export the engineering tables and an offline copy of the Nano site."""
import csv
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def embedded(page, tag):
    text = (ROOT / page).read_text(encoding="utf-8")
    return json.loads(text.split(f'<script id="{tag}" type="application/json">')[1].split('</script>')[0])


def table(rows):
    out = io.StringIO()
    csv.writer(out, delimiter=";", lineterminator='\n').writerows(rows)
    return out.getvalue().encode("utf-8-sig")


def decimal(number):
    return str(number).replace(".", ",")


data = embedded("nano-feetech.html", "results")
rows, groups, refs = embedded("nano-bom.html", "parts")
headers = ["Charge (g)", "Montage J1 à J3 par axe (g)", "Scénario", "Masse à vide (kg)"]
headers += [f"J{i} {label} (N·m)" for label in ["référence de calcul", "haut +10 %"] for i in range(1, 6)]
headers += ["Freinage haut +10 % (mm)", "Roue (tr/min)", "Facteur de durée J1 brut"]
results = [headers]
for v in data["variants"]:
    for c in v["cases"]:
        numbers = [v["empty"], *c["peak"], *c["stress"], c["margin"], c["wheel"], c["slowdown"]]
        results.append([v["grams"], v["extra"], c["label"], *map(decimal, numbers)])
(HERE / "resultats.csv").write_bytes(table(results))

parts = [["Repère", "Pièce", "Qté", "Référence proposée", "Réduction", "Masse unitaire (g)", "État", "Documentation"]]
for i in [*range(1, 8), 0]:
    key = f"J{i:02}" if i else "R02"
    large = 1 <= i <= 4
    name = next(r[1] for r in rows if r[0] == key)
    ratio = data["ratio"][i - 1] if 1 <= i <= 3 else 1
    parts.append([key, name, 1 if i else 4, "ST-3200-C001" if large else "ST-3215-C018",
                  f"{ratio} pour 1", 210 if large else 55, "À tester",
                  "nano-feetech.html#" + (key if 1 <= i <= 5 else "motion" if i else "speed")])
for key, part, count, model, section in [
    ("C04", "Adaptateur série", 2, "Waveshare Bus Servo Adapter (A)", "power"),
    ("J01 à J03", "Réducteurs planétaires 3:1", 3, "Module 1, 24 / 12 / 48 dents", "plan"),
    ("J01 et J02", "Référence de sortie", 2, "Capteur à définir", "software"),
    ("J01 à J04", "Paliers, retenue sous charge et supports", 1, "Lot à dimensionner", "bench"),
    ("C01", "Distribution protégée 12 V", 1, "Lot à dimensionner", "power"),
]:
    parts.append([key, part, count, model, "", "", "Étude", "nano-feetech.html#" + section])
(HERE / "bom.csv").write_bytes(table(parts))

base = [["Repère", "Pièce", "Quantité", "Unité", "Cotes", "Masse (g)", "État", "Référence", "Notes", "Source"]]
base += [[*r[:9], refs[r[9]][1] if r[9] else ""] for r in rows]
# Keep the offline checklist homepage in sync with the editable Markdown source.
checklist = ROOT / "nano-todo.html"
source = json.dumps((ROOT / "TODO.md").read_text(), ensure_ascii=False).replace("<", r"\u003c")
page, count = re.subn(r'(<script id="tasks" type="application/json">).*?(</script>)',
                      lambda m: m[1]+source+m[2], checklist.read_text())
assert count == 1
checklist.write_text(page)
files = [f"{key}/{key}-{part}.stl" for key in ("s1", "s2", "s3") for part in ("petg", "essai")]
files += [f"corps/{path.name}" for path in sorted((ROOT / "corps").glob("*.*"))]
files += [f"socle/{name}" for name in (
    "ossature.pdf", "charges.csv", "running_gear.py", "print.cjs",
    "frame.py", "draw.py", "loads.py",
)]
files += [f"jumeau/{name}" for name in (
    "chambre-mini-carte.json", "chambre-mini-data.js", "chambre-mini-scan.js", "fusion.js", "lidar.js", "nano-skin.js",
    "placement.py", "plan.js", "setup_scan.py", "test.cjs", "twin.css", "twin.js",
)]
files += [f"banc/{name}" for name in (
    "README.md", "banc.py", "test_banc.py", "calcul.js", "compacter.cjs", "test_calcul.cjs", "extraire.cjs", "poses.json.gz",
    "poses-data.js", "banc.js", "banc.css", "relecture.js", "test_page.cjs", "controles.py", "controles-data.js",
    "pieces.py", "cables.cjs", "package.json", "sante.py", "sante.js", "sante-data.js", "exigences.json", "mesures.json",
    "historique.csv", "lecons.md", "veille.py", "veille.json",
)]
files += [
         "nano-banc.html", "nano-jumeau.html", "index.html", "nano-essais-ossature.zip", "TODO.md", "nano-todo.html", "nano-bom.html", "nano-j3.html", "nano-capteurs.html", "nano-feetech.html", "nano-s.html",
         "README.md", "camera_coverage.py", "camera-coverage.csv", "sensor_details.py",
         "ai/camera-placement.csv", "ai/camera-holdout.csv",
         "camera_trials.py", "camera-trials.csv", "sensor_clearance.py", "gen_s1.py",
         "plan-3d.js", "plan-3d-data.js", "gen_plan_3d.py", "nano_corps.py", "gen_s1_plan.py", "slice_sections.py", "nano_arm.py", "nano_harness.py", "check_gripper.py",
         "gen_touch.py", "touch-data.js", "touch.js", "grip-plan.js",
         "gen_views.py", "gen_capteurs.py", "gen_blueprints.py", "nano_ribs.py",
         "nano-ai.html", "ai/README.md", "ai/reach.py", "ai/check.py", "ai/test.cjs",
         "ai/results.js", "ai/policy.json", "ai/lab.css", "ai/tips.js",
         "nano-ai-vision.html", "ai/vision.py", "ai/vision-data.js", "ai/vision.js",
         "ai/check_vision.py", "ai/test_vision.cjs",
         "nano-ai-drive.html", "ai/drive.py", "ai/check_drive.py", "ai/drive-data.js",
         "ai/drive.js", "ai/room.js", "ai/test_drive.cjs",
         "nano-ai-rollers.html", "ai/rollers.md", "ai/rollers.xml", "ai/rollers.py",
         "ai/rollers.js", "ai/rollers-data.js", "ai/check_rollers.py", "ai/test_rollers.cjs",
         "nano-ai-perception.html", "ai/perception.css", "ai/perception.js",
         "ai/perception-ui.js", "ai/test_perception.cjs",
         "nano-ai-memory.html", "ai/room-art.js", "ai/memory.js", "ai/memory-ui.js",
         "ai/memory.css", "ai/memory-data.js", "ai/test_memory.cjs",
         "nano-ai-fusion.html", "ai/fusion.css", "ai/fusion-view.js", "ai/fusion-ui.js",
         "ai/fusion-data.js", "ai/test_fusion.cjs",
         "nano-ai-discovery.html", "ai/discovery.css", "ai/discovery.js", "ai/discovery-ui.js",
         "ai/test_home.cjs", "ai/home-data.js", "socle/check_scans.py",
         "mujoco/grip_upgrade.py", "mujoco/grip_trials.py", "mujoco/grip-data.js",
         "nano-a06.html", "mujoco/a06.py", "mujoco/a06-data.js", "mujoco/a06.js", "mujoco/test_a06.cjs", "mujoco/test_touch.py",
         "nano-profiles.html", "mujoco/profiles.py", "mujoco/profiles-data.js", "mujoco/profiles.js", "mujoco/test_profiles.cjs",
         "nano-motion.html", "mujoco/motion.py", "mujoco/motion-data.js", "mujoco/motion.js", "mujoco/test_motion.cjs",
         "nano-adaptive.html", "mujoco/adaptive.py", "mujoco/adaptive-data.js", "mujoco/adaptive.js", "mujoco/test_adaptive.cjs",
         "nano-recovery.html", "mujoco/recovery.py", "mujoco/recovery-data.js", "mujoco/recovery.js", "mujoco/test_recovery.cjs",
         "mujoco/fused.py", "mujoco/fused-data.js",
         "nano-special.html", "mujoco/special.py", "mujoco/special-data.js", "mujoco/special.js", "mujoco/test_special.cjs",
         "nano-domestic.html", "mujoco/control.css", "mujoco/domestic.py", "mujoco/domestic-data.js", "mujoco/domestic.js", "mujoco/test_domestic.cjs",
         "nano-control.html", "mujoco/control.py", "mujoco/control-data.js", "mujoco/control.js", "mujoco/test_control.cjs",
         "nano-efforts.html", "mujoco/effort.py", "mujoco/effort-data.js", "mujoco/effort.js", "mujoco/test_effort.cjs",
         "mujoco/audit.cjs", "mujoco/clearance.py", "mujoco/validation.html",
         "mujoco/nano-motors.xml", "mujoco/forward.py", "mujoco/check_forward.py", "mujoco/tracking.csv",
         "mujoco/nano.xml", "mujoco/compute.py", "mujoco/salon.py", "mujoco/poses.cjs", "mujoco/README.md", "mujoco/test.cjs",
         "feetech/fiches/ST-3200-C001.pdf", "feetech/fiches/ST-3215-C018.pdf",
         "feetech/check.cjs", "feetech/models.py", "feetech/print.cjs", "feetech/package.py",
         "feetech/README.md", "feetech/bom.csv", "feetech/resultats.csv", "feetech/output/pdf/nano-feetech.pdf"]
with ZipFile(ROOT / "nano-documentation.zip", "w", ZIP_DEFLATED, compresslevel=9) as archive:
    for name in files:
        body = (ROOT / name).read_bytes()
        if name.endswith(".html"):
            # Avoid a recursive download link in extracted copies.
            body = re.sub(rb'<a [^>]*href="nano-documentation.zip"[^>]*>[^<]+</a>', b'', body)
        archive.writestr(name, body)
    archive.writestr("nano-bom.csv", table(base))
print(len(rows), "reference items,", len(results)-1, "variant cases")
