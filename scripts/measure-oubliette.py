"""Measure Oubliette hills in native PICO-8. See game-specs/oubliette/HILLS.md."""
import argparse
from pathlib import Path
import plistlib
import re
import subprocess
import tempfile

from pico8_check_cart import check_cart


ROOT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/PICO-8.app/Contents")
CART = (ROOT / "pico8/oubliette/oubliette.p8").read_text()


def run(fixture, *, full=False):
    with tempfile.TemporaryDirectory(prefix="oubliette-measure-") as tmp:
        path = Path(tmp) / "measure.p8"
        if full:
            path.write_text(CART.replace("__gfx__", fixture + "\n__gfx__", 1))
        else:
            path.write_text(check_cart(CART, fixture + """
printh("MEASURE COMPLETE")
_init=nil _draw=nil _update60=nil
"""))
        try:
            result = subprocess.run(
                [APP / "MacOS/pico8", "-x", path], stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=5 if full else 90,
            )
            output = result.stdout.decode()
        except subprocess.TimeoutExpired as error:
            # PICO-8 stays open after printing its token-limit diagnostic.
            if not full:
                raise
            output = (error.stdout or b"").decode()
        if not full and (result.returncode or "MEASURE COMPLETE" not in output.splitlines()):
            raise RuntimeError(output)
        return output


def render(*, check=False):
    output = run("""
_init()
state="play"
for seed=1,64 do
 srand(seed) floor_n=1+(seed%4)*3 new_floor()
 for i=1,4 do
  dir=i view_dirty=true _draw()
  flip()
  view_dirty=true _draw()
  local cpu=stat(1)
  printh("draw "..seed.." "..floor_n.." "..dir.." "..cpu.." "..(cpu<.5 and "ok" or "over"))
 end
end
""")
    rows = [line.split() for line in output.splitlines() if line.startswith("draw ")]
    if [(int(s), int(f), int(d)) for _, s, f, d, _, _ in rows] != [
        (s, 1 + (s % 4) * 3, d) for s in range(1, 65) for d in range(1, 5)
    ]:
        raise RuntimeError("Incomplete or changed draw corpus")
    misses = [row for row in rows if row[-1] != "ok"]
    for _, seed, floor, direction, cpu, _ in misses:
        print(f"seed {seed} floor {floor} {'NESW'[int(direction)-1]} cpu {cpu}")
    print(f"Warm draws below 0.5: {len(rows) - len(misses)}/256")
    if check:
        if misses:
            raise SystemExit("Warm dungeon views exceeded the CPU budget")
        print("OUBLIETTE PASS: all 256 warm dungeon views below half CPU budget")


def listen():
    output = run("""
_init()
for facing=1,4 do
 for t=0,6 do
  for angle=1,(t==0 and 1 or 3) do
   srand(7) new_run() fill_map() px=9 py=9 dir=facing
   items={} mons={} prisoner=nil
   local v=dirs[(facing+angle-1)%4+1]
   for j=0,3 do set_cell(9+v[1]*j,9+v[2]*j,tiles.floor) end
   if t>0 then add(mons,{x=9+v[1]*3,y=9+v[2]*3,t=t,hp=6,mhp=6,atk=2,wake=0}) end
   open_actions()
   local listen
   for a in all(action_list) do
    if a.n=="listen" then listen=a.run end
   end
   state="play" listen()
   assert(turns==1 and hp==26 and food==3 and dir==facing and px==9 and py==9)
   if t>0 then assert(mons[1].x==9+v[1]*2 and mons[1].y==9+v[2]*2) end
   printh("cue "..facing.." "..t.." "..angle.." "..(msg_t>0 and msg or ""))
  end
 end
end
""")
    cardinal = ["north", "east", "south", "west"]
    relative = ["ahead", "right", "behind", "left"]
    directions = set(cardinal + relative)
    expected = [(f, t, a) for f in range(1, 5) for t in range(7)
                for a in range(1, 4 if t else 2)]
    rows = [line.split(" ", 4) for line in output.splitlines() if line.startswith("cue ")]
    if [(int(f), int(t), int(a)) for _, f, t, a, _ in rows] != expected:
        raise RuntimeError("Incomplete or changed Listen corpus")
    score = 0
    for (f, t, a), row in zip(expected, rows):
        message = row[-1].lower().strip()
        if not t:
            if message not in ("", "listen...", "silence", "silence."):
                raise RuntimeError(f"Unexpected empty corridor cue facing {f}: {message}")
            continue
        target = cardinal[(f - 1 + a) % 4]
        words = set(re.findall(r"[a-z]+", message)) & directions
        if words and words <= {target, relative[a]}:
            score += 1
        else:
            print(f"facing {cardinal[f-1]} species {t} expected {target}: {message}")
    print(f"Directional cues: {score}/72 (4 quiet controls passed)")


def tokens(*, check=False):
    # Each assignment costs three tokens. Force a diagnostic on the unpruned
    # cart, then subtract only the known padding. No test callbacks are added.
    padding = 1000
    output = run("\n" + "x=1\n" * padding, full=True)
    match = re.search(r"program too large\s+(\d+) / 8192 tokens", output)
    if not match:
        raise RuntimeError(f"No native token count: {output}")
    used = int(match[1]) - 3 * padding
    free = 8192 - used
    print(f"Cartridge tokens: {used}/8192 used, {free} free")
    if check:
        reserve = 672  # See feature spending in HILLS.md.
        if free < reserve:
            raise SystemExit(f"Oubliette has fewer than {reserve} free tokens. Record intentional spending in HILLS.md.")
        print(f"OUBLIETTE PASS: at least {reserve} free cartridge tokens")


if __name__ == "__main__":
    measures = {
        "listen": listen, "render": render, "tokens": tokens,
        "check-render": lambda: render(check=True),
        "check-tokens": lambda: tokens(check=True),
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measure", choices=measures)
    args = parser.parse_args()
    with (APP / "Info.plist").open("rb") as info:
        version = plistlib.load(info)["CFBundleShortVersionString"]
    print(f"PICO-8 {version}")
    measures[args.measure]()
