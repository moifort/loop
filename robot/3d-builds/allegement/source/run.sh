#!/bin/sh
exec uv run --no-project --python 3.13 --with numpy --with scipy --with trimesh --with manifold3d --with networkx --with shapely --with rtree --with matplotlib --with fast-simplification --with pyvista --with cadquery python "$@"
