#!/bin/sh
# ./rendu.sh in.npz out.jpg duo|haut|epaule|socle|pli [samples] [scale] [cable colour]
exec uv run -q --no-project --python 3.13 --with bpy --with pillow python -W ignore "$(dirname "$0")/givre_rendu.py" "$@"
