#!/bin/sh
# needs the working copy of the prototype, robot/archives/prototype-20261225 (not in git)
cd "$(dirname "$0")"; N=$PWD/../../../archives/prototype-20261225; export PYTHONPATH=$N/w PROJ=${PROJ:-$N/neuf/project}
exec uv run -q --no-project --python 3.13 --with numpy --with scipy --with trimesh --with manifold3d --with networkx --with shapely --with rtree --with fast-simplification --with pyvista --with pillow python -W ignore "$@"
