"""Export Nano and its three poses to plan-3d-data.js for the orbit view of nano-bom.html.

uv run --python 3.13 --with numpy --with scipy --with shapely --with scikit-image --with trimesh --with numba --with mapbox-earcut --with fast-simplification --with manifold3d --with cadquery==2.7.0 python gen_plan_3d.py "3606-0000-0096 assembly.STEP"
Sections come from gen_views.py, the arm and the gripper from nano_arm.py, the joint hardware, the
power units and the cables from nano_harness.py, the base and its LiDAR from socle/, V01 from sensor_clearance.py. The STEP is the goBILDA wheel used by socle/draw.py.
Rerun whenever one of them changes. plan-3d.js draws them.
"""

import base64
import json
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq
import numpy as np
import trimesh
from shapely import Point, Polygon

from gen_blueprints import outline
from gen_views import HERE, HUB_HALF, arm, parts, section_marks
from nano_arm import (
    HINGE,
    J6_X,
    PALM_LENS,
    carve,
    forearm,
    jaw,
    palm,
    plate,
    scene_bezel,
    upper_arm,
    wrist,
)
from sensor_clearance import V01_PITCH, V01_RECESS, V01_THETA

sys.path.insert(0, str(HERE / "socle"))
import nano_harness as kit
import running_gear as gear

# Triangles kept per lattice section: below this the ribs start to facet.
ARC_FACES = (28000, 18000, 18000)
SCALE = 24  # int16 steps per mm, enough for ±1365 mm
# Fold of the S at J1, then absolute angles of the arm, forearm and hand, roll and jaw, as in arm().
# At rest the arm hangs in a V, 60° between its links, the hand in line with the forearm: J3 is at 60°,
# J4 at -120°, J5 at 0°. Raised, all three are in line 10° off the vertical: J3 is at its -80° stop.
POSES = {
    "folded": (180, -68.3, -194.65, -288.65, -90, 0),
    "rest": (0, -120, -240, -240, 0, 26),
    "raised": (0, -260, -260, -260, 0, 26),
}
# Case screws of the ST-3200, from its output axis.
SCREWS = [(x, z) for x in (-46.1, 12.9) for z in (-12, 12)]


def cad(shapes, tolerance=0.15, angle=0.3):
    """Triangulate CAD solids into one mesh."""
    meshes = []
    for shape in shapes:
        shape = shape.val() if isinstance(shape, cq.Workplane) else shape
        points, faces = shape.tessellate(tolerance, angle)
        meshes.append(trimesh.Trimesh([p.toTuple() for p in points], faces, process=True))
    return trimesh.util.concatenate(meshes)


def slab(x, y, z, a, b, h):
    return cq.Workplane("XY").box(a, b, h).translate((x, y, z))


def turned(y0, y1, r, x=0, z=0):
    """Cylinder along Y, the axis of the motor outputs."""
    return cq.Workplane("XZ", origin=(x, y1, z)).circle(r).extrude(y1 - y0)


def st3200(horns=True):
    """Feetech ST-3200 from page 6 of its sheet. Output axis on Y, spline towards -Y, case towards -X."""

    def case(y0, y1, inset=0.0):
        body = slab(-16.6, (y0 + y1) / 2, 0, 65 - 2 * inset, y1 - y0, 30 - 2 * inset)
        return body.edges("|Y").fillet(2.8 - inset)

    def cover(y0, y1):
        # Stepped back at the four case screws.
        body = case(y0, y1)
        for x, z in SCREWS:
            body = body.cut(slab(x, (y0 + y1) / 2, z, 8, y1 - y0 + 1, 8))
        return body

    spline = cq.Workplane("XZ", origin=(0, -23.4, 0)).polygon(15, 7.6).circle(1.5).extrude(6.5)
    solids = [
        cover(-22.5, -20.5),
        case(-20.5, -18.0),
        case(-18, -17.4, 0.5),
        case(-17.4, -2.5),
        case(-2.5, -1.9, 0.5),
        case(-1.9, 17),
        case(17, 17.6, 0.5),
        case(17.6, 23.5),
        cover(23.5, 25.5),
        turned(-23.4, -22.5, 8),
        spline,
        turned(25.5, 26.9, 4),
        turned(26.9, 29.9, 3),
    ]
    if horns:  # Round flanges carrying the arm, on the output and on the idler behind it.
        solids += [horn(-31, -26.4), horn(26.9, 31)]
    solids += [turned(a, b, 1.7, x, z) for x, z in SCREWS for a, b in ((-21.8, -20.5), (23.5, 24.8))]
    return cad(solids)


def drive_unit(whole=False):
    """ST-3200 with a 3:1 planetary stage on its axis, the same unit for J1, J2 and J3.

    Output face at Y0, motor towards +Y, case towards -X. Module 1: sun 24, planets 12, fixed ring 48,
    output on the planet carrier. A quarter of the stage is cut away to show the gears.
    """

    def toothed(teeth, x=0.0, z=0.0, turn=0.0, bore=0.0, grow=0.0):
        a = np.arange(4 * teeth) * np.pi / (2 * teeth) + np.radians(turn) - np.pi / (4 * teeth)
        r = teeth / 2 + np.where(np.arange(4 * teeth) % 4 < 2, 0.9 + grow, -1.0 + grow)
        shape = Polygon(np.column_stack((x + r * np.cos(a), z + r * np.sin(a))))
        return shape.difference(Point(x, z).buffer(bore)) if bore else shape

    quarter = trimesh.creation.box(bounds=[[-40, -1, -40], [0, 19.4, 0]])
    bearing = plate(Point(0, 0).buffer(31, 48).difference(Point(0, 0).buffer(24.5, 48)), 0, 8)
    carrier = plate(Point(0, 0).buffer(24, 48).difference(Point(0, 0).buffer(5, 24)), 0, 9)
    ring = plate(Point(0, 0).buffer(30, 48).difference(toothed(48, grow=0.2)), 8, 19.5)
    turns = np.radians([80, 200, 320])
    planets = [plate(toothed(12, 18 * np.cos(t), 18 * np.sin(t), 15, 2.5), 9.6, 19) for t in turns]
    pins = [plate(Point(18 * np.cos(t), 18 * np.sin(t)).buffer(2.4), 8, 19.4) for t in turns]
    flange = Point(0, 0).buffer(34, 48).difference(Point(0, 0).buffer(8.5, 24))
    screws = [
        plate(Point(31.5 * np.cos(t), 31.5 * np.sin(t)).buffer(1.9), 17.6, 19.5)
        for t in np.radians(range(15, 375, 60))
    ]
    motor = st3200(False)
    motor.apply_translation([0, 45, 0])
    if whole:
        quarter.apply_translation([1000, 0, 0])
    return trimesh.util.concatenate(
        [carve(bearing, quarter), carve(carrier, quarter), carve(ring, quarter), *planets, *pins]
        + [plate(toothed(24, bore=3.9), 9.6, 19), plate(flange, 19.5, 22.5), *screws, motor]
    )


def horn(y0, y1):
    flange = turned(y0, y1, 11).cut(turned(y0, y1, 4))
    for a in np.radians([45, 135, 225, 315]):
        flange = flange.cut(turned(y0, y1, 1.6, 7.5 * math.cos(a), 7.5 * math.sin(a)))
    return flange


def st3215():
    """The servo of the wheels, in socle/running_gear.py, brought back to its output axis."""
    return cad([shape.translate((0, -37.25, -48)) for shape in gear.drive()["servo"]])


def place(mesh, axes, at):
    """Copy a mesh, its X, Y and Z along the given axes."""
    out = mesh.copy()
    rows = np.array(axes, float)
    assert np.linalg.det(rows) > 0
    out.vertices = out.vertices @ rows + at
    return out


def scene_place(mesh):
    """Put V01, or its rim, in the inner arch of S3."""
    a, p = math.radians(V01_THETA), math.radians(V01_PITCH)
    look = np.array([math.cos(p), 0, -math.sin(p)])
    skin = np.array([213 * math.cos(a), 0, 984 + 213 * math.sin(a)])
    return place(mesh, [look, [0, -1, 0], np.cross(look, [0, -1, 0])], skin - V01_RECESS * look)


def camera_scene():
    """V01, Orbbec Gemini 335, in the inner arch of S3 as on its sheet. Lens plane at X0, looking to +X."""
    body = slab(-15, 0, 0, 30, 90, 25).edges("|X").fillet(11).edges("<X").fillet(2)
    window = cq.Workplane("YZ", origin=(0, 0, 0)).slot2D(80, 19).extrude(0.8)
    lenses = []
    for y, r in ((-25, 4.5), (-11, 1.8), (0, 3.2), (10, 4.0), (25, 4.5)):
        base = cq.Workplane("YZ", origin=(0.8, y, 0))
        lenses += [base.circle(r + 1).circle(r).extrude(0.9), base.circle(r * 0.55).extrude(0.6)]
    return scene_place(cad([body, window, *lenses, slab(-31, 0, 0, 2, 9, 3.4)]))


def camera_palm():
    """V02, micro module with its 16 × 12 window flush with the palm, in the frame of the hand."""
    x, y, z = PALM_LENS
    board = slab(81, 0, -5.5, 1.6, 24, 14).edges("|X").fillet(1.5)
    sensor = slab(82.9, y, z, 2.2, 10, 10)
    mount = cq.Workplane("YZ", origin=(84, y, z)).circle(6.6).circle(6).extrude(3)
    barrel = cq.Workplane("YZ", origin=(84, y, z)).circle(6).circle(4.2).extrude(9.2)
    window = cq.Workplane("YZ", origin=(x - 0.8, y, z)).rect(16, 12).extrude(0.8).edges("|X").fillet(4)
    lens = cq.Workplane("YZ", origin=(x, y, z)).circle(4.8).circle(4.2).extrude(0.6)
    bridge, plug = slab(82.6, -8, -4, 1.6, 4, 7), slab(79, 0, -9.5, 2.6, 8, 4)
    return cad([board, sensor, mount, barrel, window, lens, bridge, plug])


def proximity():
    """VL53L5CX probe on a small board, its window at X0, looking to +X."""
    board = slab(-4, 0, 0, 1.2, 20, 14).edges("|X").fillet(1.5)
    for y in (-7.5, 7.5):
        board = board.cut(cq.Workplane("YZ", origin=(-6, y, -4)).circle(1.3).extrude(4))
    chip = slab(-2.6, 0, 1.5, 1.6, 6.4, 3)
    eyes = [cq.Workplane("YZ", origin=(-1.8, y, 1.5)).circle(0.8).extrude(0.4) for y in (-1.9, 1.9)]
    window = cq.Workplane("YZ", origin=(-0.8, 0, 1.5)).slot2D(13, 7).slot2D(11, 5).extrude(0.8)
    return cad([board, chip, *eyes, window])


def probes(spots):
    """Probes at (x, y), looking out at a heading and a dip in degrees. Height from ai/perception.js."""
    out = []
    for x, y, heading, dip in spots:
        h, d = math.radians(heading), math.radians(dip)
        look = np.array([math.cos(h) * math.cos(d), math.sin(h) * math.cos(d), -math.sin(d)])
        side = np.array([-math.sin(h), math.cos(h), 0])
        out.append(place(proximity(), [look, side, np.cross(look, side)], [x, y, 69]))
    return trimesh.util.concatenate(out)


def wheel_mesh(step):
    """Lighten the goBILDA wheel of the +X +Y corner: thin out screws, rollers and bearings."""
    solids = []
    for shape in gear.wheel(step):
        mesh = cad([shape], 0.25, 0.5)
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


def extremes(name, angles, arcs):
    """Highest point of the S, highest and farthest points of the arm, for the dimensions of a pose."""
    # Folded, S2 and S3 turn by 180° about J1.
    fold = ([1, -1, -1], [0, 0, 1446]) if name == "folded" else (1, 0)
    s = max(
        (a.vertices * fold[0] + fold[1] if i else a.vertices for i, a in enumerate(arcs)),
        key=lambda v: v[:, 2].max(),
    )
    _, pivots = arm(False, angles[1:4])

    # Simulator angles, X to the left, then mirrored onto the sheet.
    def turn(v, pivot, angle):
        x, y, z = v.T
        a = np.radians(angle)
        return np.column_stack(
            (pivot[0] - x * np.cos(a) + z * np.sin(a), y, pivot[1] + x * np.sin(a) + z * np.cos(a))
        )

    roll, open_ = np.radians(angles[4]), np.radians(angles[5])
    x, y, z = (jaw().vertices - HINGE).T
    finger = (
        np.column_stack((x * np.cos(open_) - z * np.sin(open_), y, x * np.sin(open_) + z * np.cos(open_)))
        + HINGE
    )
    x, y, z = np.concatenate([palm().vertices, finger]).T
    hand = np.column_stack((x, y * np.cos(roll) - z * np.sin(roll), y * np.sin(roll) + z * np.cos(roll)))
    limb = np.concatenate(
        [
            turn(part, pivots[i], angles[1 + i])
            for i, part in enumerate((upper_arm().vertices, forearm().vertices, hand))
        ]
    )
    limb = limb * fold[0] + fold[1]
    return {
        "top": np.round(s[s[:, 2].argmax()], 1).tolist(),
        "peak": np.round(limb[limb[:, 2].argmax()], 1).tolist(),
        "reach": np.round(limb[limb[:, 0].argmax()], 1).tolist(),
    }


def base_part(name):
    """One lot of the base. Each runs in its own process."""
    if name == "wheel":
        return wheel_mesh(sys.argv[1])
    if name == "tray":
        # Way of the cables from the buses up into S1, still to be carried into socle/frame.py.
        way = cq.Workplane("XY", origin=(146, 0, 100)).circle(11).extrude(110).val()
        shapes = gear.structure()
        return cad(
            [
                shape.cut(way) if key in ("bridge", "saddle") else shape
                for key, group in shapes.items()
                for shape in group
            ]
        )
    if name in ("drive", "motor"):
        return cad(
            [
                shape
                for k, shapes in gear.drive().items()
                if (k == "servo") == (name == "motor")
                for shape in shapes
            ]
        )
    if name == "tray-mounts":
        return cad(gear.probe_mounts())
    return cad(gear.boards()) if name == "tray-boards" else cad(gear.scanner(), 0.1, 0.2)


def main():
    names = ("wheel", "tray", "drive", "motor", "tray-boards", "tray-mounts", "V05")
    with ProcessPoolExecutor(3) as pool:
        base = dict(zip(names, pool.map(base_part, names)))
    fixed, moving, _, arcs = parts("deployed", include_saddle=False)
    # Leaders land on a rib of the face turned to the viewer: one anchor per side.
    near = section_marks(arcs, False)
    for arc in arcs:
        arc.vertices[:, 1] *= -1
    far = {k: v * [1, -1, 1] for k, v in section_marks(arcs, False).items()}
    for arc in arcs:
        arc.vertices[:, 1] *= -1
    poses = {name: {"angles": angles, **extremes(name, angles, arcs)} for name, angles in POSES.items()}
    meshes = []
    # Sections hollowed for the drive units and the cables, then cut where they are printed in pieces.
    for i, (arc, n, tools) in enumerate(zip(arcs, ARC_FACES, kit.pockets()), 1):
        for j, piece in enumerate(kit.split(carve(arc, *tools), f"S{i}")):
            share = round(n * len(piece.faces) / len(arc.faces))
            meshes.append(pack(piece.simplify_quadric_decimation(face_count=share), f"S{i}.{j + 1}", int(i > 1)))
        meshes.append(pack(kit.seam_screws(f"S{i}"), f"KS{i}", int(i > 1)))

    # The simulator's shoulder bar, moving[13], leaves its middle to the drive unit.
    def stub(sign, start):
        return trimesh.creation.cylinder(
            radius=8, segment=[[0, sign * start, 1245], [0, sign * 56, 1245]], sections=48
        )

    body = [*moving[:2], moving[12], stub(-1, 34), stub(1, 41), *moving[14:]]
    for i, mesh in enumerate(fixed + body):
        # Placed as open, S2 and S3 turning about J1.
        if not any(mesh is arc for arc in arcs):
            meshes.append(pack(mesh, f"P{i}", 0 if i < len(fixed) else 1))

    # Arm and hand, in the frames of plan-3d.js: 2 arm, 3 forearm, 4 hand, 5 hand after J6, 6 moving jaw.
    for name, mesh, frame in (
        ("A1", upper_arm(), 2),
        ("A2", forearm(), 3),
        ("A3", wrist(), 4),
        ("A4", palm(), 5),
        ("A5", jaw(), 6),
        ("P-V01", scene_place(scene_bezel()), 1),
    ):
        meshes.append(pack(mesh, name, frame))

    # Names in M are motors seen through the shells, VX sensors seen through them, V the other sensors.
    big, small, unit = st3200(), st3215(), drive_unit()
    same = np.eye(3)
    for name, motor, frame, axes, at in (
        # J1 in the top of S1, J2 in the top of S2, coaxial with their joint, behind its hub.
        ("M1", unit, 0, [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [10, 0, 723]),
        ("M2", unit, 1, [[0, 1, 0], [0, 0, -1], [-1, 0, 0]], [-261, 0, 975]),
        # J3 in the root of the arm, output on the +Y cheek of S3, case towards the elbow.
        ("M3", unit, 2, [[-1, 0, 0], [0, -1, 0], [0, 0, 1]], [0, 41, 0]),
        ("M4", big, 2, same, [380, 0, 0]),
        ("M5", small, 3, same, [340, 0, 0]),
        ("M6", small, 4, [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [J6_X, 0, 0]),
        ("M7", small, 5, same, HINGE),
    ):
        meshes.append(pack(place(motor, axes, at), name, frame))
    # Mounts, locks, stops and index sensors of J1 and J2, then of the arm. K: structure seen through a shell.
    stop, lug = kit.joint_stop()
    index, magnet = kit.joint_index()
    for n, joint, frame in ((1, kit.J1, 0), (2, kit.J2, 1)):
        for name, mesh, turn in (
            (f"K{n}", trimesh.util.concatenate([kit.joint_frame(), stop]), frame),
            (f"KL{n}", lug, 1),
            (f"ML{n}", kit.joint_lock(), frame),
            (f"VX8{n}", index, frame),
            (f"VX9{n}", magnet, 1),
        ):
            mesh = kit.at_joint(mesh, joint)
            if n == 2:  # Cables on the same side as at J1.
                mesh = trimesh.Trimesh(mesh.vertices * [1, -1, 1], mesh.faces[:, ::-1])
            meshes.append(pack(mesh, name, turn))
    for names, solids, turns in (
        (("K3", "K3A"), kit.shoulder_kit(), (1, 2)),
        (("K4", "K4A"), kit.elbow_kit(), (2, 3)),
    ):
        meshes += [pack(m, n, f) for m, n, f in zip(solids, names, turns)]
    meshes.append(pack(cad(kit.power()), "power"))
    meshes.append(pack(cad(kit.inertial()), "V07"))
    meshes.append(pack(camera_scene(), "VX1", 1))
    meshes.append(pack(camera_palm(), "VX2", 5))
    meshes.append(pack(base["V05"], "V05"))
    ends = [(325, 0, 0, 0), (-325, 0, 180, 0)]
    meshes.append(pack(probes(ends + [(x, s * 135, s * 90, 0) for x in (-165, 165) for s in (-1, 1)]), "V06"))
    dip = math.degrees(math.atan2(69, 190))
    # 6 mm further into the corner than in ai/perception.js, to clear the wheels.
    corners = [(i * 311.2, j * 121.2, math.degrees(math.atan2(j, i)), dip) for i in (-1, 1) for j in (-1, 1)]
    meshes.append(pack(probes(corners), "V11"))

    meshes += [pack(base[name], name) for name in ("tray", "tray-boards", "tray-mounts")]
    # One corner of the running gear, mirrored to the three others by plan-3d.js.
    corner = [pack(base[name], name) for name in ("drive", "motor", "wheel")]
    data = {
        "scale": SCALE,
        "meshes": meshes,
        "corner": corner,
        "shell": np.round(np.array(outline("B01").exterior.coords), 1).tolist(),
        "hubs": {**HUB_HALF, "J03": 56, "J04": 33, "J05": 26},
        "marks": {k: np.round([near[k], far[k]], 1).tolist() for k in near},
        "poses": poses,
        "hinge": HINGE.tolist(),
        "lens": PALM_LENS.tolist(),
        "loop": kit.LOOP,
        "slack": kit.slack(),
        "cables": kit.cables(),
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
    print(
        f"{out.stat().st_size / 1024:.0f} KB",
        {k: {n: v for n, v in p.items() if n != "angles"} for k, p in poses.items()},
    )


if __name__ == "__main__":
    main()
