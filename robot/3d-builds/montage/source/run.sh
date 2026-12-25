#!/bin/sh
# PROJ = full 3D Builds project folder, W = folder with commun.py (see archives/montage-20261225)
A=${A:-/Users/thibaut/Code/loop/robot/archives/montage-20261225}
exec env PROJ=${PROJ:-$A/neuf/project} CACHE=${CACHE:-$A/cache} PYTHONPATH=$A/w OMP_NUM_THREADS=2 uv run -q --no-project --python 3.13 --with numpy --with scipy --with trimesh --with manifold3d --with networkx --with fast-simplification --with pyvista --with pillow --with scikit-image python -W ignore "$@"
