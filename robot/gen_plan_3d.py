"""Export Nano and its three poses to plan-3d-data.js for the orbit view of nano-bom.html.

uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image --with trimesh --with numba --with mapbox-earcut --with fast-simplification --with cadquery-ocp==8.0.1.1 python gen_plan_3d.py "3606-0000-0096 assembly.STEP"
The solids come from gen_views.py, with the goBILDA STEP of gen_chassis.py.
Rerun whenever an STL, the arm or the base changes. plan-3d.js draws them.
"""

import base64
import json
import re
import sys

import numpy as np
import trimesh
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound

from gen_blueprints import outline, read_step, servo, shoulder_drive
from gen_chassis import chassis
from gen_views import HERE, HUB_HALF, parts, section_marks, so_links

# Triangles kept per lattice section: below this the ribs start to facet.
ARC_FACES = (26000, 16000, 16000)
SCALE = 24  # int16 steps per mm, enough for ±1365 mm
# Fold of the S at J1, then absolute angles of the arm, forearm and hand, roll and jaw, as in arm().
# Raised, they are in one line 10° off the vertical: J3 is at its -80° stop, J4 and J5 at 0°.
POSES = {
    "folded": (180, -68.3, -194.65, -288.65, -90, 0),
    "rest": (0, -160, -154, -97, 0, 24),
    "raised": (0, -260, -260, -260, 0, 24),
}
# Frame of each SO-101 link in plan-3d.js: arm, forearm, hand, hand after J6, moving jaw.
FRAMES = (2, 2, 3, 3, 3, 4, 4, 5, 5, 6)


def solid(shape, tolerance, angle):
    """Triangulate a CAD shape and weld it into one mesh."""
    BRepTools.Clean_s(shape)
    BRepMesh_IncrementalMesh(shape, tolerance, False, angle, True)
    points, faces, base = [], [], 0
    it = TopExp_Explorer(shape, TopAbs_FACE)
    while it.More():
        face, place = TopoDS.Face(it.Current()), TopLoc_Location()
        it.Next()
        mesh = BRep_Tool.Triangulation_s(face, place)
        if mesh is None:
            continue
        move = place.Transformation()
        for i in range(1, mesh.NbNodes() + 1):
            p = mesh.Node(i).Transformed(move)
            points.append((p.X(), p.Y(), p.Z()))
        flip = face.Orientation() == TopAbs_REVERSED, TopAbs_SOLID
        for i in range(1, mesh.NbTriangles() + 1):
            a, b, c = mesh.Triangle(i).Get()
            faces.append((a, c, b) if flip else (a, b, c))
            faces[-1] = tuple(base + n - 1 for n in faces[-1])
        base += mesh.NbNodes()
    return trimesh.Trimesh(points, faces, process=True)


def wheel_mesh(step):
    """Lighten the goBILDA assembly: drop the engraving, thin out screws and bearings."""
    solids = []
    it = TopExp_Explorer(read_step(step), TopAbs_SOLID)
    while it.More():
        mesh = solid(it.Current(), 0.25, 0.5)
        it.Next()
        size = mesh.extents.max()
        if size < 4:
            continue
        faces = 3600 if size > 80 else 1800 if size > 50 else 260 if size > 30 else 160 if size > 20 else 44
        solids.append(mesh.simplify_quadric_decimation(face_count=min(faces, len(mesh.faces) - 1)))
    return trimesh.util.concatenate(solids)


def pack(mesh, name, frame=0):
    assert np.abs(mesh.vertices).max() * SCALE < 32767, name
    v = np.round(mesh.vertices * SCALE).astype("<i2")
    v, back = np.unique(v, axis=0, return_inverse=True)
    f = back.reshape(-1)[mesh.faces]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])].astype("<u2")
    assert len(v) < 65536, name
    print(f"{name}: {len(f)} triangles, {len(v)} vertices")
    return {
        "name": name,
        "frame": frame,
        "v": base64.b64encode(v.tobytes()).decode(),
        "f": base64.b64encode(f.tobytes()).decode(),
    }


def main():
    fixed, moving, _, arcs = parts("deployed")
    # Leaders land on a rib of the face turned to the viewer: one anchor per side.
    near = section_marks(arcs, False)
    for arc in arcs:
        arc.vertices[:, 1] *= -1
    far = {k: v * [1, -1, 1] for k, v in section_marks(arcs, False).items()}
    for arc in arcs:
        arc.vertices[:, 1] *= -1
    # Highest points of the S and of the hand, for the heights of each pose.
    poses = {}
    for name, angles in POSES.items():
        _, moved, _, bows = parts("folded" if name == "folded" else "deployed", angles=angles[1:4])
        top = max(bows, key=lambda arc: arc.bounds[1, 2]).vertices
        hand = np.concatenate([m.vertices for m in moved[2:12]])
        tops = [np.round(v[v[:, 2].argmax()], 1).tolist() for v in (top, hand)]
        poses[name] = {"angles": angles, "top": tops[0], "peak": tops[1]}
    lattice = {id(arc): (f"S{i}", n) for i, (arc, n) in enumerate(zip(arcs, ARC_FACES), 1)}
    meshes = []
    # The arm's links come in their own frames. The rest is placed, S2 and S3 turning about J1.
    for i, mesh in enumerate(fixed + moving[:2] + moving[12:]):
        name, n = lattice.get(id(mesh), (f"P{i}", None))
        frame = 0 if i < len(fixed) else 1
        meshes.append(pack(mesh.simplify_quadric_decimation(face_count=n) if n else mesh, name, frame))
    for i, (v, faces) in enumerate(so_links()):
        meshes.append(pack(trimesh.Trimesh(v, faces, process=False), f"L{i}", FRAMES[i]))
    empty = TopoDS_Compound()
    BRep_Builder().MakeCompound(empty)
    meshes.append(pack(solid(chassis(empty), 0.15, 0.3), "tray"))
    wheel = pack(wheel_mesh(sys.argv[1]), "wheel")
    data = {
        "scale": SCALE,
        "meshes": meshes,
        "wheel": wheel,
        "shell": np.round(np.array(outline("B01").exterior.coords), 1).tolist(),
        "hubs": HUB_HALF,
        "marks": {k: np.round([near[k], far[k]], 1).tolist() for k in near},
        "poses": poses,
        "servos": {"J03": shoulder_drive(), "J04": servo(True), "J05": servo(False)},
    }
    # Heights of the S quoted at the top of the page, folded then open.
    page = HERE / "nano-bom.html"
    low, high = (f"{poses[k]['top'][2]:,.0f}".replace(",", " ") for k in ("folded", "rest"))
    html, count = re.subn(
        r"(<span>Hauteur du S</span><b>)[0-9 /]+ mm", rf"\g<1>{low} / {high} mm", page.read_text()
    )
    assert count == 1
    page.write_text(html)
    out = HERE / "plan-3d-data.js"
    out.write_text("const PLAN3D=" + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"{out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
