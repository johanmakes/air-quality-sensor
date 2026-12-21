#!/bin/bash
# usage: go.sh FINISH MODE VIEW NAME SAMPLES RX RY
set -e
cd /home/user/w
FINISH=$1 MODE=$2 VIEW=$3 OUT=x BLEND=/home/user/w/out/$4.blend blender -b --python scripts/scene.py 2>&1 | grep -E "Traceback|Error|SAVED|line [0-9]" | grep -v "^Error: Build" || true
/home/user/w/venv/bin/python scripts/render.py /home/user/w/out/$4.blend /home/user/w/out/$4.png $5 $6 $7 2>&1 | grep -E "Traceback|Error|WROTE" || true
