"""Record and replay Spieler Monkey Lives in native PICO-8."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from spieler import DEMOS, ENGINE, EXAMPLES, cartridge, parse

DRIVER = ENGINE.with_name("spieler-lives.lua")
PICO8 = os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
BUTTONS = ("left", "right", "up", "down", "z", "x")
MAX_TICKS = 4096


def lives(path):
    """Compile test-only SPIEL into button masks and end-of-tick observations."""
    routes = {}
    for life in parse([path]):
        life.require(len(life.words) == 2 and life.words[0] == "life", "expected life NAME")
        name = life.name(life.words[1])
        life.require(name not in routes and name != "monkey", "duplicate or reserved life")
        inputs, checks = [], []
        for line in life.children:
            line.require(not line.children, "unexpected block")
            match line.words:
                case ["tap", *keys] if keys:
                    line.require(len(set(keys)) == len(keys) and set(keys) <= set(BUTTONS),
                                 "expected distinct buttons")
                    inputs.extend((sum(1 << BUTTONS.index(k) for k in keys), 0))
                case ["wait", ticks, "ticks"]:
                    inputs.extend([0] * line.number(ticks, MAX_TICKS))
                case ["expect", *fields, value] if len(fields) in (1, 2):
                    line.require(inputs, "expect needs an earlier input or wait")
                    checks.append([len(inputs), ".".join(fields), value, line.where])
                case _:
                    line.require(False, "expected tap, wait or expect")
            line.require(len(inputs) <= MAX_TICKS, "life too long")
        life.require(checks, "life needs an expectation")
        routes[name] = inputs, checks
    if not routes:
        raise ValueError(f"{path}: no lives")
    return routes


def monkey(seed, frames):
    # Keep the input stream independent of the cartridge's random draws.
    rng = random.Random(51000 + seed)
    tape = []
    while len(tape) < frames:
        mask = 1 << rng.randrange(6)
        if rng.randrange(4) == 0:
            mask |= 1 << rng.randrange(6)
        tape.extend([mask] * rng.randint(1, 6) + [0] * rng.randint(1, 4))
    return tape[:frames]


def play(cart, seed, inputs, states):
    if type(seed) is not int or not 1 <= seed <= 32767:
        raise ValueError("Expected seed 1..32767")
    if (not isinstance(inputs, list) or not 1 <= len(inputs) <= MAX_TICKS
            or any(type(m) is not int or not 0 <= m < 64 for m in inputs)):
        raise ValueError("Invalid button tape")
    code, art = cart.replace("\r\n", "\n").split("\n__gfx__\n", 1)
    setup = f'\nlocal seed,tape={seed},"{bytes(inputs).hex()}"\n'
    code += setup + DRIVER.read_text()
    if len(code.split("__lua__\n", 1)[1]) > 65535:
        raise ValueError("Test cart exceeds the PICO-8 source budget")
    with tempfile.TemporaryDirectory(prefix="spieler-life-") as tmp:
        path = Path(tmp) / "life.p8"
        path.write_text(code + "\n__gfx__\n" + art)
        try:
            proc = subprocess.run([PICO8, "-x", path], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=90)
            output, failed = proc.stdout, proc.returncode != 0
        except subprocess.TimeoutExpired as exc:
            output, failed = exc.stdout or b"", True
    lines = output.decode(errors="replace").splitlines()
    for line in lines:
        if line.startswith("life "):
            _, tick, buttons, *fields = line.split()
            i = len(states)
            if i >= len(inputs) or int(tick) != i + 1 or int(buttons) != inputs[i]:
                raise RuntimeError(f"Input mismatch on tick {i + 1}")
            states.append(dict(field.split("=", 1) for field in fields))
    if failed or "spieler lives complete" not in lines or len(states) != len(inputs):
        raise RuntimeError(f"Seed {seed} failed after {len(states)} ticks\n" + "\n".join(lines[-5:]))


def replay(cart, record):
    if record["cart_sha256"] != hashlib.sha256(cart.encode()).hexdigest():
        raise ValueError("Recording belongs to a different Spieler cartridge")
    actual = []
    play(cart, record["seed"], record["inputs"], actual)
    expected = record["states"]
    if len(expected) != len(actual):
        raise ValueError("Recording has an incomplete state trace")
    for tick, (before, after) in enumerate(zip(expected, actual), 1):
        if before != after:
            raise ValueError(f"Replay diverged on tick {tick}\nexpected {before}\nobserved {after}")
    for tick, key, value, where in record["checks"]:
        if type(tick) is not int or not 1 <= tick <= len(actual):
            raise ValueError("Invalid checkpoint tick")
        got = actual[tick-1].get(key)
        if got != value:
            raise ValueError(f"{where}: tick {tick} expected {key}={value}, got {got}")


def record_life(path, cart, demo, name, seed, inputs, checks):
    record = dict(cart_sha256=hashlib.sha256(cart.encode()).hexdigest(), demo=demo,
                  life=name, seed=seed, inputs=inputs, checks=checks, states=[])
    # Preserve the tape even if the first native run crashes or times out.
    with path.open("x") as out:
        json.dump(record, out)
    try:
        play(cart, seed, inputs, record["states"])
    finally:
        path.write_text(json.dumps(record, sort_keys=True) + "\n")
    replay(cart, record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--demo", choices=DEMOS)
    target.add_argument("--cart", type=Path, help="a compiled Spieler .p8")
    parser.add_argument("--lives", type=Path, help="test-only .spiel file for one cart")
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=1, help="number of random lives per cart")
    parser.add_argument("--frames", type=int, default=360, help="ticks per random life")
    parser.add_argument("--output", type=Path, help="new directory for recordings")
    parser.add_argument("--replay", type=Path, help="verify a saved life")
    args = parser.parse_args()
    if args.replay:
        record = json.loads(args.replay.read_text())
        demo = record["demo"]
        if not args.cart and demo not in DEMOS:
            parser.error("supply the original compiled cart with --cart")
        cart = args.cart.read_bytes().decode() if args.cart else cartridge(args.demo or demo)
        replay(cart, record)
        print("Verified", args.replay)
        return
    if args.lives and not (args.demo or args.cart):
        parser.error("--lives requires --demo or --cart")
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    if not 1 <= args.frames <= MAX_TICKS or not seeds or not 1 <= seeds[0] <= seeds[-1] <= 32767:
        parser.error(f"choose seeds within 1..32767 and frames within 1..{MAX_TICKS}")
    dest = args.output or Path(tempfile.mkdtemp(prefix="spieler-lives-"))
    if args.output:
        dest.mkdir(parents=True)
    print("Recordings in", dest, flush=True)
    demos = [args.demo] if args.demo or args.cart else DEMOS
    for demo in demos:
        cart = args.cart.read_bytes().decode() if args.cart else cartridge(demo)
        suite = args.lives or (EXAMPLES / f"{demo}.lives.spiel" if demo else None)
        routes = lives(suite) if suite else {}

        def run(name, seed, inputs, checks):
            path = dest / f"{demo or 'cart'}-{name}-{seed}.json"
            print(path.name, end=" ", flush=True)
            result = record_life(path, cart, demo, name, seed, inputs, checks)
            rooms = sorted({state["room"] for state in result["states"]})
            print(f"replayed {len(inputs)} ticks, rooms {', '.join(rooms)}, {len(checks)} checks")

        for name, (inputs, checks) in routes.items():
            run(name, args.first_seed, inputs, checks)
        for seed in seeds:
            run("monkey", seed, monkey(seed, args.frames), [])


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(str(exc))
