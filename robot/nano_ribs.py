"""Geometry shared by the Nano cutaway and the print comparisons.
Run with: uv run --with shapely --with scipy --with trimesh --with mapbox-earcut python nano_ribs.py OUTPUT_DIR
"""

import sys
from math import cos, radians, sin
from pathlib import Path

from shapely import LineString, Polygon


def point(r, angle):
    return r * cos(radians(angle)), r * sin(radians(angle))


def arc(start, end):
    n = round((end - start) * 2)
    return Polygon(
        [
            point(r, start + (end - start) * i / n)
            for r, indices in [(309, range(n + 1)), (213, range(n, -1, -1))]
            for i in indices
        ]
    )


def lattice(start, end, n, wall, rib, radius):
    # Offset a continuous zigzag and fillet the roots of the resulting windows.
    base = arc(start, end)
    nodes = [point(213 if i % 2 == 0 else 309, start + i * (end - start) / n) for i in range(n + 1)]
    void = base.buffer(-wall).difference(LineString(nodes).buffer(rib / 2))
    holes = void.buffer(-radius).buffer(radius) if radius else void
    part = base.difference(holes).simplify(0.015)
    assert part.is_valid and part.geom_type == "Polygon" and len(part.interiors) == n + 1
    return part


designs = {
    "straight": (3, 2.4, 2.0, 0),
    "organic": (3, 2.4, 2.0, 7),
    "light": (2, 2.4, 2.0, 10),
    "slim": (3, 2.0, 1.6, 7),
    "stiff": (2, 3.2, 2.0, 10),
}


if __name__ == "__main__":
    import trimesh

    folder = Path(sys.argv[1]) / "STL"
    folder.mkdir(exist_ok=True, parents=True)
    for name in ["reference", *designs]:
        shape = arc(-17.625, 17.625) if name == "reference" else lattice(-17.625, 17.625, *designs[name])
        m = trimesh.creation.extrude_polygon(shape, 112, engine="earcut")
        assert m.is_volume and m.body_count == 1 and abs(m.volume - shape.area * 112) < 0.01
        m.apply_translation(-m.bounds[0])
        m.export(folder / (name + ".stl"))
        print(name, m.extents, m.volume * 0.00128)
