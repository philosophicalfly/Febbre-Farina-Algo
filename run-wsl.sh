#!/bin/sh
# Runs the game under WSL: OpenGL through D3D12 on the GPU, drawing on its own thread
# (more than doubles the frame rate there), sound through WSLg's PulseAudio.
# GODOT=/path/to/godot overrides the engine.
dir=$(dirname "$(readlink -f "$0")")
godot=${GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64}
export GALLIUM_DRIVER=d3d12 mesa_glthread=true
command -v nvidia-smi >/dev/null && export MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA
exec "$godot" --path "$dir/game" --rendering-driver opengl3 --rendering-method gl_compatibility \
	--render-thread separate --audio-driver PulseAudio "$@"
