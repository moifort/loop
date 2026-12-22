"""Drawing geometry only. Dimensions in mm. Pass the original 3606 wheel STEP on the command line."""

import sys
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq
from frame import axes, box, hole, parts, sides
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.gp import gp_Trsf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gen_blueprints import visible_edges


def cylinder(y, r, w, x=0, z=48, bore=0):
    obj = cq.Workplane("XZ", origin=(x, y + w, z)).circle(r)
    if bore:
        obj = obj.circle(bore)
    return obj.extrude(w)


def nut(x, y, z):
    return cq.Workplane("XY", origin=(x, y, z)).polygon(6, 11.55).circle(3).extrude(5)


def screw(x, y, z, r=3):
    return hole(x, y, z, r * 1.72, r * 1.25).cut(
        cq.Workplane("XY", origin=(x, y, z + r * 0.57)).polygon(6, r * 1.85).extrude(3)
    )


def drive():
    # Outboard is +Y. The wheel axis is X0, Z48. The mounting plate is at Z32.
    unit = {}

    def add(key, *objs):
        unit[key] = [o.val() for o in objs]

    mx = -10.115
    add("shim", box(mx, 37.25, 32, 49, 38, 3.635).edges("|Z").fillet(2))
    case = []
    for a, b in [(-14.15, -4), (-4, 9), (9, 14.85)]:
        case.append(box(mx, 37.25 + (a + b) / 2, 35.635, 45.23, b - a, 24.73).edges("|Y").fillet(1.7))
    case.extend(
        [
            cylinder(52.1, 2.95, 3.4, bore=1.5),
            cylinder(19, 3, 4.1),
            box(-19, 44, 60.365, 23, 11, 0.3),
            box(-12, 21, 38, 5, 4, 20),
        ]
    )
    for x in (-32.8, 7.3):
        for z in (38.2, 57.8):
            case.append(cylinder(52.1, 1.55, 0.45, x, z, 0.7))
    for z in (40, 43, 46, 50, 53, 56):
        case.append(box(-12, 18.5, z, 1, 1, 1))
    add("servo", *case)
    # Pair of side clamps to retain the servo against its shim.
    for sign in sides:
        x = mx + sign * 27.3
        add(
            "strap" + str(sign),
            box(x, 36, 32, 5, 11, 30),
            box(x - sign * 4.5, 36, 62, 14, 11, 2),
            box(x - sign * 8, 36, 60.665, 6, 11, 1.335),
            screw(x, 36, 64, 2),
        )
    add(
        "coupler",
        cylinder(52.6, 7, 7.4, bore=2.95),
        cylinder(60, 7, 6, bore=4),
        cylinder(57, 7.4, 1, bore=7),
        screw(0, 63, 54.8, 1.5),
    )
    add("axle", cylinder(60, 4, 31), cylinder(82, 5, 9, bore=4))
    foot = box(0, 68.5, 32, 52, 19, 4).edges("|Z").fillet(2)
    for x in (-19, 19):
        foot = foot.cut(hole(x, 68, 31, 2.25, 7))
    body = box(0, 75, 36, 26, 14, 12).union(cylinder(68, 13, 14)).cut(cylinder(67, 8, 16))
    add("block", foot, body)
    add("feet", *(screw(x, 68, 36, 2) for x in (-19, 19)))
    for y in (69, 76):
        add(
            f"bearing{y}",
            *(cylinder(y, r, 5, bore=b) for r, b in [(8, 6.9), (5.15, 4)]),
            cylinder(y + 0.35, 6.9, 4.3, bore=5.15),
        )
    add("spacer", cylinder(74, 5, 2, bore=4))
    # End at the flat mounting face of the supplied STEP, not the roller envelope.
    hub = cylinder(91, 15, 95.986444 - 91)
    bolts = []
    for x in (-8, 8):
        for z in (40, 56):
            hub = hub.cut(cylinder(90, 2, 8, x, z))
            bolts.extend([cylinder(91, 1.95, 11, x, z), cylinder(102, 3.4, 3, x, z, 1.5)])
    add("hub", hub)
    add("bolts", *bolts)
    return unit


def transform(shape, *rows):
    t = gp_Trsf()
    t.SetValues(*rows)
    return shape.transformShape(cq.Matrix(t))


def wheel(source):
    raw = cq.importers.importStep(source).solids().vals()
    # Discard the raised lettering. The first 141 solids contain the hardware.
    assert len(raw) == 253 and abs(raw[2].Volume() - 10101.23) < 1
    return [transform(s, 0, -1, 0, 15.30044, 0, 0, -1, 105.19654, 1, 0, 0, 97.45409) for s in raw[:141]]


def structure():
    out = {
        k: [v.val()]
        for k, v in parts.items()
        if k.startswith(("deck", "rail", "spacer", "post", "bridge", "cheek", "bush", "saddle", "ballast"))
    }
    for y in (-96, 96):
        for x in (-174, -60, 54, 124, 176):
            z = 118 if x > 100 else 62
            out[f"tie{x}_{y}"] = [
                v.val()
                for v in (
                    hole(x, y, 24, 5.2, 4),
                    hole(x, y, 28, 3, z - 21),
                    hole(x, y, z, 6, 1),
                    nut(x, y, z + 1),
                )
            ]
    for y in sides:
        for x in (-120, 0, 90):
            # Button head inside the rail, shank through its wall into the ballast bar.
            out[f"tie-side{x}_{y}"] = [
                (cylinder(83, 5.2, 3, x) if y > 0 else cylinder(-86, 5.2, 3, x)).val(),
                (cylinder(86, 3, 34, x) if y > 0 else cylinder(-120, 3, 34, x)).val(),
            ]
    for x, z in axes:
        for y in (-72, 72):
            out[f"shoe{x}_{y}"] = [
                v.val() for v in (screw(x, y, 123), hole(x, y, 106, 3, 17), nut(x, y, 107))
            ]
        out[f"pin{x}"] = [
            cylinder(-68, 5, 6.5, x, z, 2.4).val(),
            cylinder(-61.5, 3, 131, x, z).val(),
            cq.Workplane("XZ", origin=(x, 67, z)).polygon(6, 11.55).circle(3).extrude(5.5).val(),
        ]
    return out


def boards():
    objs = [parts[k].val() for k in ("pad", "pack")]
    for x in (-73, 73):
        objs.append(box(x, 0, 126, 11, 132, 1).val())
    for x, y, w, d in [(-154, 0, 76, 94), (154, -31, 70, 45), (154, 31, 70, 45)]:

        def add(*vs):
            objs.extend(v.val() for v in vs)

        add(box(x, y, 54, w, d, 1.6).edges("|Z").fillet(2), box(x, y, 55.6, 22, 18, 3))
        for i in sides:
            for j in sides:
                a, b = x + i * (w / 2 - 5), y + j * (d / 2 - 5)
                add(hole(a, b, 49, 3, 5), screw(a, b, 55.6, 1.6))
        for j in range(-2, 3):
            add(box(x + 24, y + 5 * j, 55.6, 10, 4, 7), hole(x + 24, y + 5 * j, 62.6, 1.3, 0.3))
        for j in sides:
            add(
                box(x - 24, y + d * j * 0.21, 55.6, 13, d * 0.32, 9),
                box(x - 30.6, y + d * j * 0.21, 57, 0.5, d * 0.26, 6),
            )
        if x < 0:
            for j in range(-5, 6):
                add(box(x + 2 * j, y, 58.6, 1, 18, 7))
            for j in range(18):
                add(box(x - 24 + j * 2.54, y + 37, 55.6, 1, 4, 6))
    return objs


def scanner(x=-260, beam=153):
    """Recessed C1 on a hollow bridge in the gap between the two drives."""
    dz = beam - 153
    plate = box(x, 0, 120.2 + dz, 66, 62, 3).edges("|Z").fillet(7)
    body = box(x, 0, 123.2 + dz, 55.6, 55.6, 23.1).edges("|Z").fillet(7)
    plinth = box(x, 0, 32, 66, 22, 4).edges("|Z").fillet(5)
    column = box(x, 0, 36, 44, 16, 84.2 + dz).edges("|Z").fillet(3)
    window = box(x, 0, 44, 30, 26, 68 + dz).edges("|Y").fillet(12)
    column = column.cut(window)
    hardware = []
    for i in sides:
        plinth = plinth.cut(hole(x + i * 27, 0, 31, 2.25, 6))
        hardware.append(screw(x + i * 27, 0, 36, 2))
        for j in sides:
            a, b = x + 21.5 * i, 21.5 * j
            plate = plate.cut(hole(a, b, 120 + dz, 1.45, 4))
            body = body.cut(hole(a, b, 123 + dz, 1.25, 3.7))
            hardware.extend([hole(a, b, 120.2 + dz, 1.2, 6), hole(a, b, 118 + dz, 2.3, 2.2)])
    rotor = hole(x, 0, 146.3 + dz, 25.25, 18.2).edges(">Z").chamfer(2.6)
    for z in (147 + dz, 161.4 + dz):
        rotor = rotor.cut(hole(x, 0, z, 26, 0.4).cut(hole(x, 0, z - 0.1, 24.8, 0.7)))
    rotor = rotor.cut(hole(x, 0, 164.1 + dz, 14, 1))
    return [v.val() for v in (plinth, column, plate, body, rotor, *hardware)]


def probe_mounts():
    """Sheet metal carrying the probes V06 and V11 on the deck, 3 mm thick, for the 3D plan.

    At each end a beam ahead of the wheels stands on two feet: V06 in the middle, a tab at 45° behind
    each V11. On the flanks, one bracket per V06. V06 stays at the positions of ai/perception.js, V11 is 6 mm further out.
    """
    objs = []
    for i in sides:
        beam = box(303.5, 0, 62, 3, 230, 14)
        for j in sides:
            # Foot between the drive and the bearing block, then the upright.
            beam = beam.union(box(294.5, j * 53, 32, 21, 14, 3)).union(box(303.5, j * 53, 32, 3, 14, 31))
            # Tab parallel to the V11 board, which looks 20° down.
            tab = box(-7.7, 0, -7, 6, 9, 14).rotate((0, 0, 0), (0, 1, 0), 20).rotate((0, 0, 0), (0, 0, 1), 45 * j)
            beam = beam.union(tab.translate((311.2, j * 121.2, 69)))
            beam = beam.cut(hole(289.5, j * 53, 31, 2.1, 5))
            objs.append(screw(289.5, j * 53, 35, 2).val())
        # Spacer up to the V06 board at the tip, bored for its cable.
        beam = beam.union(box(312.5, 0, 62, 15.2, 20, 14)).cut(
            cq.Workplane("YZ", origin=(300, 0, 69)).circle(4.5).extrude(22)
        )
        objs.append(beam.val())
        for j in sides:
            bracket = box(165, 118.2, 32, 20, 24.4, 3).union(box(165, 128.9, 32, 20, 3, 44))
            bracket = bracket.cut(cq.Workplane("XZ", origin=(165, 131, 69)).circle(4.5).extrude(5))
            for x in (159, 171):
                bracket = bracket.cut(hole(x, 111, 31, 2.1, 5))
                objs.append(screw(x, 111, 35, 2).val().mirror("XZ") if j < 0 else screw(x, 111, 35, 2).val())
            objs.append(bracket.val().mirror("XZ") if j < 0 else bracket.val())
        if i < 0:  # First pass, built on the +X side.
            objs = [o.mirror("YZ") for o in objs]
    return objs


def check_scanner(module, cart, x=-260):
    from itertools import combinations

    boxes = {id(a): a.BoundingBox() for a in module}

    def overlaps(a, b):
        return all(
            min(getattr(a, d + "max"), getattr(b, d + "max"))
            - max(getattr(a, d + "min"), getattr(b, d + "min"))
            > 1e-5
            for d in "xyz"
        )

    for a, b in combinations(module, 2):
        if not overlaps(boxes[id(a)], boxes[id(b)]):
            continue
        assert a.intersect(b).Volume() < 0.001
    # Compare against the reference inner roof without adding the shell to the plates.
    for a in module:
        assert a.intersect(parts["cover0_1"].val()).Volume() < 0.001
        assert a.intersect(parts["cover0_-1"].val()).Volume() < 0.001
    for b in cart:
        bb = b.BoundingBox()
        if bb.xmin >= x + 33 or bb.xmax <= x - 33 or bb.zmax < 32 or bb.ymin >= 31 or bb.ymax <= -31:
            continue
        for a in module:
            if overlaps(boxes[id(a)], bb):
                assert a.intersect(b).Volume() < 0.001
    print("V05: nominal fit checked")


def project(objs, yaw, pitch, precision=0.06):
    y, p = radians(yaw), radians(pitch)
    solid = cq.Compound.makeCompound(objs)
    BRepMesh_IncrementalMesh(solid.wrapped, precision, False, 0.15, True)
    geom = visible_edges(solid.wrapped, (sin(y) * cos(p), -cos(y) * cos(p), sin(p)), (cos(y), sin(y), 0))

    def pt(x):
        return str(round(x, 2)).removesuffix(".0")

    lines = [[], []]
    for path in getattr(geom, "geoms", [geom]):
        if path.length > 0.10:
            lines[int(path.length > 32)].append(
                "M" + " ".join(f"{pt(a)},{pt(b)}" for a, b in path.simplify(precision).coords)
            )
    return ["".join(line) for line in lines]


def check_fit(motor, wheels):
    """Check stationary nominal shapes between subassemblies on one corner."""
    from itertools import combinations

    groups = {**motor, "deck": [parts["deck"].val().translate((-250, 0, 0))], "wheel": wheels}
    bounds = {id(s): s.BoundingBox() for ss in groups.values() for s in ss}
    for k, j in combinations(groups, 2):
        for a in groups[k]:
            for b in groups[j]:
                aa, bb = bounds[id(a)], bounds[id(b)]
                if any(
                    min(getattr(aa, d + "max"), getattr(bb, d + "max"))
                    - max(getattr(bb, d + "min"), getattr(aa, d + "min"))
                    < 1.0e-4
                    for d in "xyz"
                ):
                    continue
                vol = a.intersect(b).Volume()
                assert vol < 0.001, (k, j, vol)
    print("R04: nominal fit checked")


def paths(source, save):
    base = structure()
    motor = drive()
    wheels = wheel(source)

    def layer(data, moves=None):
        return [v.translate((moves or {}).get(k, (0, 0, 0))) for k, vals in data.items() for v in vals]

    check_fit(motor, wheels)
    cart = layer(base)
    unit = layer(motor) + wheels
    for i in sides:
        for j in sides:
            cart.extend(transform(s, i, 0, 0, 250 * i, 0, j, 0, 0, 0, 0, 1, 0) for s in unit)
    save("main", cart, 27, 30)
    save("top", cart, 0, 90)
    save("side", cart, 0, 0)
    save("end", cart, 90, 0)
    module = scanner()
    check_scanner(module, cart + boards())
    save("lidar", [v.translate((260, 0, 0)) for v in module], 29, 22, 0.02)
    save("cards", cart + boards() + module, -30, 47)
    save(
        "bare",
        layer(
            {
                k: v
                for k, v in base.items()
                if k.startswith(("deck", "rail", "ballast", "tie", "spacer", "post"))
            }
        )
        + boards()
        + module,
        0,
        90,
        0.035,
    )
    levels = {
        "deck": -92,
        "rail": -35,
        "spacer": -35,
        "ballast": 82,
        "bridge": 65,
        "saddle": 100,
        "post": 10,
        "cheek": 132,
        "pin": 132,
        "bush": 132,
        "shoe": 132,
    }
    moved = {
        k: (0, 0, next((n for key, n in levels.items() if k.startswith(key)), 0))
        for k in base
        if not k.startswith("tie")
    }
    moved["ballast"] = (-108, 0, 145)
    for i in sides:
        moved[f"ballast-side{i}"] = (0, 45 * i, -35)
    save("stack", layer({k: base[k] for k in moved}, moved), 22, 23)
    save(
        "bottom",
        [v for k, vs in base.items() if k.startswith(("rail", "deck", "spacer")) for v in vs],
        0,
        -90,
    )
    shifts = {
        "servo": 0,
        "coupler": 20,
        "axle": 45,
        "bearing69": 76,
        "spacer": 84,
        "bearing76": 92,
        "block": 114,
        "feet": 114,
        "hub": 130,
        "bolts": 222,
    }
    separated = {k: (0, shifts.get(k, 0), -20 if k == "shim" else 16 if k == "feet" else 0) for k in motor}
    save("train", layer(motor, separated) + [v.translate((0, 172, 0)) for v in wheels], 62, 19, 0.028)
    save("mount", layer(motor) + [box(-4, 42, 28, 89, 72, 4).val()], -141, 29, 0.022)

    def expand(i):
        if i == 0:
            return -100
        if i == 1:
            return 120
        if i == 2:
            return -41
        if i in (133, 138, 139, 140):
            return 157
        if i >= 134:
            return -138
        return 36

    save("rim", [s.translate((0, expand(i), 0)) for i, s in enumerate(wheels)], 54, 19, 0.036)
    # Transform the upper roller into its shaft frame; its axis follows (-X,-Y).
    roller = []
    for i, sp in [(3, 0), (4, -96), (5, -159), (8, -17), (11, 17), (12, -38), (13, -26), (14, 26), (15, 38)]:
        v = wheels[i].translate((0, -102, -87.94)).rotate((0, 0, 0), (0, 0, 1), -45).translate((sp, 0, 0))
        roller.append(v)
    save("roller", roller, -23, 18, 0.018)
