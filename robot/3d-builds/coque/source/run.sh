#!/bin/sh
# needs the working copy of the prototype, robot/archives/prototype-20261225 (not in git)
D="$(cd "$(dirname "$0")" && pwd)"; N=$D/../../../archives/prototype-20261225; export PYTHONPATH=$N/w:$D PROJ=${PROJ:-$N/neuf/project}
exec uv run -q --no-project --python 3.13 --with numpy --with scipy --with trimesh --with manifold3d --with networkx --with shapely --with rtree --with scikit-image --with matplotlib --with fast-simplification --with pyvista --with scikit-fmm --with pillow python -W ignore "$@"
