#!/bin/zsh
# Runs a Blender script without the Blender app: tools/bl.sh script.py [args]
exec uv run --no-project --python 3.13 --with "bpy==5.3.1" python "$@"
