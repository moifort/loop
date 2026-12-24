exec timeout 110 uv run -q --python 3.13 --with numpy --with scipy --with networkx --with trimesh --with manifold3d --with pillow --with mapbox-earcut python "$@"
