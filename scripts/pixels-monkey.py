"""Seeded Monkey Lives for Pixel's Progress, using the native cart and button tapes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CART = (ROOT / "pico8/pixels-progress/pixels-progress.p8").read_text()
FIXTURE = Path(__file__).with_suffix(".lua").read_text()
PICO8 = os.environ.get("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
CART_ID = hashlib.sha256(CART.encode()).hexdigest()
POLICIES = ("course", "monkey", "climber", "shaker")


def random_buttons(seed, frames):
    rng = random.Random(51000 + seed)
    buttons = []
    while len(buttons) < frames:
        mask = rng.choice([0, 1, 2]) | rng.choice([0, 4, 8, 16, 32, 48])
        buttons.extend([mask] * rng.randint(1, 14) + [0])
    return buttons[:frames]


def play(policy, seed, level, frames, tape=None):
    # Level zero starts a continuous run. Positive levels stop after one room.
    if policy not in POLICIES or any(type(v) is not int for v in (seed, level, frames)):
        raise ValueError("Invalid recording")
    if not (1 <= seed <= 32767 and 0 <= level <= 10 and 1 <= frames <= 12000):
        raise ValueError("Expected seed 1..32767, level 0..10 and frames 1..12000")
    if policy == "monkey" and tape is None:
        tape = random_buttons(seed, frames)
    encoded = "nil"
    if tape is not None:
        if len(tape) != frames or any(type(n) is not int or not 0 <= n < 64 for n in tape):
            raise ValueError("Invalid buttons")
        encoded = '"' + bytes(tape).hex() + '"'
    clean, shaker, single = (str(v).lower() for v in (policy == "course", policy == "shaker", level > 0))
    setup = f"""
local seed,start,limit,tape={seed},{level or 1},{frames},{encoded}
local clean,shaker,single={clean},{shaker},{single}
"""
    with tempfile.TemporaryDirectory(prefix="pixels-monkey-") as tmp:
        path = Path(tmp) / "play.p8"
        path.write_text(CART.replace("__gfx__", setup + FIXTURE + "\n__gfx__", 1))
        result = subprocess.run([PICO8, "-x", path], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, timeout=90)
    lines = result.stdout.splitlines()
    rows = [list(map(int, line.split()[1:])) for line in lines if line.startswith("f ")]
    if result.returncode or "PIXELS MONKEY COMPLETE" not in lines or not rows:
        raise RuntimeError(f"{policy} seed {seed} after {len(rows)} frames\n" + "\n".join(lines[-8:]))
    return dict(cart=CART_ID, policy=policy, seed=seed, level=level, rows=rows)


def replay(record):
    if record["cart"] != CART_ID:
        raise ValueError("Recording belongs to a different cart")
    rows = record["rows"]
    other = play(record["policy"], record["seed"], record["level"], len(rows),
                 [r[0] for r in rows])
    for frame, (a, b) in enumerate(zip(rows, other["rows"], strict=True), 1):
        if a != b:
            raise ValueError(f"Replay diverged on frame {frame}: {a} vs {b}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=(*POLICIES, "paired"), default="course")
    parser.add_argument("--level", type=int, default=0, help="isolate one room (default runs the loop)")
    parser.add_argument("--frames", type=int, default=6000)
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=1)
    parser.add_argument("--output", type=Path, help="new directory for recordings")
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.replay:
        replay(json.loads(args.replay.read_text()))
        print("Verified", args.replay)
        return
    if not 1 <= args.first_seed <= args.first_seed + args.seeds - 1 <= 32767:
        parser.error("choose consecutive seeds in 1..32767")
    dest = args.output or Path(tempfile.mkdtemp(prefix="pixels-lives-"))
    if args.output:
        dest.mkdir(parents=True)
    print("Recordings in", dest, flush=True)
    modes = ("climber", "shaker") if args.mode == "paired" else (args.mode,)
    for seed in range(args.first_seed, args.first_seed + args.seeds):
        for mode in modes:
            record = play(mode, seed, args.level, args.frames)
            path = dest / f"{mode}-{seed}.json"
            path.write_text(json.dumps(record) + "\n")
            replay(record)
            rows = record["rows"]
            clears = [r[1] for r in rows if r[8] == 45]
            _, room, x, y, size, tries, loops, _, _ = rows[-1]
            print(f"{mode} seed {seed} replayed {len(rows)} frames, cleared {clears}, "
                  f"LV{room} ({x},{y}) PX{size} max {max(r[4] for r in rows)} "
                  f"TRY{tries} LOOP{loops+1}", flush=True)
            if mode == "course" and (clears != ([args.level] if args.level else list(range(1, 11)))
                                     or not (loops or room != (args.level or 1))):
                raise SystemExit(f"Course incomplete. See {path}")


if __name__ == "__main__":
    main()
