#!/usr/bin/env python3
"""Builds the game for players: build_game.py [windows] [macos] [linux] (all three without a name).

Exports the game with the server's DOMAIN from settings.env inside, puts the track generator with a small
Python of its own beside it, and leaves one .zip for each system in game/export. Everything it needs is
fetched from the official places once, checked, and kept in net-lab/.cache. Needs the Godot editor (GODOT=path,
or `godot` on the PATH). The macOS build has to be made on a Mac, which signs it."""
import glob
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
TEMPLATES = ("https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/Godot_v4.7.2-stable_export_templates.tpz",
             "ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079")


class System(NamedTuple):
    program: str  # what Godot exports
    generator: str  # the folder the track generator goes into
    processors: list
    library: str  # of the generator, in native/bin
    template: str


SYSTEMS = {
    "windows": System("Febbre Farina.exe", "generator", ["x86_64"], "windows-x86_64.dll", "windows_release_x86_64.exe"),
    "macos": System("Febbre Farina.app", "Febbre Farina.app/Contents/Resources/generator", ["arm64", "x86_64"], "macos-*.dylib", "macos.zip"),
    "linux": System("febbre-farina.x86_64", "generator", ["x86_64"], "linux-x86_64.so", "linux_release.x86_64"),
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


def add_generator(system, folder, processors, library):
    os.makedirs(os.path.join(folder, "native", "bin"))
    for part in ("", "world"):
        os.makedirs(os.path.join(folder, part), exist_ok=True)
        for name in os.listdir(os.path.join(TOOLS, part)):
            if name.endswith(".py"):
                shutil.copy(os.path.join(TOOLS, part, name), os.path.join(folder, part))
    for part in ("kit", "tracks"):
        shutil.copytree(os.path.join(TOOLS, "models", part), os.path.join(folder, "models", part))
    # what the World Tour is built from: the draws, the places and the names
    shutil.copy(os.path.join(TOOLS, "world", "draws.json"), os.path.join(folder, "world"))
    for name in ("WORLD_TOUR.md", "world_tour/dataset/tracks.json"):
        os.makedirs(os.path.dirname(os.path.join(folder, "world", "docs", name)), exist_ok=True)
        shutil.copy(os.path.join(HERE, "..", "docs", name), os.path.join(folder, "world", "docs", name))
    for path in glob.glob(os.path.join(TOOLS, "native", "bin", library)):
        shutil.copy(path, os.path.join(folder, "native", "bin"))
    with open(os.path.join(HERE, "python-parts.json")) as f:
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
        add_generator(system, os.path.join(folder, parts.generator), parts.processors, parts.library)
        pack(system, folder)


if __name__ == "__main__":
    main()
