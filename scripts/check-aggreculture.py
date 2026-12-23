"""Check Aggreculture's harvest loop, exits and combat feedback in native PICO-8."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "pico8/aggreculture/aggreculture.p8").read_text()
code, assets = source.split("__gfx__")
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
_draw()
assert(pget(0,56)==10 and pget(40,80)==5,"title and seed box")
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
assert(pget(32,57)==4 and pget(37,59)==9 and pget(39,59)==4,"packed soil")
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
 assert(pget(102,67)==11 and pget(104,67)==11,"sprout leaves visible")
 tap(5)
 assert(msg=="still growing","early harvest")
 for j=1,growth_rate*3 do
  frame()
  if j%30==0 then flip() end
  if tool_target()=="harvest" then break end
 end
 preview("harvest",103,67,10)
 assert(pget(103,65)==crop_col and pget(103,64)==7,"ripe crop with highlight")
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

-- 9139: the east meadow has just one way out. Its path can't be farmed.
run_seed=9139
tap(4)
assert(goal==8 and seeds==4,"9139 start")
enter_room(2,1,35,64)
p.dx=-1 p.dy=0
_draw()
assert(pget(3,64)==10 and pget(124,64)!=10,"west arrow only")
preview("exit path",22,67,6)
tap(5)
assert(#marks==0 and msg=="exit path: walk, no digging","explain protected ground")
p.x=125 p.dx=1
assert(travel_hint()=="no exit here","closed east edge")
p.x=2 p.y=53
frame(0)
assert(p.x==2 and travel_hint()=="exit: go down","above west opening")
p.y=75
frame(0)
assert(p.x==2 and travel_hint()=="exit: go up","below west opening")
frame(2) frame(0)
assert(p.x==1 and travel_hint()=="walk west","lower lip of opening")
frame(0) frame(0)
assert(wx==1 and wy==1 and msg=="homestead 2,2","cross west to farm")
_draw()
assert(pget(64,17)==10 and pget(64,110)==10,"north and south arrows")
for y=53,75 do
 assert((pget(0,y)==4)==(not blocked(1,y)),"dirt road matches crossing")
end
assert(not blocked(54,15) and blocked(53,15) and not blocked(74,112) and blocked(75,112),"vertical limits")
flip()

-- Pest updates precede X. Losing the target and swinging on the same
-- frame must leave both outcomes readable above the new Farm hint.
function encounter()
 start_overworld()
 p.x=36 p.y=71 p.dy=-1
 plots[21].s=3
 pests={{x=36,y=61}}
 frame() frame()
 assert(tool_target()=="strike","aligned before the bite")
end
encounter()
frame(5)
assert(#pests==0 and plots[21].s==1 and seeds==4,"lost crop without reward")
assert(result=="strike missed" and loss_t>0 and tool_target()=="farm plot","late swing")
tap(4)
_draw()
assert(pget(65,8)==9 and result_t>0,"loss survives tool switch")
for i=1,120 do frame() end
assert(result_t==0 and loss_t==0,"feedback expires")
flip()

-- The target can also move out of reach without eating anything.
encounter()
pests[1].x=49
frame(5)
assert(result=="strike missed" and result_t>0 and loss_t==0,"miss without a loss")
assert(#pests==1 and plots[21].s==3 and seeds==4,"miss leaves crop and pest")

encounter()
add(pests,{x=42,y=61})
frame(5)
assert(loss_t>0 and result=="cleared +1 seed" and seeds==5,"bite and clear together")
tap(5)
_draw()
assert(pget(65,8)==9 and pget(5,8)==7,"both results survive another swing")
start_overworld()
assert(result_t==0 and loss_t==0 and strike_t==0,"fresh run clears outcomes")
frame()
for i=1,24 do frame(4) end
local paused=tick
_draw()
assert(mode=="tool_menu" and pget(16,39)==10 and pget(68,39)==13,"hoe highlighted")
key=1
btn=function(i) return i==4 or i==key end
_update60()
_draw()
assert(tick==paused and pget(68,39)==10 and pget(16,39)==13,"farm highlighted while paused")
btn=btnp
frame()
assert(mode=="overworld" and active_tool==2,"release with farm")
printh("AGGRECULTURE PASS")
_init=nil _draw=nil _update60=nil
'''
with tempfile.TemporaryDirectory(prefix="aggreculture-") as tmp:
    cart = Path(tmp) / "check.p8"
    cart.write_text(code + checks + "__gfx__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "AGGRECULTURE PASS" not in result.stdout:
        raise SystemExit("Aggreculture checks failed")
