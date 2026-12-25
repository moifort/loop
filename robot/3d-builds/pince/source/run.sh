#!/bin/sh
exec uv run -q --no-project --python 3.13 --with numpy --with scipy --with networkx --with trimesh --with manifold3d --with shapely --with mapbox-earcut --with pyvista --with pillow --with rtree --with embreex --with matplotlib --with fast-simplification --with cadquery --with pyamg --with scikit-image --with mujoco==3.17.0 python "$@"
