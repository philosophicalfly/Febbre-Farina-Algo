#!/usr/bin/env python3
"""Races on spoilt networks, in containers: lab.py [smoke|matrix|events|attack|all|<case>...] [--jobs 3] [--laps 1]

Each case is a Docker Compose project of its own: a server, a web server for the tracks, and up to three
groups of players (tests/netbot.gd, which is the game's own connection code), each group behind its own
delay, jitter and loss (lag.sh). Results are judged against docs/multiplayer/testing/04-acceptance.md and
kept in net-lab/out/<case>. Build the images first: ./images.sh arm64 latest lab server"""
import argparse
import concurrent.futures
import dataclasses
import json
import math
import os
import platform
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
ARCH = "arm64" if platform.machine() in ("arm64", "aarch64") else "amd64"
CACHE = "/tmp/.local/share/godot/app_userdata/Febbre Farina server/net_tracks"  # user://net_tracks of the players
UPDATING = "THE SERVER IS BEING UPDATED"


def link(rtt, jitter=0, loss=0, more=""):
    """The same half of a round trip on each direction."""
    return "delay %gms %gms loss %g%% %s" % (rtt / 2, jitter / 2, loss / 2, more) if rtt or loss else ""


@dataclasses.dataclass
class Case:
    kind: str
    groups: list  # (players, outgoing netem, incoming netem or None for the same, more netbot options)
    grade: str = None  # whose LIMITS count
    bots: bool = False  # the server's bots fill the grid
    do: callable = None  # what happens to the running race, given the Lab; it may return problems
    check: callable = None  # what else must hold: given the reports, returns problems
    ends: str = None  # what all players read at the end, when it is not the results
    seconds: int = 170  # after which the players give up
    fetch: bool = False  # the players download the tracks; over a bad line that takes longer than the race
    env: dict = dataclasses.field(default_factory=dict)  # server settings


# A race of one lap lasts some 45 s: a single jump reads as 1.4 a minute.
#              own m  others m  jumps/min  taken back  missed %  clock ticks
LIMITS = {"clean": (0.05, 0.2, 0.0, 0.0, 0.1, 1.0),
          "typical": (0.3, 1.0, 2.0, 1.0, 0.5, 1.5),
          "far": (0.8, 2.0, 4.0, 3.0, 2.0, 3.0)}


def script(service, name, *args):
    """Compose's words for running a test script of the game in a player's container."""
    return ["exec", "-T", service, "godot", "--headless", "--path", "/app", "-s", "res://tests/%s.gd" % name, "--", "--server", "server:7400", *args]


def three(players, out, back=None, more=""):
    share = [players // 3 + (1 if i < players % 3 else 0) for i in range(3)]
    return [(n, out, back, more) for n in share if n]


# ---------------------------------------------------------------- what happens to a running race

def cut_all(seconds):
    def do(lab):
        for service in lab.players:
            lab.lag(service, "loss 100%")
        time.sleep(seconds)
        for service, (_, out, back, _) in zip(lab.players, lab.case.groups):
            lab.lag(service, out, back)
    return do


def signal_server(name):
    def do(lab):
        lab.compose("exec", "-T", "server", "pkill", "-" + name, "-x", "godot")
    return do


def drain(lab):
    lab.compose("kill", "-s", "TERM", "server")


def attack(mode):
    def do(lab):
        code = open(os.path.join(lab.dir, "code")).read().strip()
        done = lab.compose(*script("c", "attack", "--mode", mode, "--seconds", "20", "--code", code))
        with open(os.path.join(lab.dir, "attack.log"), "w") as f:
            f.write(done.stdout + done.stderr)
        said = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
        return said[0]["problems"] if said else ["the attack did not run"]
    return do


# the limits of a real server (server/config.gd), which the other cases lift
REAL = {"PER_ADDRESS": "20", "ROOMS_PER_MINUTE": "5", "RACES_PER_ADDRESS": "2", "LAPS": "2"}


def came_back(times):
    return lambda reports: [] if sum(map(sum, (r["back"] for r in reports))) == times else ["came back: %s" % [r["back"] for r in reports]]


def watched(reports):
    return [] if sum(r["watched"] for r in reports) == 1 else ["the late one did not watch"]


def near_ones_smooth(reports):
    """04-acceptance.md promises nothing beyond 150 ms; those nearer must not suffer from the far ones."""
    near = [r for r in reports if max(r["rtt_ms"]) < 150]
    return ["%.2f jumps a minute at %.0f ms" % (r["snaps_per_min"], max(r["rtt_ms"])) for r in near if r["snaps_per_min"] > LIMITS["typical"][2]]


TYPICAL = link(80, 10, 1)
ROUGH = link(100, 10, 2)
CASES = {
    "clean": Case("smoke", [(1, "", None, ""), (1, "", None, "")], "clean"),
    "typical": Case("smoke", three(8, TYPICAL), "typical", fetch=True),
    "far": Case("smoke", three(8, link(150, 30, 3)), "far"),
    "lan": Case("matrix", three(8, link(30, 2)), "typical"),
    "typical-full": Case("matrix", three(8, TYPICAL), "typical", bots=True),
    "two-and-bots": Case("matrix", three(2, TYPICAL), "typical", bots=True),
    "sixteen-players": Case("matrix", three(16, TYPICAL), "typical"),
    "bad": Case("matrix", three(8, link(250, 30, 5))),
    "burst": Case("matrix", three(8, link(80, 10).replace("loss 0%", "loss 2.5% 50%"))),
    "reorder": Case("matrix", three(8, link(80, 30, 0, "reorder 10% 50% duplicate 1%")), "far"),
    "asymmetric": Case("matrix", [(1, "delay 20ms 5ms loss 0.5%", "delay 80ms 5ms loss 0.5%", "")] * 2),
    "mixed-world": Case("matrix", [(6, link(30, 10, 1), None, ""), (5, link(100, 10, 1), None, ""), (5, link(220, 10, 1), None, "")], check=near_ones_smooth),
    "pile-up": Case("matrix", three(16, link(100, 10, 1), None, "--ram")),
    "over-limit": Case("matrix", three(4, link(400, 60, 10))),
    "crash-and-return": Case("events", [(2, ROUGH, None, ""), (2, ROUGH, None, "--vanish 8")], check=came_back(1)),
    "link-ends": Case("events", [(2, ROUGH, None, ""), (2, ROUGH, None, "--cut 8")], check=came_back(1)),
    "host-leaves": Case("events", [(2, ROUGH, None, "--leave 8"), (2, ROUGH, None, "")]),
    "late-joiner": Case("events", [(2, ROUGH, None, ""), (1, ROUGH, None, "--late 8")], check=watched),
    "slow-pc": Case("events", [(2, ROUGH, None, ""), (1, ROUGH, None, "--slow 15")], check=came_back(0)),
    "cut-2s": Case("events", three(4, ROUGH), do=cut_all(2), check=came_back(0)),
    "cut-20s": Case("events", three(4, ROUGH), do=cut_all(20), check=came_back(4)),
    "drain": Case("events", three(4, ROUGH, more="--stay"), do=drain, ends=UPDATING),
    "server-dies": Case("events", three(4, ROUGH), do=signal_server("KILL"), ends="THE ROOM IS GONE"),
    "server-hangs": Case("events", three(4, ROUGH), do=signal_server("STOP"), ends="THE ROOM IS GONE"),
    **{"attack-" + mode: Case("attack", [(4, TYPICAL, None, ""), (4, TYPICAL, None, "")], "typical", do=attack(mode), env=REAL)
       for mode in ("junk", "flood", "silent", "places", "steal")},
}


class Lab:
    def __init__(self, name, laps):
        self.name, self.case = name, CASES[name]
        self.players = ["a", "b", "c"][:len(self.case.groups)]
        self.dir = os.path.realpath(os.path.join(OUT, name))
        self.docker = ["docker", "compose", "-p", "ff-" + name, "-f", os.path.join(HERE, "compose.yml")]
        self.env = dict(os.environ, OUT=self.dir, **{"LAPS": str(laps), **self.case.env}, DOCKER_DEFAULT_PLATFORM="linux/" + ARCH)

    def compose(self, *args):
        return subprocess.run([*self.docker, *args], env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True)

    def lag(self, service, out, back=None):
        done = self.compose("exec", "-T", service, "lag.sh", out, out if back is None else back)
        if done.returncode:
            raise RuntimeError("lag.sh: " + done.stderr)

    def log(self):
        return self.compose("logs", "--no-log-prefix", "server").stdout

    def run(self):
        os.makedirs(self.dir, exist_ok=True)
        for name in os.listdir(self.dir):  # the folder stays: Docker still holds the one of the last run
            os.remove(os.path.join(self.dir, name))
        try:
            up = self.compose("up", "-d", "server", "files", *self.players, *(["c"] if self.case.kind == "attack" else []))
            if up.returncode:
                return ["compose: " + up.stderr[-300:]], ""
            for service, (_, out, back, _) in zip(self.players, self.case.groups):
                if not self.case.fetch:
                    self.compose("exec", "-T", service, "sh", "-c", "mkdir -p '%s' && cp /srv/tracks/algo_* '%s'" % (CACHE, CACHE))
                self.lag(service, out, back)
            return self.race()
        finally:
            with open(os.path.join(self.dir, "server.log"), "w") as f:
                f.write(self.log())
            self.compose("down", "-t", "1")

    def race(self):
        total = sum(g[0] for g in self.case.groups)
        bots, problems = [], []
        for i, (service, (count, _, _, more)) in enumerate(zip(self.players, self.case.groups)):
            command = script(service, "netbot", "--count", str(count), "--name", service.upper(), "--expect", str(total),
                             "--seconds", str(self.case.seconds), "--code-file", "/out/code", "--report", "/out/%s.json" % service, *more.split())
            if i == 0:
                command += ["--create", *(["--bots"] if self.case.bots else [])]
            log = open(os.path.join(self.dir, service + ".log"), "w")
            bots.append(subprocess.Popen([*self.docker, *command], env=self.env, stdin=subprocess.DEVNULL, stdout=log, stderr=log))
        if self.case.do:
            while '"event":"race"' not in self.log() and bots[0].poll() is None:
                time.sleep(0.5)
            time.sleep(12)
            problems = self.case.do(self) or []
        for bot in bots:
            bot.wait()
        more, line = self.judge(self.log())
        return problems + more, line

    # ------------------------------------------------------------ the verdict

    def judge(self, log):
        case, problems = self.case, []
        reports = []
        for service in self.players:
            text = open(os.path.join(self.dir, service + ".log"), errors="replace").read()
            if "SCRIPT ERROR" in text:
                problems.append("script error in %s.log" % service)
            path = os.path.join(self.dir, service + ".json")
            if os.path.exists(path):
                reports.append(json.load(open(path)))
            else:
                problems.append("no report from " + service)
        if "SCRIPT ERROR" in log:
            problems.append("script error in server.log")
        if not reports:
            return problems, ""
        rows = [json.loads(line) for line in log.splitlines() if line.startswith("{")]
        if case.ends:
            for r in reports:
                if len(r["closed"]) != r["players"] or not all(why.startswith(case.ends) for why in r["closed"]):
                    problems.append("ended with %s" % (r["closed"] or r["status"]))
            if case.ends == UPDATING and not all(r["races"] == 1 for r in reports):
                problems.append("the race did not finish before the server stopped")
        elif not all(r["ok"] for r in reports) or any(r["results"] != reports[0]["results"] for r in reports):
            problems.append("no common result: %s" % [(r["races"], r["closed"], r["status"]) for r in reports])
        if case.check:
            problems += case.check(reports)

        clock = sorted(abs(tick - tick_at(rows, unix)) for r in reports for unix, tick in r["samples"])
        clock95 = clock[int(0.95 * (len(clock) - 1))] if clock else math.nan
        worst = {key: max(r[key] for r in reports) for key in
                 ("own_p95_m", "near_p95_m", "other_p95_m", "snaps_per_min", "cancelled_crashes", "down_kb_s", "replay_ms_p99", "margin_ticks")}
        missed = max([r["missed_inputs"] * 100 for r in rows if "missed_inputs" in r] or [math.nan])
        tick99 = max([r["tick_ms_p99"] for r in rows if r.get("ticks")] or [math.nan])
        if case.grade:
            own, others, jumps, taken, miss, off = LIMITS[case.grade]
            for what, value, most in (("own error", worst["own_p95_m"], own), ("others' error", worst["near_p95_m"], others),
                                      ("jumps a minute", worst["snaps_per_min"], jumps), ("crashes taken back", worst["cancelled_crashes"], taken),
                                      ("missed inputs %", missed, miss), ("clock error", clock95, off), ("KB/s down", worst["down_kb_s"], 15.0)):
                if not value <= most:
                    problems.append("%s %.2f (limit %g)" % (what, value, most))
        if not case.ends and not tick99 < 5.0:
            problems.append("server tick p99 %.1f ms" % tick99)
        rtts = sorted(x for r in reports for x in r["rtt_ms"] if x > 0)
        return problems, ("rtt %s ms | error p95 own %.2f near %.2f all %.2f m | jumps/min %.2f | crashes taken back %.2f | missed %.2f %% | clock %.1f | lead %.0f | "
                          "replay p99 %.1f ms | down %.1f KB/s | server p99 %.1f ms"
                          % ("%.0f-%.0f" % (rtts[0], rtts[-1]) if rtts else "-", worst["own_p95_m"], worst["near_p95_m"], worst["other_p95_m"], worst["snaps_per_min"],
                             worst["cancelled_crashes"], missed, clock95, worst["margin_ticks"], worst["replay_ms_p99"], worst["down_kb_s"], tick99))


def tick_at(rows, unix):
    """The server's tick at that time, from the nearest of its own reports (clocks are set now and then)."""
    near = min((r for r in rows if r.get("event") == "stats"), key=lambda r: abs(r["unix"] - unix), default=None)
    return near["tick"] + (unix - near["unix"]) * 90.0 if near else math.nan


def fill_pool(size=6):
    """Generated tracks for all cases, made once and kept in a volume."""
    run = ["docker", "run", "--rm", "--platform", "linux/" + ARCH, "-v", "ff-lab-tracks:/srv/tracks", "ff-tools"]
    subprocess.run(["docker", "volume", "create", "ff-lab-tracks"], check=True, capture_output=True)
    subprocess.run(run + ["python3", "/tools/trackpool.py", "--out", "/srv/tracks", "--size", str(size), "--once"], check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*", default=["smoke"])
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--laps", type=int, default=1)
    args = ap.parse_args()
    names = [n for n, c in CASES.items() if "all" in args.what or c.kind in args.what or n in args.what]
    if not names:
        sys.exit("no such case; there are: " + ", ".join(CASES))
    fill_pool()
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        runs = {pool.submit(Lab(name, args.laps).run): name for name in names}
        for run in concurrent.futures.as_completed(runs):
            problems, line = run.result()
            failed += bool(problems)
            print("%-17s %s\n                  %s" % (runs[run], "ok" if not problems else "FAIL: " + "; ".join(problems), line), flush=True)
    print("%d cases, %d failed" % (len(names), failed))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
