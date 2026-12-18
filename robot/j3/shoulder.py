"""Nano J3 packaging prototype, mm. Run with uv run shoulder.py [--motor PATH].
X is the axial direction (Nano Y + 35), Y follows the arm at zero, Z is up.
Use the manufacturer's file locally only. The shared STEP uses a nominal envelope.
"""
# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["cadquery==2.8.0"]
# ///
import argparse
from hashlib import sha256
from math import cos, sin, radians
from pathlib import Path
import cadquery as cq

MOTOR_SHA = "a6e96227cbe2950913372cf567f1b9e9789ded70072813e9f6bb7d935633db08"
WIDTH, CHEEK, OFFSET = 112, 15, 35
LEFT, RIGHT = OFFSET - WIDTH / 2, OFFSET + WIDTH / 2
LIP, BACK = LEFT + CHEEK, RIGHT - CHEEK
LENGTH = 86.5
ARM = 65
ORIGIN, AXIS = (0, 0, 0), (1, 0, 0)


def cylinder(x0, x1, radius):
    return cq.Solid.makeCylinder(radius, x1-x0, (x0, 0, 0), AXIS)


def ring(x0, x1, outer, inner):
    return cylinder(x0, x1, outer).cut(cylinder(x0-1, x1+1, inner))


def block(x0, x1, y0, y1, half_z):
    return cq.Solid.makeBox(x1-x0, y1-y0, 2*half_z, (x0, y0, -half_z))


def polar(body, count=8, phase=0):
    return [body.rotate(ORIGIN, AXIS, phase+360*i/count) for i in range(count)]


def axial(body, radius, count=8, phase=0):
    return polar(body.translate((0, radius, 0)), count, phase)


def radial(r0, r1, radius):
    return cq.Solid.makeCylinder(radius, r1-r0, (18, r0, 0), (0, 1, 0))


def motor_envelope():
    # Simplified straight bore. The actual rear outlet is offset.
    body = ring(0, 14.8, 30, 4.5).fuse(ring(14.8, 14.9, 14, 4.5),
                                       ring(14.9, LENGTH, 30, 4.5))
    return body.cut(*axial(cylinder(-1, 6, 1.5), 27),
                    *polar(radial(25, 31, 1.5), phase=30)).clean()


def cheek(start):
    # Local sector of S3 only. Continued at 65 degrees in the full model.
    def pt(r, a):
        return (-r*cos(radians(a)), r*sin(radians(a))-261)
    panel = (cq.Workplane("YZ", origin=(start, 0, 0)).moveTo(*pt(309, 65))
             .threePointArc(pt(309, 85), pt(309, 100)).lineTo(*pt(213, 100))
             .threePointArc(pt(213, 85), pt(213, 65)).close().extrude(CHEEK))
    return panel.edges("|X").filter(lambda e: e.Center().y > 0).fillet(18).val()


def build(motor=None):
    front = cheek(LEFT).cut(cylinder(LIP-3.5, LIP+1, 32))
    rear = cheek(BACK).cut(cylinder(BACK-1, RIGHT+1, 30.5),
                           cylinder(BACK-1, BACK+2.25, 32.1),
                           *axial(cylinder(BACK-1, RIGHT+1, 1.7), 35.5, 4, 45),
                           *axial(cylinder(RIGHT-3.5, RIGHT+1, 3.1), 35.5, 4, 45))
    # A thin sleeve joins two machined end rings. Flat seats for the radial heads.
    sleeve = ring(15.5, BACK+2, 32, 30.25).fuse(ring(15.5, 23, 36.5, 31),
                                              ring(BACK-9, BACK, 39, 31))
    sleeve = sleeve.cut(*polar(radial(28, 38, 1.7), phase=30),
                        *polar(radial(36, 39, 3.1), phase=30),
                        *axial(cylinder(BACK-8, BACK+1, 1.5), 35.5, 4, 45)).clean()
    # The arm bypasses the housing radially before returning to the medial plane.
    plate = ring(-5, 0, 33, 6).fuse(block(-5, 0, 24, ARM, 14),
                                      block(-5, 68, 43, ARM, 14))
    plate = plate.cut(block(3, 70, 42, 52, 16), block(20, 50, 51, 66, 9),
                      *axial(cylinder(-6, 1, 1.7), 27))
    for x in (13, 57):
        for z in (-8, 8):
            plate = plate.cut(cq.Solid.makeCylinder(2, 11, (x, ARM+1, z), (0, -1, 0)))
    plate = plate.clean()
    # Fastener envelopes only. Threaded shanks use core diameter for STEP checks.
    output = axial(cylinder(-8, -5, 2.75).fuse(cylinder(-5, 5, 1.23)), 27)
    stator = polar(radial(36, 39, 2.75).fuse(radial(26, 36, 1.23)), phase=30)
    carrier = axial(cylinder(RIGHT-3.5, RIGHT-.5, 2.75).fuse(
        cylinder(RIGHT-21.5, RIGHT-3.5, 1.23)), 35.5, 4, 45)
    return dict(front=front, arm=plate, motor=motor or motor_envelope(),
                sleeve=sleeve, rear=rear, output=cq.Compound.makeCompound(output),
                stator=cq.Compound.makeCompound(stator), carrier=cq.Compound.makeCompound(carrier))


def validate(parts):
    # Nominal contacts are allowed. A shared solid volume is not.
    for i, (name, p) in enumerate(parts.items()):
        assert p.isValid(), name
        assert p.BoundingBox().xmin >= LEFT-1e-5 and p.BoundingBox().xmax <= RIGHT+1e-5
        for other, q in list(parts.items())[:i]:
            if p.distance(q) > .001:
                continue
            overlap = p.intersect(q).Volume()
            assert overlap < .001, (name, other, overlap)
    for i, j in [('front','arm'),('front','output'),('sleeve','arm'),('rear','arm'),
                 ('stator','arm'),('carrier','motor')]:
        print(i, j, round(parts[i].distance(parts[j]), 3), 'mm')
    # Sweep bounds from concentric cylinders; the actual screw shanks
    # are represented at core diameter. Thread engagement is not tested.
    # The heads enter the machined pocket only. The shanks turn with
    # the output flange; the stationary housing starts beyond X = 14.8.
    assert parts['output'].cut(cylinder(LIP-3.5, 6, 32)).Volume() < .001
    assert parts['arm'].intersect(cylinder(.001, BACK, 42.999)).Volume() < .001
    assert parts['arm'].BoundingBox().xmax < BACK
    assert parts['arm'].BoundingBox().xmin > LIP
    # At any angle the ledge, sleeve and screw heads are within R39.
    for name in ('sleeve', 'stator'):
        assert parts[name].cut(cylinder(0, BACK+3, 39.2)).Volume() < .001
    for key in ('arm', 'sleeve'):
        s = parts[key]
        print(key, round(s.Volume()/1000, 2), 'cm3', round(s.Volume()*.0027, 1),
              'g at 2.70 g/cm3', 'center', s.Center().toTuple())


def assembly(parts, exploded=False, angle=0):
    offsets = dict(front=-224, output=-150, arm=-94, motor=0, stator=0,
                   sleeve=144, rear=223, carrier=278)
    assy = cq.Assembly(name='Nano_J3_P1')
    for name, obj in parts.items():
        if name in ('output','arm'):
            obj = obj.rotate(ORIGIN, AXIS, angle)
        if exploded:
            if name == 'stator':
                obj = cq.Compound.makeCompound(polar(radial(36, 39, 2.75).fuse(
                    radial(26, 36, 1.23)).translate((0, 19, 0)), phase=30))
                obj = obj.translate((offsets["sleeve"], 0, 0))
            obj = obj.translate((offsets[name], 0, 0))
        assy.add(obj, name=name)
    return assy


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--motor', type=Path, help='Official WHJ30_model.step')
    parser.add_argument('--out', type=Path, default=Path.cwd())
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    parts = build()
    validate(parts)
    assembly(parts, angle=-20).export(str(args.out/'nano-j3.step'))
    assembly(parts, exploded=True, angle=-20).export(str(args.out/'nano-j3-exploded.step'))
    if args.motor:
        assert sha256(args.motor.read_bytes()).hexdigest() == MOTOR_SHA
        exact = build(cq.importers.importStep(str(args.motor)).val())
        validate(exact)
        assembly(exact, angle=-20).export(str(args.out/'nano-j3-realman.step'))
