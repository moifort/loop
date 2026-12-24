"""Save the parts of the S as STL files in the frame of the robot, from the Nano S 3D Builds project.

uv run --python 3.13 --with numpy --with trimesh python corps/exporter.py <project folder>
"""

import base64
import io
import sys
from pathlib import Path

import trimesh

HERE = Path(__file__).parent
PARTS = """s1_1 s1_2 s1_3 s1_4 s2_1 s2_2 s3_1 s3_2 couvercle_j1 couvercle_j2 mecanisme_j1 mecanisme_j2
moyeu_j1 moyeu_j2 vis_s1 vis_s2 vis_s3 vis_j1s2 vis_j2s3""".split()

if __name__ == "__main__":
    for name in PARTS:
        raw = base64.b64decode((Path(sys.argv[1]) / f"{name}.stl.txt").read_text())
        mesh = trimesh.load(io.BytesIO(raw), file_type="stl")
        (HERE / f"{name}.stl").write_bytes(mesh.export(file_type="stl"))
        print(name, mesh.bounds.round(1).tolist(), round(abs(mesh.volume) / 1000, 1), "cm3")
