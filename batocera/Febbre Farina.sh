#!/bin/bash
# Febbre Farina, run from source with Godot 4.7.2 (game code based on an MIT project: see game/LICENSE)
GAMEDIR="/userdata/roms/ports/FebbreFarina"
export HOME=/userdata/system
export SDL_JOYSTICK_HIDAPI_XBOX=0
cd "$GAMEDIR"
exec "$GAMEDIR/engine/Godot_v4.7.2-stable_linux.x86_64" --path "$GAMEDIR/game" --fullscreen > "$GAMEDIR/febbrefarina.log" 2>&1
