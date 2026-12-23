"""Check the seed 0287 action previews and harvest loop in native PICO-8."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "pico8/aggreculture/aggreculture.p8").read_text()
code, assets = source.split("__label__")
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
function preview(label,x,y,c)
 local action,tx,ty=tool_target()
 assert(action==label and tx==x and ty==y,"expected "..label..", got "..action)
 _draw()
 assert(pget(x-5,y-5)==c and pget(x+5,y+5)==c,"brackets: "..label)
 flip()
end

_init()
tap(1) tap(2) tap(4)
assert(run_seed==287 and goal==6 and seeds==5,"0287 start")
preview("dig",94,103,10)
tap(4)
_draw()
assert(tool_target()=="face a plot" and pget(94,99)==7,"out of reach")
tap(4)
-- Two targets inside the diamond, one exactly on its excluded boundary.
pests={{x=88,y=97},{x=99,y=102},{x=106,y=102}}
_draw()
assert(pget(83,92)==7 and pget(94,97)==7 and pget(101,97)!=7,"strike preview")
tap(5)
assert(#pests==1 and seeds==7 and #marks==0,"strike overrides dig")
preview("dig",94,103,10)
tap(5)
assert(#marks==1 and marks[1].x==90 and marks[1].y==99,"snapped soil")
tap(5)
assert(#marks==0 and #plots==25,"new plot")
tap(4)
preview("plant",94,103,10)

-- The hoe cell overlaps two rows. Switching tools must keep the same plot.
start_overworld() frame()
p.x=36 p.y=71 p.dy=-1
preview("farm plot",36,61,6)
tap(5)
assert(#marks==0 and plots[21].s==0,"hoe leaves farm soil alone")
tap(4)
preview("till",36,61,10)
assert(pget(32,57)==4 and pget(33,59)==9,"packed soil")
tap(5)
preview("plant",36,61,10)
assert(pget(39,59)==9,"furrows")
seeds=0
preview("no seeds",36,61,6)
tap(5)
assert(plots[21].s==1,"cannot plant without seeds")

-- Walk west from a fresh start and finish the quota at normal growth speed.
start_overworld()
for i=1,28 do frame(2) end
for i=1,107 do frame(0) end
assert(wx==0 and wy==1,"west meadow")
preview("dig",103,67,10)
tap(5) tap(5) tap(4)
local bag=seeds
for i=1,6 do
 preview("plant",103,67,10)
 tap(5)
 preview("growing",103,67,6)
 assert(pget(103,67)==crop_col,"sprout visible")
 tap(5)
 assert(msg=="still growing","early harvest")
 for j=1,growth_rate*3 do
  frame()
  if j%30==0 then flip() end
  if tool_target()=="harvest" then break end
 end
 preview("harvest",103,67,10)
 tap(5)
 assert(harvest==i and seeds==bag+i,"harvest and seed return")
end
assert(mode=="win","quota")
_draw()
assert(pget(26,75)==10,"restart prompt")
for y=75,79 do
 for x=16,23 do
  assert(pget(x,y)==1 and pget(127-x,y)==1,"restart prompt margins")
 end
end
tap(4)
assert(mode=="seed_select" and run_seed==287,"return to selector")
printh("AGGRECULTURE PASS")
_init=nil _draw=nil _update60=nil
'''
with tempfile.TemporaryDirectory(prefix="aggreculture-") as tmp:
    cart = Path(tmp) / "check.p8"
    cart.write_text(code + checks + "__label__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "AGGRECULTURE PASS" not in result.stdout:
        raise SystemExit("Aggreculture checks failed")
