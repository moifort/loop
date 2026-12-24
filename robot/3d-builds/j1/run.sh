exec uv run --offline --python 3.13 --with numpy --with scipy --with shapely --with pillow --with trimesh --with networkx --with manifold3d --with cadquery==2.7.0 python -B "$@"
