"""Estimate print time and filament for S1, S2 and S3 with Bambu Studio, and write them into nano-bom.html.

uv run --python 3.13 --with numpy --with scipy --with trimesh --with shapely --with mapbox-earcut --with networkx python robot/slice_sections.py

None of the sections fits the 256 mm plate of the X2D. Each arc is cut into equal radial segments that do,
stood on end so the hollow tube runs upward without ceilings. One segment per plate, then time and mass add up.
Profile: Bambu Lab X2D, 0.4 mm nozzle, PETG HF, 0.20 mm layers, 4 walls, 10 % gyroid, no supports.
"""

import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).parent
PAGE = HERE / "nano-bom.html"
APP = Path("/Applications/BambuStudio.app/Contents")
PROFILES = APP / "Resources/profiles/BBL"
PRINTER = "Bambu Lab X2D 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X2D"
FILAMENT = "Bambu PETG HF @BBL X2D 0.4 nozzle"
OPTIONS = {
    "wall_loops": "4",
    "sparse_infill_density": "10%",
    "sparse_infill_pattern": "gyroid",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
    "enable_support": "0",
    "brim_type": "no_brim",
}
PLATE = 250  # Keep a margin on the 256 × 256 × 261 mm build volume.


def settings(kind, name):
    preset = json.loads((PROFILES / kind / (name + ".json")).read_text())
    return settings(kind, preset["inherits"]) | preset if preset.get("inherits") else preset


def profiles(work):
    for kind, name in [("machine", PRINTER), ("process", PROCESS), ("filament", FILAMENT)]:
        cfg = settings(kind, name)
        if kind == "machine":
            cfg.update(inherits="", curr_bed_type="Textured PEI Plate")
        else:
            cfg.update({"from": "User", "name": name + " - Nano", "inherits": name, "compatible_printers": [PRINTER]})
        if kind == "process":
            cfg.update(OPTIONS)
        (work / f"{kind}.json").write_text(json.dumps(cfg))


def segments(mesh):
    """Cut the arc (centred on the Y axis, in the XZ plane) into the fewest equal segments that fit the plate."""
    angles = np.arctan2(mesh.vertices[:, 2], mesh.vertices[:, 0])
    # Unwrap around the middle of the part so that arcs crossing ±180° stay continuous.
    middle = np.arctan2(np.sin(angles).sum(), np.cos(angles).sum())
    angles = (angles - middle + np.pi) % (2 * np.pi) - np.pi
    low, high = angles.min(), angles.max()
    for count in range(1, 12):
        edges = np.linspace(low, high, count + 1)
        parts = []
        for a, b in zip(edges[:-1], edges[1:]):
            part = mesh.copy()
            for angle, side in ((a, 1), (b, -1)):
                angle += middle
                # Keep the side of the plane through the Y axis that lies inside [a, b].
                normal = side * np.array([-np.sin(angle), 0, np.cos(angle)])
                part = part.slice_plane([0, 0, 0], normal, cap=True, engine="earcut")
            # Stand the segment on end: its mid radius along +X, its chord along +Z.
            mid = middle + (a + b) / 2
            part.apply_transform(trimesh.transformations.rotation_matrix(mid, [0, 1, 0]))
            part.apply_translation(-part.bounds[0])
            parts.append(part)
        if all(max(p.extents[:2]) <= PLATE and p.extents[2] <= PLATE for p in parts):
            return parts
    raise ValueError("no cut fits the plate")


def slice_part(work, path):
    out = work / path.stem
    out.mkdir()
    cmd = [str(APP / "MacOS/BambuStudio"), "--load-settings", f"{work}/machine.json;{work}/process.json",
           "--load-filaments", str(work / "filament.json"), "--orient", "0", "--arrange", "1", "--slice", "0",
           "--export-3mf", "part.3mf", "--outputdir", str(out), str(path)]
    run = subprocess.run(cmd, capture_output=True, text=True, cwd=out, check=False)
    if run.returncode or not (out / "part.3mf").is_file():
        raise RuntimeError((run.returncode, (run.stdout + run.stderr)[-2000:]))
    with zipfile.ZipFile(out / "part.3mf") as f:
        cfg = json.loads(f.read("Metadata/project_settings.config"))
        info = f.read("Metadata/slice_info.config").decode()
    for key, value in OPTIONS.items():
        assert str(cfg[key]) == value, (key, cfg[key])
    weight = float(re.search('key="weight" value="([.0-9]+)"', info)[1])
    seconds = int(re.search('key="prediction" value="([0-9]+)"', info)[1])
    return weight, seconds


def main():
    html = PAGE.read_text()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        profiles(work)
        for key in ("s1", "s2", "s3"):
            parts = segments(trimesh.load(HERE / key / f"{key}-petg.stl"))
            grams = seconds = 0
            for i, part in enumerate(parts):
                path = work / f"{key}-{i}.stl"
                part.export(path)
                w, s = slice_part(work, path)
                print(key, i, part.extents.round(), round(w), round(s / 3600, 1), "h", flush=True)
                grams += w
                seconds += s
            print(key, len(parts), "parts", round(grams), "g", round(seconds / 3600, 1), "h", flush=True)
            attrs = f' data-pieces="{len(parts)}" data-filament="{round(grams)}" data-print="{round(seconds / 60)}"'
            pattern = rf'(<template id="{key}-views")((?: data-[a-z-]+="[^"]*")*)>'
            tag = re.search(pattern, html)
            kept = re.sub(r' data-(pieces|filament|print)="[^"]*"', "", tag[2])
            html = html[: tag.start()] + tag[1] + kept + attrs + ">" + html[tag.end() :]
    PAGE.write_text(html)


if __name__ == "__main__":
    main()
