#!/usr/bin/env python3
"""Copy the game into the git working folder (a clone of REMOTE), commit and push it (dulwich: Batocera has no git).

    venv/bin/python publish.py "commit message" [--no-push]
"""
import os
import shutil
import sys

from dulwich import porcelain
from dulwich.repo import Repo

PORTS = "/userdata/roms/ports"
TOOLS = "/userdata/system/febbre-farina-tools"
OUT = "/userdata/system/febbre-farina-algo-repo"  # never inside roms/ports: its .sh would be listed as a game
REMOTE = "git@github.com:philosophicalfly/Febbre-Farina-Algo.git"
KEY = "/userdata/system/.ssh/febbre_farina_github"
AUTHOR = b"philosophicalfly <philosophicalfly@users.noreply.github.com>"
TRAILER = ""


def sync():
    for d in ("game", "batocera", "dev-tools"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    # caches, test drivers, and leftovers of the original project that nothing loads
    skip = shutil.ignore_patterns(".godot", "__pycache__", "_sc", "*.tmp", "*.log", "hanami*", "momiji*",
                                  "DelaGothic*", "YujiSyuku*", "ZenMaru*", "OFL-*")
    shutil.copytree(f"{PORTS}/FebbreFarina/game", f"{OUT}/game", ignore=skip)
    os.makedirs(f"{OUT}/batocera/images")
    for n in ("Febbre Farina.sh", "Febbre Farina.sh.keys"):
        shutil.copy2(f"{PORTS}/{n}", f"{OUT}/batocera/{n}")
    for n in ("cover", "logo", "screenshot"):
        shutil.copy2(f"{PORTS}/images/febbre-farina-{n}.png", f"{OUT}/batocera/images/")
    os.makedirs(f"{OUT}/dev-tools")
    # only the helpers the guide names
    for n in ("cars.sh", "faces.py", "rearcmp.py", "trackcheck.py", "gaps.py", "gapsheet.py"):
        shutil.copy2(f"{TOOLS}/scripts/{n}", f"{OUT}/dev-tools/{n}")
    shutil.copy2(__file__, f"{OUT}/dev-tools/publish.py")


def commit(message):
    repo = Repo(OUT)
    status = porcelain.status(OUT, untracked_files="all")
    gone = [p.decode() if isinstance(p, bytes) else p for p in status.unstaged]
    new = [p.decode() if isinstance(p, bytes) else p for p in status.untracked]
    paths = [p for p in set(gone + new)]
    if paths:
        repo.get_worktree().stage(paths)
    staged = porcelain.status(OUT).staged
    if not any(staged.values()):
        print("nothing new to commit")
        return
    sha = porcelain.commit(OUT, message=(message + TRAILER).encode(), author=AUTHOR, committer=AUTHOR)
    print("committed", sha.decode()[:10], {k: len(v) for k, v in staged.items()})


def push():
    os.environ["GIT_SSH_COMMAND"] = f"dbclient -y -i {KEY}"
    porcelain.push(OUT, REMOTE, b"refs/heads/main:refs/heads/main")
    print("pushed to", REMOTE)


if __name__ == "__main__":
    sync()
    commit(sys.argv[1] if len(sys.argv) > 1 else "Update Febbre Farina")
    if "--no-push" not in sys.argv:
        push()
