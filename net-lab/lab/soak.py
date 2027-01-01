#!/usr/bin/env python3
"""A server under steady use: soak.py [--minutes 60]

Two shards, a track pool that replaces every track raced, and four players' groups that race again and
again on a rough line, some of them crashing, losing the link, leaving or coming late; now and then an
attack. Memory and disk must stay flat, every room must go, and nothing may write a script error."""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import threading
import time

import lab

TROUBLE = ["", "--vanish 8", "--cut 8", "--leave 8", "--late 8", "--slow 5", "--ram"]
ROUGH = lab.ROUGH


class Soak(lab.Lab):
    def __init__(self):
        lab.CASES["soak"] = lab.Case("soak", [(2, ROUGH, None, "")] * 3, env={"SHARDS": "2", "TRACKS": "ff-lab-soak", "RACED": "/srv/raced", "PER_ADDRESS": "20"})
        super().__init__("soak", 1)
        self.races = {"ok": 0, "not": 0}

    def play(self, service, until):
        while time.time() < until:
            trouble = random.choice(TROUBLE)
            done = self.compose(*lab.script(service, "netbot", "--count", "2", "--create", "--bots",
                                            "--expect", "2", "--seconds", "240", *trouble.split()))
            self.races["ok" if done.returncode == 0 else "not"] += 1
            if done.returncode or "SCRIPT ERROR" in done.stdout + done.stderr:
                with open(os.path.join(self.dir, "failed.log"), "a") as f:
                    f.write("== %s %s\n%s\n%s\n" % (time.strftime("%T"), trouble, done.stdout[-1500:], done.stderr[-1500:]))

    def attack(self, until):
        while time.time() < until - 240:
            time.sleep(200)
            mode = random.choice(["junk", "flood", "silent", "places"])
            self.compose(*lab.script("c", "attack", "--mode", mode, "--seconds", "20"))

    def sample(self):
        """[resident MB of each server process, MB of track files, rooms]"""
        rss = self.compose("exec", "-T", "server", "sh", "-c", "for p in $(pgrep -x godot); do grep VmRSS /proc/$p/status; done").stdout
        disk = self.compose("exec", "-T", "server", "du", "-sm", "/srv/tracks").stdout
        rows = [json.loads(x) for x in self.compose("logs", "--no-log-prefix", "--tail", "60", "server").stdout.splitlines() if '"stats"' in x]
        return [round(sum(int(x) for x in re.findall(r"(\d+) kB", rss)) / 1024, 1), int(disk.split()[0]), sum(r["rooms"] for r in rows[-2:])]

    def soak(self, minutes):
        subprocess.run(["docker", "volume", "create", "ff-lab-soak"], check=True, capture_output=True)
        pool = subprocess.run(["docker", "run", "-d", "--rm", "--platform", "linux/" + lab.ARCH, "-v", "ff-lab-soak:/srv/tracks", "-v", "ff-lab-raced:/srv/raced", "ff-tools", "python3",
                               "/tools/trackpool.py", "--out", "/srv/tracks", "--size", "4", "--raced", "/srv/raced"],
                              check=True, capture_output=True, text=True).stdout.strip()
        os.makedirs(self.dir, exist_ok=True)
        open(os.path.join(self.dir, "failed.log"), "w").close()
        samples = []
        try:
            self.compose("up", "-d", "server", "files", "a", "b", "c")
            for service in "ab":
                self.lag(service, ROUGH)
            until = time.time() + minutes * 60
            jobs = [threading.Thread(target=self.play, args=(s, until)) for s in "aabb"] + [threading.Thread(target=self.attack, args=(until,))]
            for job in jobs:
                job.start()
            while any(job.is_alive() for job in jobs):
                time.sleep(30)
                samples.append(self.sample())
            time.sleep(120)  # held seats and empty rooms run out
            samples.append(self.sample())
            log = self.log()
        finally:
            with open(os.path.join(self.dir, "server.log"), "w") as f:
                f.write(self.log())
            json.dump(samples, open(os.path.join(self.dir, "samples.json"), "w"))
            self.compose("down", "-t", "1")
            subprocess.run(["docker", "stop", "-t", "1", pool], capture_output=True)
            subprocess.run(["docker", "volume", "rm", "ff-lab-soak", "ff-lab-raced"], capture_output=True)
        third = max(1, len(samples) // 3)
        early, late = (sum(s[0] for s in part) / len(part) for part in (samples[third:2 * third] or samples, samples[-third:]))
        print("races ok %d, not %d | memory MB: start %.0f, middle third %.0f, last third %.0f, highest %.0f | tracks MB: highest %d | rooms left %d | hangs %d"
              % (self.races["ok"], self.races["not"], samples[0][0], early, late, max(s[0] for s in samples), max(s[1] for s in samples), samples[-1][2],
                 log.count("starting it again")))
        good = late < early * 1.1 and samples[-1][2] == 0 and "SCRIPT ERROR" not in log and "again" not in log and self.races["not"] == 0
        print("ok" if good else "FAIL")
        return good


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--minutes", type=float, default=60)
    sys.exit(0 if Soak().soak(ap.parse_args().minutes) else 1)
