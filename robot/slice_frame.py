"""Slice one copy of each D60 prototype part using the installed X2D profiles.

Run slice_frame.py OUTPUT_DIR with Bambu Studio installed on macOS.
Keep G-code out of the deliverable. Only export the editable project and estimates.
"""

import csv
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

app = Path("/Applications/BambuStudio.app/Contents")
profiles = app / "Resources/profiles/BBL"
printer = "Bambu Lab X2D 0.4 nozzle"
process = "0.20mm Standard @BBL X2D"
filament = "Bambu PETG HF @BBL X2D 0.4 nozzle"
root = Path(sys.argv[1]).resolve()
projects = root / "3MF"
projects.mkdir(exist_ok=True)
options = {
    "wall_loops": "4",
    "sparse_infill_density": "20%",
    "sparse_infill_pattern": "gyroid",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
    "enable_support": "0",
    "brim_type": "no_brim",
}


def settings(kind, name):
    preset = json.loads((profiles / kind / (name + ".json")).read_text())
    if preset.get("inherits"):
        return settings(kind, preset["inherits"]) | preset
    return preset


def build(work):
    for kind, name in [
        ("machine", printer),
        ("process", process),
        ("filament", filament),
    ]:
        cfg = settings(kind, name)
        if kind == "machine":
            cfg.update(inherits="", curr_bed_type="Textured PEI Plate")
        else:
            cfg.update(
                {
                    "from": "User",
                    "name": name + " - D60",
                    "inherits": name,
                    "compatible_printers": [printer],
                }
            )
        if kind == "process":
            cfg.update(options)
        (work / (kind + ".json")).write_text(json.dumps(cfg))
    rows = []
    for src in sorted(
        (root / "STL").glob("*.stl"), key=lambda p: (p.stem != "T", p.stem)
    ):
        dest = work / src.stem
        dest.mkdir()
        cmd = [
            str(app / "MacOS/BambuStudio"),
            "--load-settings",
            f"{work}/machine.json;{work}/process.json",
            "--load-filaments",
            str(work / "filament.json"),
            "--orient",
            "0",
            "--arrange",
            "1",
            "--slice",
            "0",
            "--debug",
            "2",
            "--export-3mf",
            "part.3mf",
            "--outputdir",
            str(dest),
            str(src),
        ]
        run = subprocess.run(cmd, capture_output=True, text=True, cwd=dest, check=False)
        if run.returncode or not (dest / "part.3mf").is_file():
            raise RuntimeError((run.returncode, (run.stdout + run.stderr)[-2300:]))
        with zipfile.ZipFile(dest / "part.3mf") as f:
            cfg = json.loads(f.read("Metadata/project_settings.config"))
            info = f.read("Metadata/slice_info.config").decode()
            gcode = f.read("Metadata/plate_1.gcode").decode()
            for k, v in options.items():
                assert str(cfg[k]) == v, (k, cfg[k], v)
            assert "PETG HF" in str(cfg["filament_settings_id"])
            assert "X2D" in cfg["printer_settings_id"]
            assert "G1 " in gcode and "; FEATURE: Support" not in gcode
            weight = float(re.search('key="weight" value="([.0-9]+)"', info)[1])
            duration = int(re.search('key="prediction" value="([0-9]+)"', info)[1])
            print(
                src.stem,
                weight,
                duration,
                cfg["printer_settings_id"],
                cfg["filament_settings_id"],
            )
            rows.append((src.stem, weight, duration))
            with zipfile.ZipFile(
                projects / (src.stem + ".3mf"), "w", zipfile.ZIP_DEFLATED
            ) as z:
                for name in f.namelist():
                    if name.startswith(
                        ("Metadata/plate_1.gcode", "Metadata/slice_info.config")
                    ):
                        continue
                    data = f.read(name)
                    if name == "Metadata/project_settings.config":
                        cfg["print_settings_id"] = process
                        cfg["filament_settings_id"] = [filament]
                        cfg["different_settings_to_system"][0] = ";".join(
                            sorted(options)
                        )
                        assert cfg["curr_bed_type"] == "Textured PEI Plate"
                        data = json.dumps(cfg, indent=2).encode()
                    if name.endswith(".rels") and b".gcode" in data:
                        from xml.etree import ElementTree as ET

                        tree = ET.fromstring(data)
                        for node in list(tree):
                            if ".gcode" in node.attrib.get("Target", ""):
                                tree.remove(node)
                        data = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
                    z.writestr(name, data)
    with (root / "Tranchage.csv").open("w", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Code", "Masse plateau g", "Durée plateau s"])
        writer.writerows(rows)


with tempfile.TemporaryDirectory(dir=root) as tmp:
    build(Path(tmp))
