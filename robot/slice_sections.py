"""Estimate print time and filament for S1, S2 and S3 with Bambu Studio, and write them into nano-bom.html.

uv run --python 3.13 --with numpy --with scipy --with trimesh --with shapely --with mapbox-earcut --with networkx python robot/slice_sections.py

The pieces of corps/ are printed one per plate, stood on end so the hollow tube runs upward. Their time and mass
add up by section. The two covers of J1 and J2 are counted on their own.
Profile: Bambu Lab X2D, 0.4 mm nozzle, PETG HF, 0.20 mm layers, 8 walls, 25 % gyroid, no supports.
"""

import json
import re
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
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
    "wall_loops": "8",
    "sparse_infill_density": "25%",
    "sparse_infill_pattern": "gyroid",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
    "enable_support": "0",
    "brim_type": "no_brim",
}
SECTIONS = {"s1": ["s1_1", "s1_2", "s1_3", "s1_4"], "s2": ["s2_1", "s2_2"], "s3": ["s3_1", "s3_2"]}
COVERS = ["couvercle_j1", "couvercle_j2"]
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


def stood(mesh):
    """Stand a piece of the S on end: its mid radius along +X, its chord along +Z."""
    angles = np.arctan2(mesh.vertices[:, 2], mesh.vertices[:, 0])
    # Unwrap around the middle of the part so that arcs crossing ±180° stay continuous.
    middle = np.arctan2(np.sin(angles).sum(), np.cos(angles).sum())
    angles = (angles - middle + np.pi) % (2 * np.pi) - np.pi
    up = trimesh.transformations.rotation_matrix(middle + (angles.min() + angles.max()) / 2, [0, 1, 0])
    mesh.apply_transform(up)
    if mesh.extents[2] > PLATE:  # s3_1 is 264 mm on end: leave it leaning as in the robot, 236 mm.
        mesh.apply_transform(np.linalg.inv(up))
    mesh.apply_translation(-mesh.bounds[0])
    assert (mesh.extents <= PLATE).all(), mesh.extents
    return mesh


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
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        work = Path(tmp)
        profiles(work)

        def estimate(name):
            mesh = trimesh.load(HERE / "corps" / f"{name}.stl")
            # Centre of the arc: Z 462 for S1, Z 984 for S2 and S3.
            mesh.apply_translation([0, 0, -462 if name in SECTIONS["s1"] or name == "couvercle_j1" else -984])
            path = work / f"{name}.stl"
            stood(mesh).export(path)
            grams, seconds = slice_part(work, path)
            print(name, mesh.extents.round(), round(grams), "g", round(seconds / 3600, 1), "h", flush=True)
            return grams, seconds

        names = [*sum(SECTIONS.values(), []), *COVERS]
        found = dict(zip(names, pool.map(estimate, names)))
    html = PAGE.read_text()  # Read late: slicing takes minutes and the page may change meanwhile.
    for key, pieces in SECTIONS.items():
        grams, seconds = np.sum([found[p] for p in pieces], axis=0)
        print(key, len(pieces), "pieces", round(grams), "g", round(seconds / 3600, 1), "h", flush=True)
        attrs = f' data-pieces="{len(pieces)}" data-filament="{round(grams)}" data-print="{round(seconds / 60)}"'
        pattern = rf'(<template id="{key}-views")((?: data-[a-z-]+="[^"]*")*)>'
        tag = re.search(pattern, html)
        kept = re.sub(r' data-(pieces|filament|print)="[^"]*"', "", tag[2])
        html = html[: tag.start()] + tag[1] + kept + attrs + ">" + html[tag.end() :]
    PAGE.write_text(html)


if __name__ == "__main__":
    main()
