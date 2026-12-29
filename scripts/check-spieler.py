"""Compile the example stories and drive their native PICO-8 input loops."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from spieler import DEMOS, ENGINE, EXAMPLES, cartridge, compile_story

PICO8 = os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
HELPERS = """
local key=-1
function btnp(i) return key==i end
function tap(k)
 key=k
 _update()
 key=-1
 _draw()
end
function ticks(n)
 for i=1,n do
  _update()
  if i%8==0 then flip() end
 end
 _draw()
end
_init()
_draw()
"""
FINISH = """
printh("SPIELER PASS")
_init=nil _update=nil _draw=nil
"""


class SpielerTests(unittest.TestCase):
    def test_sources(self):
        paths = [EXAMPLES / f for f in DEMOS["ride"]]
        for order in (paths, reversed(paths)):
            ride = compile_story(order)
            self.assertEqual(ride["entities"]["window"]["frames"]["open"], 17)
            kitchen = ride["rooms"]["kitchen"]
            period, pc = kitchen["timers"][0]
            self.assertEqual(period, 180)
            self.assertEqual(ride["code"][pc-1], ["show", "kid", "idle", 8, 80])
        for demo in DEMOS:
            cart = cartridge(demo)
            self.assertEqual(cart.count(ENGINE.read_text()), 1)
            self.assertEqual(cart, cartridge(demo))

    def test_bad_sources(self):
        bank, kitchen = [EXAMPLES / f for f in DEMOS["ride"]]
        source = kitchen.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "broken.spiel"
            for before, after, reason in (
                ("show window open", "show window opne", "window.opne"),
                ("on open window", "on wave window", "duplicate handler"),
                ("wait kid", "wait ghost", "missing placement"),
                ("go riverbank", "go attic", "invalid transition"),
                ("clear wave_pending", "go riverbank", "invalid transition"),
                ("emit boat_passes", "emit typo", "unpaired events"),
                ("at 48 24", "at 121 24", "0..120"),
                ("on look window", "on look window\n    else", "unmatched else"),
                ("    play player", "     play player", "bad indentation"),
                ("all i can see", "ALL I CAN SEE", "lowercase dialogue"),
                ("on look window", "on gaze_intently window", "verb exceeds"),
            ):
                with self.subTest(after=after):
                    story.write_text(source.replace(before, after))
                    with self.assertRaisesRegex(ValueError, rf"broken.spiel:\d+: .*{reason}"):
                        compile_story([bank, story])

    def native(self, demo, checks):
        code, gfx = cartridge(demo).split("__gfx__", 1)
        with tempfile.TemporaryDirectory(prefix="spieler-") as tmp:
            path = Path(tmp) / f"{demo}.p8"
            path.write_text(code + HELPERS + checks + FINISH + "__gfx__" + gfx)
            result = subprocess.run([PICO8, "-x", path], capture_output=True, timeout=30)
            output = (result.stdout + result.stderr).decode(errors="replace")
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("SPIELER PASS", output.splitlines(), output)

    def test_ride(self):
        self.native("ride", """
assert(s.room=="riverbank" and s.frame.window=="idle","first view")
tap(1) tap(4)
assert(s.room=="kitchen" and s.target=="window","upstairs")
tap(3) tap(4)
assert(s.task.pages[1][1]=="all i can see is me waving.","closed")
tap(4)
ticks(s.timers[1].left-1)
assert(s.stage.kid.hidden,"early boat")
ticks(1)
assert(not s.stage.kid.hidden and s.stage.kid.x==8,"arrival")
ticks(52)
assert(not s.task and s.stage.kid.hidden and not s.flags.waved_back,"no reply")
tap(2) tap(4)
assert(s.frame.window=="open","open")
tap(3) tap(4) tap(4)
assert(s.flags.wave_pending and s.stage.player.anim,"two waves")
ticks(s.timers[1].left+20)
assert(s.stage.kid.x==48 and s.stage.kid.anim and not s.flags.wave_pending,"reply started")
ticks(19)
assert(s.stage.kid.anim and not s.flags.waved_back,"wait for last frame")
ticks(1)
assert(s.flags.waved_back and not s.stage.kid.anim,"reply complete")
ticks(32)
assert(not s.task and s.stage.kid.hidden,"departure")
ticks(s.timers[1].left+20)
assert(not s.stage.kid.anim,"only one reply")
ticks(32)
tap(4)
assert(s.flags.wave_pending,"queued again")
tap(1) tap(4)
assert(s.room=="riverbank" and not s.flags.wave_pending and #s.timers==0,"cleanup")
tap(4)
assert(s.task.pages[1][1]=="i can smell the pie from","shared window")
tap(4) tap(1) tap(4)
assert(s.timers[1].left==180 and s.flags.waved_back and s.frame.window=="open","new visit")
_init()
assert(not s.flags.waved_back and s.frame.window=="idle","new game")
""")

    def test_station(self):
        self.native("station", """
tap(4) tap(3)
assert(s.task.cursor==2,"option")
ticks(s.timers[1].left)
assert(s.task.speaker=="announcer" and s.saved.cursor==2,"interrupt")
tap(4) tap(4)
assert(s.task.cursor==2 and not s.saved,"choice restored")
tap(4)
assert(s.task.pages[1][1]=="which way are you facing?","branch")
tap(4) tap(1) tap(4)
assert(s.bag.claim_ticket and not visible("claim_ticket"),"pick up")
tap(5)
assert(s.item=="claim_ticket" and s.target=="porter","apply")
tap(4)
assert(not s.bag.claim_ticket and not s.bag.suitcase,"ticket handed over")
ticks(s.timers[1].left+300)
assert(s.task.speaker=="porter" and s.timers[1].due,"line cannot be interrupted")
tap(4)
assert(s.task.speaker=="announcer" and not s.bag.suitcase,"at line break")
tap(4) tap(4)
assert(s.task.speaker=="porter" and s.bag.suitcase and not s.saved,"resumed")
tap(4)
assert(not s.task and #s.inventory==1 and s.inventory[1]=="suitcase","exactly once")
tap(5) tap(4)
assert(s.task.pages[1][1]=="i'll need a better idea.","fallback")
tap(4) tap(4) tap(4)
assert(s.task.pages[1][1]=="you're holding it.","inventory test")
""")


if __name__ == "__main__":
    unittest.main()
