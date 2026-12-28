"""Run an entire shift and exercise cable recovery in native PICO-8."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
code, assets = (root / "pico8/undertow/undertow.p8").read_text().split("__gfx__")
checks = r'''
local keys=0
function btn(i) return band(keys,1<<i)!=0 end
function step(k,n)
 keys=k
 for j=1,n or 1 do _update() end
end

-- Steer toward waypoints, allowing five frames of drift on turns.
-- A delivery can reset the boat, so stop steering as soon as it lands.
function go(x,y,job)
 local n=count
 for j=1,120 do
  local dx,dy=x-tug.x,y-tug.y
  if job and target() and target().kind==job then
   step(16)
   assert(tow and tow.kind==job,"hook "..job)
   return
  end
  if not job and abs(dx)<3 and abs(dy)<3 then return end
  local k=0
  if abs(dx-tug.vx*5)>1 then k+=dx>tug.vx*5 and 2 or 1 end
  if abs(dy-tug.vy*5)>1 then k+=dy>tug.vy*5 and 8 or 4 end
  step(k)
  if count!=n then return end
 end
 assert(false,"missed "..x..","..y)
end

_init()
_draw() flip()
step(16)
go(72,66,1)
step(1,56)
assert(tug.x<30 and tow.x>30 and cash==0,"wait for cargo")
go(7,66)
assert(count==1 and cash==50,"fridge")
go(46,74) go(56,94) go(62,103,2)
go(48,85) go(32,68) go(6,66)
go(80,63) go(89,35) go(110,33,3)
go(80,33) go(65,59) go(7,65)
assert(wave==2 and count==3 and cash==300,"sunset")
_draw() flip()
go(106,66) go(112,95,1)
go(109,67) go(80,64) go(7,65)
go(59,56) go(70,26,2)
go(60,53) go(47,65) go(7,65)
go(85,60,3) go(7,65)
assert(wave==3 and count==6 and cash==600,"night")
_draw() flip()
go(52,55) go(90,66) go(114,54,1)
go(89,67) go(61,55) go(7,65)
go(46,74) go(56,97) go(84,103,2)
go(55,103) go(50,86) go(32,66) go(7,65)
go(43,56) go(72,27) go(98,27,3)
go(76,25) go(63,40) go(53,56) go(7,65)
assert(mode=="end" and count==9 and left>0,"complete shift")
assert(cash==900+flr(left/30)*5 and best==cash,"bonus")
printh("9 landed, "..flr(left/30).."s left, $"..cash)
_draw() flip()

-- Straddle the buoy with a slack line and pull it across the light.
local record=best
step(16) step(0)
assert(mode=="sea" and count==0 and cash==0 and best==record,"restart")
local b=cargo[1]
b.x=64 b.y=74
tug.x=50 tug.y=74
step(16) step(8,17)
assert(pin and tow==b,"buoy catch")
_draw() flip()
step(16,5)
assert(not tow and not pin and cash==0,"cut once while held")
step(0)
haul(1)
step(2,26) step(16) step(32,15)
assert(tow and length==10 and abs(tug.vx)<.2,"brake and winch")
left=1
step(0)
assert(mode=="end" and bonus==0 and cash==0 and best==record,"timeout")
_draw()
printh("UNDERTOW PASS")
_init=nil _draw=nil _update=nil
'''
with tempfile.TemporaryDirectory(prefix="undertow-") as tmp:
    cart = Path(tmp) / "check.p8"
    cart.write_text(code + checks + "__gfx__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "UNDERTOW PASS" not in result.stdout:
        raise SystemExit("Undertow checks failed")
