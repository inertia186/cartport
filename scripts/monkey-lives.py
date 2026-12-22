"""Play and replay Oubliette through native PICO-8 inputs. No shipping cart edits."""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from pico8_check_cart import check_cart

ROOT = Path(__file__).resolve().parents[1]
CART = (ROOT / "pico8/oubliette/oubliette.p8").read_text()
FIXTURE = Path(__file__).with_suffix(".lua").read_text()
PICO8 = os.environ.get("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
CART_ID = hashlib.sha256(CART.encode()).hexdigest()
# Each input fits in two hex characters in the temporary cart.
MAX_INPUTS = 8192
FIELDS = ("state floor turns x y direction hp level xp potions keys gold food "
          "shield notches monsters items cursor shield_loss broken killer message").split()
LOCKS = ("chest_key", "last_key_chest", "grate_key", "chest_break", "grate_break")


def random_inputs(seed, limit):
    """Short holds, sometimes with a second button. Never consume game RNG."""
    rng = random.Random(51000 + seed)
    for _ in range(limit):
        mask = 1 << rng.randrange(6)
        if rng.randrange(4) == 0:
            mask |= 1 << rng.randrange(6)
        yield mask | (rng.randrange(4) << 6)


def play(seed, limit, policy, inputs, destination):
    # Only validated integers and hex from a saved recording enter Lua.
    if type(seed) is not int or not 1 <= seed <= 32767 or not 0 <= limit <= MAX_INPUTS:
        raise ValueError("Invalid seed or input count")
    tape = "nil"
    if inputs is not None:
        if len(inputs) != limit or any(type(n) is not int or not 1 <= n <= 255 or n & 63 == 0
                                      for n in inputs):
            raise ValueError("Invalid input tape")
        tape = '"' + bytes(inputs).hex() + '"'
    setup = f'local game_seed,limit,policy,tape={seed},{limit},"{policy}",{tape}\n'
    with tempfile.TemporaryDirectory(prefix="monkey-cart-") as tmp:
        cart = Path(tmp) / "monkey.p8"
        cart.write_text(check_cart(CART, setup + FIXTURE))
        try:
            proc = subprocess.run([PICO8, "-x", cart], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=60)
            output, failed = proc.stdout, proc.returncode != 0
        except subprocess.TimeoutExpired as exc:
            output, failed = exc.stdout or b"", True

    lines = output.decode(errors="replace").splitlines()
    buttons = [int(line[6:]) for line in lines if line.startswith("input ")]
    events = [line[6:] for line in lines if line.startswith("event ")]
    # Record the press before updating so even a failing input is recoverable.
    # The first event is always the title-screen Z tap.
    record = dict(cart_sha256=CART_ID, seed=seed, policy=policy,
                  inputs=buttons[1:], events=events,
                  locks=[line[5:] for line in lines if line.startswith("lock ")])
    if destination:
        destination.write_text(json.dumps(record) + "\n")
    if (failed or "MONKEY COMPLETE" not in lines or buttons[:1] != [16]
            or len(events) != len(buttons) or len(events) > limit + 1
            or (len(events) < limit + 1 and not events[-1].startswith("dead "))):
        detail = "\n".join(lines[-8:])
        raise RuntimeError(f"Native run failed at seed {seed}, input {len(buttons)-1}\n{detail}")
    return record


def replay(record):
    if record["cart_sha256"] != CART_ID:
        raise ValueError("Recording belongs to a different Oubliette cart")
    inputs = record["inputs"]
    actual = play(record["seed"], len(inputs), "replay", inputs, None)
    for i, (expected, observed) in enumerate(zip_longest(record["events"], actual["events"])):
        if expected != observed:
            raise ValueError(f"Replay diverged at input {i}\nexpected {expected}\nobserved {observed}")
    if actual["inputs"] != inputs:
        raise ValueError("Replay did not consume the recorded inputs")
    if "locks" in record and record["locks"] != actual["locks"]:
        raise ValueError("Replay diverged on lock actions")


def summarize(record):
    rows = [dict(zip(FIELDS, event.split(" ", len(FIELDS)-1), strict=True))
            for event in record["events"]]
    last = rows[-1]
    result = {k: int(last[k]) for k in (
        "floor", "turns", "hp", "level", "gold", "shield_loss", "potions", "food", "keys", "notches")}
    for field in ("potions", "food", "keys"):
        result[field + "_spent"] = sum(max(0, int(a[field]) - int(b[field]))
                                       for a, b in zip(rows, rows[1:]))
    result["notches_broken"] = int(last["broken"])
    if "locks" in record:
        counts = Counter(record["locks"])
        result.update({key: counts[key] for key in LOCKS})
    result["notches_thrown"] = sum(int(a["notches"]) > int(b["notches"]) and a["state"] == "play"
                                   for a, b in zip(rows, rows[1:]))
    # A potion can skip floors or take the player back up.
    result["visited_floors"] = sorted({int(row["floor"]) for row in rows})
    return dict(result, seed=record["seed"], policy=record["policy"],
                inputs=len(record["inputs"]), killer=last["killer"],
                outcome="death" if last["state"] == "dead" else "limit")


def report(policy, results):
    n = len(results)
    deepest = max(r["visited_floors"][-1] for r in results)
    reached = {f: sum(f in r["visited_floors"] for r in results)
               for f in range(1, max(25, deepest)+1)}
    deaths = Counter(r["killer"] for r in results if r["outcome"] == "death")
    print(f"{policy}  {n} verified runs, {sum(r['inputs'] for r in results)} inputs, "
          f"{deaths.total()} deaths, {n-deaths.total()} at limit, deepest floor {deepest}")
    print("  Reached  " + "  ".join(f"F{f} {reached[f]}/{n} ({reached[f]/n:.1%})"
                                    for f in (2, 6, 15, 25)), flush=True)
    return dict(reached=reached, percent={f: 100 * count / n for f, count in reached.items()},
                deaths=deaths, runs=results)


def compare(left_dir, left_policy, right_dir, right_policy):
    """Read completed runs, including runs from another revision. Never replay across carts."""
    def load(directory, policy):
        summary = json.loads((directory / "summary.json").read_text())
        runs = summary["policies"][policy]["runs"]
        by_seed = {run["seed"]: run for run in runs}
        if not by_seed or len(by_seed) != len(runs):
            raise ValueError(f"Missing or duplicate seeds for {policy}")
        return summary, by_seed

    left, baseline = load(left_dir, left_policy)
    right, candidate = load(right_dir, right_policy)
    if left["limit"] != right["limit"] or baseline.keys() != candidate.keys():
        raise ValueError("Paired runs require identical seed sets and input limits")

    def read(directory, policy, summary, run):
        seed = run["seed"]
        path = directory / f"{policy}-{seed}.json"
        record = json.loads(path.read_text())
        if (record["seed"] != seed or record["policy"] != policy
                or record["cart_sha256"] != summary["cart_sha256"]
                or len(record["inputs"]) != run["inputs"]
                or len(record["events"]) != len(record["inputs"]) + 1):
            raise ValueError(f"Recording does not match its summary: {path}")
        return record

    pairs = []
    for seed in sorted(baseline):
        base, trial = baseline[seed], candidate[seed]
        a = read(left_dir, left_policy, left, base)
        b = read(right_dir, right_policy, right, trial)
        # Input 1 follows the title tap (event 0). An event can change before a decision.
        first_input = next((i for i, (x, y) in enumerate(zip_longest(a["inputs"], b["inputs"]), 1)
                            if x != y), None)
        first_event = next((i for i, (x, y) in enumerate(zip_longest(a["events"], b["events"]))
                            if x != y), None)
        delta = max(trial["visited_floors"]) - max(base["visited_floors"])
        pairs.append(dict(seed=seed, first_input=first_input, first_event=first_event,
                          depth_delta=delta, left=base, right=trial))

    deeper = sum(p["depth_delta"] > 0 for p in pairs)
    shallower = sum(p["depth_delta"] < 0 for p in pairs)
    tied = len(pairs) - deeper - shallower
    identical = sum(p["first_input"] is None and p["first_event"] is None for p in pairs)
    print(f"{left_policy} -> {right_policy}  {len(pairs)} pairs by deepest floor: "
          f"{deeper} deeper, {tied} tied, {shallower} shallower")
    print(f"  {identical} pairs had identical inputs and events")
    totals = {}
    for key in (*LOCKS, "notches_broken", "gold"):
        if all(key in p[side] for p in pairs for side in ("left", "right")):
            totals[key] = [sum(p[side][key] for p in pairs) for side in ("left", "right")]
            print(f"  {key}  {totals[key][0]} -> {totals[key][1]}")
    return dict(left_policy=left_policy, right_policy=right_policy, limit=left["limit"],
                left_cart=left["cart_sha256"], right_cart=right["cart_sha256"],
                deeper=deeper, tied=tied, shallower=shallower, identical=identical,
                totals=totals, pairs=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--replay", type=Path, help="verify one saved JSON recording")
    action.add_argument("--compare", nargs=4, metavar=("LEFT_DIR", "LEFT_POLICY", "RIGHT_DIR", "RIGHT_POLICY"),
                        help="compare two saved batches without running PICO-8")
    action.add_argument("--mode", choices=("monkey", "curious", "survival", "greedy", "paired", "all"),
                        default="all", help="paired runs between and greedy on the same seeds")
    parser.add_argument("--healing", choices=("between", "early", "both"), default="both",
                        help="Survival Monkey's potion rule")
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=1, help="number of consecutive game seeds")
    parser.add_argument("--limit", type=int, default=2048, help="input budget per run, excluding start")
    parser.add_argument("--output", type=Path, help="new directory for recordings (default: temporary)")
    args = parser.parse_args()
    if args.replay:
        try:
            record = json.loads(args.replay.read_text())
            replay(record)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
            raise SystemExit(f"{args.replay}: {exc}") from exc
        print(f"Verified {args.replay}  {len(record['inputs'])} inputs")
        return
    if not (1 <= args.first_seed <= args.first_seed + args.seeds - 1 <= 32767):
        parser.error("select one or more seeds in 1..32767")
    if not 1 <= args.limit <= MAX_INPUTS:
        parser.error(f"--limit must be in 1..{MAX_INPUTS}")
    if args.compare:
        a, base, b, trial = args.compare
        try:
            comparison = compare(Path(a), base, Path(b), trial)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SystemExit(f"Cannot compare recordings: {exc}") from exc
    if args.output:
        if args.output.exists():
            parser.error("--output requires a new directory to protect existing recordings")
        args.output.mkdir(parents=True)
        output = args.output
    else:
        output = Path(tempfile.mkdtemp(prefix="monkey-lives-"))
    print(f"Results in {output}", flush=True)

    if args.compare:
        (output / "comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")
        return

    policies = []
    if args.mode in ("all", "monkey"):
        policies.append("monkey")
    if args.mode in ("all", "curious"):
        policies.append("curious")
    if args.mode in ("all", "survival"):
        policies.extend(("between", "early") if args.healing == "both" else [args.healing])
    if args.mode == "paired":
        policies.append("between")
    if args.mode in ("all", "greedy", "paired"):
        policies.append("greedy")
    summary = dict(cart_sha256=CART_ID, limit=args.limit, policies={})
    for policy in policies:
        results = []
        for seed in range(args.first_seed, args.first_seed + args.seeds):
            dest = output / f"{policy}-{seed}.json"
            inputs = list(random_inputs(seed, args.limit)) if policy == "monkey" else None
            try:
                record = play(seed, args.limit, policy, inputs, dest)
                replay(record)
                results.append(summarize(record))
            except Exception as exc:
                raise SystemExit(f"{dest}: {exc}") from exc
        summary["policies"][policy] = report(policy, results)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    if "between" in policies and "greedy" in policies:
        comparison = compare(output, "between", output, "greedy")
        (output / "comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")


if __name__ == "__main__":
    main()
