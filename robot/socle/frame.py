"""Nano S concept B01. Coordinates in mm, X towards S1 on the sheet, Z from floor.
Run from robot/: uv run --python 3.13 --with cadquery==2.7.0 --with trimesh --with shapely --with scipy --with networkx --with rtree python socle/frame.py
"""

import csv
from itertools import combinations
from math import sqrt
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent

parts = {}
materials = {}
sides = (-1, 1)
AL = "Aluminium"
PETG = "PETG"
STEEL = "Acier"
VOL = "Réservation"
density = {AL: 2.71, STEEL: 7.85, PETG: 1.28, VOL: 0}


def add(key, part, material=AL):
    assert part.val().isValid() and len(part.solids().vals()) == 1, key
    parts[key] = part
    materials[key] = material


def box(x, y, z, a, b, h):
    return cq.Workplane("XY").box(a, b, h, centered=(True, True, False)).translate((x, y, z))


def hole(x, y, z, r, length):
    return cq.Workplane("XY", origin=(x, y, z)).circle(r).extrude(length)


def across(x, z, r, length):
    return cq.Workplane("XZ", origin=(x, length / 2, z)).circle(r).extrude(length)


# Keep the existing motor datum at Z32. Leave 4 mm underneath for recessed hardware.
deck = box(0, 0, 28, 396, 228, 4)
for i in sides:
    deck = deck.union(box(250 * i, 0, 28, 104, 156, 4))
    for j in sides:
        add(
            f"wheel{i}_{j}",
            cq.Workplane("XZ", origin=(i * 250, 102 * j + 19, 48)).circle(48).extrude(38),
            VOL,
        )
        add(f"drive{i}_{j}", box(i * 239.885, j * 57.25, 32, 49, 38, 29), VOL)
deck = deck.edges("|Z").fillet(3)
# Retain the ballast independently from the pack. Blind holes are pilot volumes only.
ballast = box(0, 0, 32, 375, 160, 17).edges("|Z").fillet(4)
for x in (-167, 167):
    for y in (-64, 64):
        deck = deck.cut(hole(x, y, 27, 3.3, 6))
        ballast = ballast.cut(hole(x, y, 31, 2.5, 13))
add("ballast", ballast, STEEL)
# Two bars against the outer faces of the rails, clear of the wheels and of the probe brackets.
bores = [across(x, 48, 3.3, 240) for x in (-120, 0, 90)]
for i in sides:
    bar = box(0, 117 * i, 33, 300, 20, 30).edges("|X").fillet(2)
    for x in (-120, 0, 90):
        # M6 from inside the rail, tapped 15 mm deep in the bar.
        bar = bar.cut(cq.Workplane("XZ", origin=(x, 122 if i > 0 else -107, 48)).circle(2.5).extrude(15))
    add(f"ballast-side{i}", bar, STEEL)
add("pad", box(0, 0, 49, 220, 140, 2), VOL)
add("pack", box(0, 0, 51, 220, 140, 75).edges("|Z").fillet(5), VOL)
add("pi", box(-154, 0, 54, 76, 94, 38), VOL)
bridge = box(150, 0, 112, 76, 216, 6).edges("|Z").fillet(4)
axes = [(x, 462 - sqrt(286**2 - x * x)) for x in (124, 168)]
for i in sides:
    add(f"bus{i}", box(154, 31 * i, 54, 70, 45, 24), VOL)
    y = i * 96
    tube = box(0, y, 32, 380, 20, 30).cut(box(0, y, 34, 382, 16, 26))
    for x in (-174, -60, 54, 124, 176):
        bore = hole(x, y, 27, 3.3, 95)
        deck = deck.cut(bore)
        tube = tube.cut(hole(x, y, 31, 5, 32))
        add(f"spacer{x}_{i}", hole(x, y, 32, 5, 30).cut(bore))
        if x > 100:
            add(f"post{x}_{i}", box(x, y, 62, 20, 20, 50).cut(bore))
            bridge = bridge.cut(bore)
    for bore in bores:
        tube = tube.cut(bore)
    add(f"rail{i}", tube)
    # Flanged cheek, 5 mm web and flange. Bolted, not threaded in the printed part.
    cheek = (
        cq.Workplane("XZ", origin=(0, 59 * i + 2.5, 0))
        .polyline([(112, 118), (188, 118), (188, 245), (170, 251), (112, 219)])
        .close()
        .extrude(5)
    )
    cheek = cheek.union(box(150, 69.5 * i, 118, 76, 26, 5))
    for x, z in axes:
        cheek = cheek.cut(across(x, z, 3.3, 160))
        bore = hole(x, 72 * i, 110, 3.3, 16)
        cheek = cheek.cut(bore)
        bridge = bridge.cut(bore)
    add(f"cheek{i}", cheek)
for x, z in axes:
    add(f"bush{x}", across(x, z, 6, 113).cut(across(x, z, 3.3, 114)))
add("deck", deck)


# One printable gauge: 0.5 mm radial allowance for adjustment under the S1 foot.
def seat(x):
    return 462 - sqrt(309.5**2 - x * x)


saddle = (
    cq.Workplane("XZ", origin=(0, 22, 0))
    .moveTo(114, 118)
    .lineTo(178, 118)
    .lineTo(178, seat(178))
    .threePointArc((146, seat(146)), (114, seat(114)))
    .close()
    .extrude(44)
)
window = box(146, 0, 130, 40, 50, 37).edges("|Y").fillet(8)
saddle = saddle.cut(window)
for x in (122, 170):
    saddle = saddle.cut(hole(x, 0, 117, 2.6, 10))
    bridge = bridge.cut(hole(x, 0, 110, 2.75, 10))
add("bridge", bridge)
add("saddle", saddle, PETG)


# Open-bottom skins. Tangent roof and rounded ends from the existing exterior.
def lid(t):
    def roof(x):
        u = abs(x)
        return 137 - t + (20 * (u / 150) ** 3 if u < 150 else 32 - max(0, 210 - u) ** 2 / 300)

    r = 46 - t
    span = 135 - t
    z = 24 - 5 * (t > 0)
    w = (
        cq.Workplane("XZ", origin=(0, span, 0))
        .moveTo(-325 + t, z)
        .lineTo(-325 + t, 123)
        .threePointArc((-279 - r / sqrt(2), 123 + r / sqrt(2)), (-279, 169 - t))
        .lineTo(-210, 169 - t)
    )
    for end, control in [
        (-150, [(-180, 169 - t)]),
        (0, [(-100, 137 - t), (-50, 137 - t)]),
        (150, [(50, 137 - t), (100, 137 - t)]),
        (210, [(180, 169 - t)]),
    ]:
        w = w.bezier([*control, (end, roof(end))], includeCurrent=True)
    return (
        w.lineTo(279, 169 - t)
        .threePointArc((279 + r / sqrt(2), 123 + r / sqrt(2)), (325 - t, 123))
        .lineTo(325 - t, z)
        .close()
        .extrude(2 * span)
        .edges("|Z")
        .fillet(18 - t)
    )


cover = lid(0).cut(lid(2.4))
for n, (a, b) in enumerate([(-326, -95.25), (-94.75, 94.75), (95.25, 326)]):
    for i in sides:
        add(
            f"cover{n}_{i}",
            cover.intersect(box((a + b) / 2, i * 69.25, 20, b - a, 138, 155)).cut(
                box(150, 0, 110, 82, 130, 100)
            ),
            PETG,
        )


def verify():
    # Intersection of nominal solids, not tolerances, flexure or a full motion sweep.
    bounds = {k: p.val().BoundingBox() for k, p in parts.items()}
    for k, j in combinations(parts, 2):
        a, b = bounds[k], bounds[j]
        if all(
            min(getattr(a, c + "max"), getattr(b, c + "max"))
            - max(getattr(a, c + "min"), getattr(b, c + "min"))
            > 1e-4
            for c in "xyz"
        ):
            overlap = sum(v.Volume() for v in parts[k].intersect(parts[j]).solids().vals())
            assert overlap < 0.01, (k, j, overlap)
    mesh = trimesh.load(ROOT.parent / "s1/s1-petg.stl")
    assert np.abs(mesh.vertices[:, 1]).max() < 56.5
    for x, z in axes:
        # Probe both skins and the internal cavity at the projected cross-bolt axis.
        pts, _, _ = mesh.ray.intersects_location([[x, -70, z - 462]], [[0, 1, 0]])
        y = sorted(pts[:, 1])
        print("S1, X/Z", x, round(z, 2), "Y hits", np.round(y, 2))
        assert len(y) == 4
    for name in parts:
        if materials[name] == PETG:
            bb = bounds[name]
            assert max(bb.xlen, bb.ylen, bb.zlen) < 256
    print(len(parts), "solids, nominal fit checked")


def export():
    assembly = cq.Assembly(name="Nano-S-B01")
    colors = {AL: "#a0b1c2", PETG: "#dbc3a1", STEEL: "#455467", VOL: "#a3c6b6"}
    sums = {m: 0 for m in density}
    with (ROOT / "pieces.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";", lineterminator="\n")
        writer.writerow(
            ["Repère CAO", "Matière ou volume", "X mm", "Y mm", "Z mm", "Masse théorique pleine (g)"]
        )
        for name, p in parts.items():
            m = materials[name]
            vol = p.val().Volume()
            mass = vol * density[m] / 1000
            sums[m] += mass
            bb = p.val().BoundingBox()
            writer.writerow(
                [
                    name,
                    m,
                    *[round(x, 2) for x in (bb.xlen, bb.ylen, bb.zlen)],
                    round(mass, 1) if m != VOL else "",
                ]
            )
            assembly.add(
                p,
                name=name,
                color=cq.Color(
                    *(int(colors[m][j : j + 2], 16) / 255 for j in (1, 3, 5)),
                    0.32 if name.startswith("cover") else 0.7 if m == VOL else 1,
                ),
            )
    print("grams", sums, "saddle", saddle.val().Volume() * 0.00128)
    step = ROOT / "ossature.step"
    assembly.export(str(step))
    step.write_bytes(b"\n".join(line.rstrip() for line in step.read_bytes().splitlines()) + b"\n")
    check = cq.importers.importStep(str(step))
    assert len(check.solids().vals()) == len(parts) and all(v.isValid() for v in check.solids().vals())
    gauge = saddle.translate((-146, 0, -118))
    cq.exporters.export(gauge, str(ROOT / "selle.stl"), tolerance=0.03, angularTolerance=0.08)
    assert trimesh.load(ROOT / "selle.stl").is_volume


if __name__ == "__main__":
    verify()
    export()
