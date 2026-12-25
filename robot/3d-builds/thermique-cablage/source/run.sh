#!/bin/sh
cd "$(dirname "$0")"; exec env OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTHONWARNINGS=ignore PROJ=${PROJ:-/Users/thibaut/Code/loop/robot/archives/thermique-20261225/live2/project} uv run -q --no-project --python 3.13 --with numpy --with scipy --with trimesh --with manifold3d --with networkx --with shapely --with rtree --with matplotlib --with fast-simplification --with pyvista python "$@"
