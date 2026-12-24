"""Exercise Pixel's Progress controls and framebuffer in native PICO-8."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
code, assets = (root / "pico8/pixels-progress/pixels-progress.p8").read_text().split("__gfx__")
checks = r'''
local key,previous
function btn(i) return key==i end
function btnp(i) return key==i and previous!=i end
function sfx() end
function frame(k)
 previous,key=key,k
 _update60()
end
srand(23)
_init()
for i=1,12 do frame() end
_draw()
assert(pget(3,10)==14 and pget(100,10)==12,"jump and zoom keys")
assert(pget(8,120)==7 and pget(8,116)==14,"floor pixel and marker")
assert(pget(8,121)==13,"floor edge")
flip()

-- A tap falls short. Holding jump lands on the first one-way ledge.
frame(4)
_draw()
assert(not player.grounded and pget(8,flr(player.y)-4)==14,"first jump keeps marker")
flip()
for i=1,28 do frame() end
assert(player.grounded and flr(player.y)==120,"short hop")
_draw()
assert(pget(8,116)!=14,"first landing hides marker")
flip()
for i=1,33 do frame(4) end
assert(player.grounded and player.y==105,"held jump")
player.x=18
for scale in all({1,2,4}) do
 _draw()
 local x,y=min(18*scale,64),max(128-23*scale,64)
 assert(pget(x-1,y)==12 and pget(x+scale,y)!=12,"last blue ledge pixel")
 for u=x,x+scale-1 do
  for v=y,y+scale-1 do assert(pget(u,v)==7,"pixel scale "..scale) end
 end
 assert(pget(x+scale,y)!=7 and pget(x,y+scale)!=7,"body bounds")
 assert(pget(x+flr(scale/2),y-4)!=14,"zoom keeps marker hidden")
 flip()
 frame(5) frame()
end
assert(zoom_level==0 and msg=="map","zoom cycle")
player.y=2
_draw()
assert(pget(18,2)==7 and pget(18,8)!=14,"ceiling pixel without marker")
flip()

player.x=23 player.y=120
room.lava={{22,119,4,400}}
check_hazards()
assert(#player.cells==2 and msg=="+1 pixel","growth")
shake=0
_draw()
local c=player.cells[2]
assert(pget(flr(player.x)+c.x,flr(player.y)+c.y)==14,"attached pixel")
assert(pget(3,10)!=14,"feedback takes priority")
flip()
assert(#rooms==10,"first world")
local widths={4,4,3,2,1}
for i=1,#rooms do
 assert(room_id==i and loops==0 and #player.cells==2,"room sequence and carry")
 local data=rooms[i]
 for j=1,#widths do
  assert(#split(data[j])%widths[j]==0,"incomplete room record "..i)
 end
 for r in all(room.solids) do
  assert(r[1]>=0 and r[2]>=0 and r[1]+r[3]<=128 and r[2]+r[4]<=128,"solid "..i)
 end
 for p in all(room.platforms) do
  assert(p[1]>=0 and p[1]+p[3]<=128 and p[2]<floor_y,"ledge "..i)
 end
 _draw()
 local g=room.goal
 assert(pget(g[1]+2,g[2])==11,"exit "..i)
 flip()
 zoom_level=1
 clear_room()
 for tick=1,45 do frame() end
 assert(zoom_level==1 and not collides_player(),"arrival "..i)
 zoom_level=0
end
assert(room_id==1 and loops==1 and #player.cells==2,"loop keeps body")
retry_room()
_draw()
assert(pget(8,109)!=14,"retry keeps marker hidden")
flip()
restart_game()
_draw()
assert(pget(8,109)==14,"new run restores marker")
flip()
for i=1,12 do frame() end
for i=1,33 do
 frame(2)
 _draw()
 assert((pget(8,flr(player.y)-4)==14)==(not player.grounded),"marker until ledge landing")
 flip()
 if player.grounded then break end
end
assert(player.grounded and player.y==105,"up lands on first ledge")

-- LV6 Climber seeds 52 and 76 froze when sand settled inside a PX2 body.
room_id=6
load_room(room_id)
player.x,player.y=19.52,78.88
add(player.cells,{x=-1,y=0})
sand={{x=18,y=77},{x=19,y=77},{x=20,y=77}}
update_sand()
assert(not collides_player(),"sand buried a player cell")
assert(#sand==1 and solid_at(20,78),"adjacent sand should settle")
add(sand,{x=20,y=76})
add(sand,{x=19,y=76})
update_sand()
assert(solid_at(20,77) and falling_sand_at(19,78),"stacked and falling sand")
check_hazards()
assert(msg=="+1 pixel","falling sand still hurts")
printh("PIXELS PROGRESS PASS")
_init=nil _update60=nil _draw=nil
'''
with tempfile.TemporaryDirectory(prefix="pixels-progress-") as tmp:
    cart = Path(tmp) / "check.p8"
    cart.write_text(code + checks + "__gfx__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "PIXELS PROGRESS PASS" not in result.stdout:
        raise SystemExit("Pixel's Progress checks failed")
