# Febbre Farina

90s-style arcade racing in twenty-four Italian cars: a World Tour of 21 countries and 63 tracks, championship, quick
race, time trial and online, for one to four players on a screen. Outside the World Tour the
circuits are generated on the machine (Python 3 with numpy and Pillow), and you can save and name them. Made for Batocera (Intel HD 620, 1280x720).

## Folders
- `game/`: the Godot 4.7.2 project. How it all works: `game/FEBBRE_FARINA_GUIDE.md`.
- `batocera/`: Ports launcher, pad hotkey file and menu artwork.
- `dev-tools/`: the helper scripts the guide names (car checks, track check) and `publish.py`.
- `net-lab/`: builds the downloads, tests and deploys the online server.
- `site/`: the website. How to change and deploy it: `site/README.md`.
- `docs/`: the track generator, online play and the World Tour.

Everything needed to run the game is here except the engine. The generated models, tracks and
sounds are included, so no Blender or Python is needed to build it; their generators are in
`game/tools/` if you want to change them.

## Run on a Mac
With Godot 4.7.2 (`GODOT` is the program inside `Godot.app`, `Contents/MacOS/Godot`), once:
`$GODOT --headless --path game --import`. Then `$GODOT --path game`. New tracks need Python 3 with numpy and Pillow.

## Run under WSL
`./run-wsl.sh` (needs `libpulse0` for sound, and the Godot 4.7.2 engine in `~/.local/opt/godot/`, or
`GODOT=/path/to/godot`). Run the import once first: `godot --headless --path game --import`.
The resolution is chosen in Settings; native is the default.

## Install on Batocera
1. Copy `game/` to `/userdata/roms/ports/FebbreFarina/game/`.
2. Download the engine and unzip it into `/userdata/roms/ports/FebbreFarina/engine/`:
   https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip
3. Import once: `engine/Godot_v4.7.2-stable_linux.x86_64 --headless --path game --import`
4. Copy the two `Febbre Farina.sh*` files from `batocera/` to `/userdata/roms/ports/`, and the
   images to `/userdata/roms/ports/images/`.

Do not clone this repository inside `roms/ports`: Batocera would list the launcher copy as a folder.

## Credits
Built on an MIT-licensed Godot project by Summer Engine: see `game/LICENSE`.

## History
This repository starts from the finished game of 28 December 2026. What came before is in `Febbre-Farina`.
