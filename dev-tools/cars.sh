#!/bin/bash
# build + render + comparison sheet for the given car ids (all by default)
cd /userdata/roms/ports/FebbreFarina/game
T=/userdata/system/febbre-farina-tools
$T/blender/blender-4.2.9-linux-x64/blender --background --factory-startup --python tools/febbre/build_italians.py -- "$@" --render $T/renders 2>&1 | grep -E '^\[built\]|Error|Traceback|File "|line [0-9]'
