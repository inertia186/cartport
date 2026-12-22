"""Run Analysis Mode input and progression checks in PICO-8."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "pico8/oscillarium/oscillarium.p8").read_text()
code, assets = source.split("__sfx__")
checks = r'''
local key
function btn(i) return key==i end
btnp=btn
function sfx() end
function frame(k)
 key=k
 _update60()
end
function tap(k)
 frame(k)
 frame()
end

-- Pick Low, highlight High, then back out to area selection.
tap(4) tap(1)
_draw()
assert(pget(2,80)==11 and pget(34,80)==10,"picked and active cards")
assert(pget(3,90)==7,"white trace on picked card")
tap(5)
_draw()
assert(pget(73,48)==1 and pget(75,48)==11,"picked label on dark background")
tap(5) tap(0) tap(4)
flip()

-- Every ordered pair, including pressing the same component twice.
local answers={"12","35","42","14","62","57","36","87"}
for p=1,8 do
 for i=1,8 do
  for j=1,8 do
   solved={} total=0
   new_target(p)
   cursor=i tap(4)
   cursor=j tap(4)
   if answers[p]==i..j or answers[p]==j..i then
    assert(solved[p] and total==1 and right_t==89,"correct pair")
    frame(4) frame(5)
    assert(cur==p and #pick==2 and mode=="comp","confirmation lock")
    for tick=1,87 do frame(4) end
    frame(4)
    assert(cur==p%8+1 and #pick==0 and cursor==1,"advance with z held")
    frame()
   else
    assert(cur==p and total==0 and #pick==0,"reset selection")
    assert((wrong_t>0)==(i!=j),"wrong pair vs undo")
   end
  end
 end
 flip()
end

-- Browse, wrap, solve out of order, revisit, then finish on exhibit 7.
function browse(dir)
 tap(5) tap(2) tap(4)
 assert(mode=="top","focus target")
 tap(dir)
 tap(5) tap(5)
 assert(mode=="comp" and #pick==0,"resume picking")
end
function solve()
 for i in all(puzzles[cur].ans) do cursor=i tap(4) end
 _draw()
 for tick=1,89 do frame() end
 assert(#pick==0 and right_t==0,"confirmation ended")
end
solved={} total=0
new_target(1)
solve()
assert(cur==2,"first advance")
browse(0)
tap(4) browse(0)
assert(cur==8,"wrap left")
solve()
assert(cur==2 and solved[8],"wrap and skip solved exhibit")
browse(0) solve()
assert(cur==2 and total==2,"repeat solve")
for p=2,7 do
 assert(cur==p,"next unsolved")
 solve()
end
assert(total==8 and cur==7,"stay on final exhibit")
browse(1) solve()
assert(total==8 and cur==8,"replay after completion")
_draw()
printh("OSCILLARIUM PASS")
_draw=nil _update60=nil
'''
with tempfile.TemporaryDirectory(prefix="oscillarium-") as tmp:
    cart = Path(tmp) / "check.p8"
    cart.write_text(code + checks + "__sfx__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "OSCILLARIUM PASS" not in result.stdout:
        raise SystemExit("Oscillarium checks failed")
