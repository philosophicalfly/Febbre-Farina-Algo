#!/usr/bin/env python3
"""Builds the game for players: build_game.py [windows] [macos] [linux] (all three without a name).

Exports the game with the server's DOMAIN from settings.env and the track generator inside, puts a small Python
for that beside it, and leaves one .zip for each system in game/export. Everything it needs is
fetched from the official places once, checked, and kept in net-lab/.cache. Needs the Godot editor (GODOT=path,
or `godot` on the PATH). The macOS build has to be made on a Mac, which signs it."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path
from typing import NamedTuple

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "game")
CACHE = os.path.join(HERE, ".cache")
OUT = os.path.join(GAME, "export")
TOOLS = os.path.join(GAME, "tools", "febbre")
PARTS = os.path.join(HERE, "python-parts.json")
TEMPLATES = ("https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/Godot_v4.7.2-stable_export_templates.tpz",
             "ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079")


class System(NamedTuple):
    program: str  # what Godot exports
    generator: str  # the folder its Python goes into
    processors: list
    template: str


SYSTEMS = {
    "windows": System("Febbre Farina.exe", "generator", ["x86_64"], "windows_release_x86_64.exe"),
    "macos": System("Febbre Farina.app", "Febbre Farina.app/Contents/Resources/generator", ["arm64", "x86_64"], "macos.zip"),
    "linux": System("febbre-farina.x86_64", "generator", ["x86_64"], "linux_release.x86_64"),
}


def fetch(url, digest):
    """The file at `url`, from the cache or checked against its SHA-256 or SHA-512."""
    path = os.path.join(CACHE, digest[:16] + "-" + os.path.basename(url).replace("%2B", "+"))
    if not os.path.exists(path):
        print("fetching", os.path.basename(path), flush=True)
        os.makedirs(CACHE, exist_ok=True)
        got = hashlib.new("sha256" if len(digest) == 64 else "sha512")
        with urllib.request.urlopen(url) as web, open(path + ".part", "wb") as f:
            while block := web.read(1 << 20):
                got.update(block)
                f.write(block)
        if got.hexdigest() != digest:
            sys.exit("%s is not the file it should be" % url)
        os.rename(path + ".part", path)
    return path


def template(name):
    path = os.path.join(CACHE, "templates", name)
    if not os.path.exists(path):
        with zipfile.ZipFile(fetch(*TEMPLATES)) as z:
            z.extract("templates/" + name, CACHE)
        os.chmod(path, 0o755)


def generator_files():
    """(file, name in the archive) of everything the generator needs but its Python."""
    for folder, kinds in (("", "*.py"), ("world", "*.py"), ("world", "draws.json"), ("models/kit", "**/*"), ("models/tracks", "**/*"), ("native/bin", "*")):
        for path in sorted(Path(TOOLS, folder).glob(kinds)):
            if path.is_file():
                yield path, str(path.relative_to(TOOLS))
    for name in ("WORLD_TOUR.md", "world_tour/dataset/tracks.json"):  # the places and the names of the World Tour
        yield os.path.join(HERE, "..", "docs", name), "world/docs/" + name


def pack_generator(path):
    """Into the game's own data, so that it always fits the game: an update brings both."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for source, name in generator_files():
            z.write(source, name)


def base():
    """What an update cannot bring: a build with another one must be downloaded whole."""
    with open(os.path.join(GAME, "project.godot"), "rb") as project, open(PARTS, "rb") as parts:
        return hashlib.sha256(project.read() + parts.read() + TEMPLATES[1].encode()).hexdigest()[:16]


def add_python(system, folder, processors):
    os.makedirs(folder)
    with open(PARTS) as f:
        parts = json.load(f)
    for processor in processors:
        python, *packages = (fetch(p["url"], p["sha256"]) for p in parts["%s-%s" % (system, processor)])
        with tarfile.open(python) as t:
            t.extractall(folder, [m for m in t if not m.name.startswith("python/share/")], filter="tar")  # manuals and terminals
        home = os.path.join(folder, "python-" + processor)
        os.rename(os.path.join(folder, "python"), home)
        library_dir = os.path.join(home, "Lib") if system == "windows" else os.path.join(home, "lib", "python3.13")
        for package in packages:
            with zipfile.ZipFile(package) as z:
                z.extractall(os.path.join(library_dir, "site-packages"))
        for unused in ("test", "idlelib", "tkinter", "turtledemo", "ensurepip", "site-packages/pip"):
            shutil.rmtree(os.path.join(library_dir, unused), ignore_errors=True)
        for tests in list(Path(library_dir, "site-packages").rglob("tests")):
            shutil.rmtree(tests, ignore_errors=True)


def pack(system, folder):
    name = os.path.join(OUT, "FebbreFarina-%s.zip" % system)
    if os.path.exists(name):
        os.remove(name)
    if system == "macos":
        app = os.path.join(folder, SYSTEMS[system].program)
        subprocess.run(["codesign", "--force", "--deep", "--sign", "-", app], check=True)  # the generator came after Godot signed it
        subprocess.run(["ditto", "-c", "-k", "--keepParent", app, name], check=True)
    else:
        subprocess.run(["zip", "-qry", name, "."], cwd=folder, check=True)  # keeps links and what may be run
    print("%s   %.0f MB" % (os.path.relpath(name), os.path.getsize(name) / 1e6), flush=True)


def domain():
    """DOMAIN of settings.env, as the shell reads it."""
    script = ". ./settings.env && printf %s \"$DOMAIN\""
    name = subprocess.run(["bash", "-c", script], cwd=HERE, capture_output=True, text=True).stdout
    return name or sys.exit("set DOMAIN in net-lab/settings.env first (see settings.env.example)")


def main():
    systems = sys.argv[1:] or list(SYSTEMS)
    if not set(systems) <= set(SYSTEMS):
        sys.exit(__doc__)
    if "macos" in systems and sys.platform != "darwin":
        sys.exit("the macOS build has to be made on a Mac")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, ".gdignore"), "w").close()  # the editor must not take the builds for assets
    godot = os.environ.get("GODOT", "godot")
    if not os.path.exists(os.path.join(GAME, "server.crt")):
        sys.exit("run deploy.sh first: it makes the certificate the game knows the server by")
    with open(os.path.join(GAME, "server_address.txt"), "w") as f:
        f.write("dtls://%s\n" % domain())
    made = {"base.txt": lambda path: Path(path).write_text(base()), "generator.zip": pack_generator}
    try:
        for name, make in made.items():
            make(os.path.join(GAME, name))
        subprocess.run([godot, "--headless", "--path", GAME, "--import"], check=True, capture_output=True)
        for system in systems:
            parts = SYSTEMS[system]
            template(parts.template)
            folder = os.path.join(OUT, system)
            shutil.rmtree(folder, ignore_errors=True)
            os.makedirs(folder)
            print("exporting for", system, flush=True)
            run = subprocess.run([godot, "--headless", "--path", GAME, "--export-release", system, os.path.join(folder, parts.program)], capture_output=True, text=True)
            if run.returncode or not os.path.exists(os.path.join(folder, parts.program)):
                sys.exit(run.stdout[-3000:] + run.stderr[-3000:])
            add_python(system, os.path.join(folder, parts.generator), parts.processors)
            pack(system, folder)
    finally:  # only the builds have them
        for name in made:
            Path(GAME, name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
