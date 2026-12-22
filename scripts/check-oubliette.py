"""Run Oubliette's renderer checks in PICO-8; no third-party dependencies."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from pico8_check_cart import check_cart

root = Path(__file__).resolve().parents[1]
cart = (root / "pico8/oubliette/oubliette.p8").read_text()
checks = r'''
_init()
do
 -- Rows 48..79 hold two wall buffers interleaved with poses and the door.
 memcpy(0xa000,0,0x2000)
 srand(99)
 local expected=rnd()
 for seed=1,2 do
  srand(seed)
  new_run()
  assert(open_cell(front(1)),"spawn faces wall")
  for t=1,4 do
   theme=t
   dir=t
   srand(99)
   view_dirty=true
   _draw()
   assert(rnd()==expected,"renderer changed gameplay rng")
   assert(pget(0,vy0-1)==5,"viewport frame overwritten")
   local lit,dim=false,false
   for v=0,31 do
    for u=0,31 do
     local c=sget((t-1)*32+u,96+v)
     if v>=16 then assert(sget(u,48+v)==c,"stale wall after theme change") end
     if sget(u,48+v)!=c then lit=true end
     if sget(64+u,48+v)!=c then dim=true end
    end
   end
   assert(lit and dim,"missing torch or distance shading")
  end
 end
 fill_map()
 px=5 py=10 dir=1
 for y=4,10 do set_cell(5,y,tiles.floor) end
 items={}
 for kind=1,6 do
  local seen={}
  local poses=0
  for frame=0,15 do
   idle_frame=frame
   local pose=monster_pose(kind,frame)
   if not seen[pose] then
    seen[pose]=true poses+=1
    for depth=1,4 do
     mons={{x=5,y=10-depth,t=kind,hp=4,mhp=8,elite=depth==2}}
     srand(99)
     flip()
     view_dirty=true
     _draw()
     assert(stat(1)<.5,"warm renderer exceeds half cpu budget")
     assert(rnd()==expected,"monster renderer changed rng")
     assert(pget(0,vy0-1)==5,"monster overlaps viewport frame")
    end
   end
  end
  local extra=({[2]=sp_ooze,[3]=sp_glide,[6]=sp_reach})[kind]
  assert(poses==(extra and 3 or 2) and (not extra or seen[extra]),"missing creature pose")
  assert(seen[mon_spr[kind]] and seen[mon_idle[kind]],"wrong species animation")
 end
 assert(sget(6,81)!=0,"avatar atlas was overwritten")
 for a=0,0x1fff do
  -- Rows 48..79 occupy bytes 0x0c00..0x13ff.
  if a<0x0c00 or a>=0x1400 or a%32>=16 then
   assert(peek(a)==peek(0xa000+a),"renderer overwrote authored art")
  end
 end
 printh("OUBLIETTE PASS: rendering, RNG, CPU, viewport, theme changes and atlas integrity")
end
_init=nil _draw=nil _update60=nil
'''
palette_checks = r'''
_init()
 srand(99)
 local expected=rnd()
 srand(99)
 _draw()
 assert(pget(18,8)==7 and pget(58,55)==8,"title lettering or arch missing")
 memcpy(0xa000,0x6000,0x2000)
 torch_frame=1 view_dirty=true _draw()
 local flame=false
 for y=48,65 do
  for x=9,17 do
   local offset=y*64+x
   if peek(0xa000+offset)!=peek(0x6000+offset) then flame=true end
  end
 end
 assert(flame and turns==0 and rnd()==expected,"title animation or game state")
 new_run()
 -- UI and world rows must retain separate palettes after every sprite reset.
 for screen in all({"play","title","dead"}) do
  state=screen rest_death=true view_dirty=true
  _draw()
  assert(peek(0x5f5f)==0x10,"scanline palette disabled")
  for y=0,127 do
   local alternate=(peek(0x5f70+flr(y/8))&(1<<(y%8)))!=0
   assert(alternate==(y>=vy0 and y<=vy1),"palette crosses HUD boundary")
  end
  for c=0,15 do
   assert(peek(0x5f60+c)==world_palette[c+1],"world palette overwritten by drawing")
  end
  for c in all({0,1,4,5,6,7,8,9,10}) do
   assert(peek(0x5f10+c)==peek(0x5f60+c),"overlay colour changes across bands")
  end
  assert(peek(0x5f10+12)==12 and peek(0x5f10+13)==13,"HUD colours remapped")
 end
 state="play" rest_death=false
 cls(12)
 bar(20,20,20,3,0,12)
 for y=20,22 do
  for x=20,40 do assert(pget(x,y)!=12,"empty bar shows progress") end
 end
 for x=20,40 do assert(pget(x,23)==12,"bar extends past its height") end
 bar(20,20,20,3,.001,8)
 assert(pget(21,21)==8 and pget(22,21)==1,"last HP invisible")
 assert(short_n(123)==123 and short_n(999)==999 and short_n(1000)=="+++","inventory count width")
printh("OUBLIETTE PASS: title animation, palettes, overlays, bars and counts")
_init=nil _draw=nil _update60=nil
'''
fade_checks = r'''
_init() new_run() prisoner=nil
draw_view()
 -- Measure the fade on a flat patch: clear nearby, then monotonic darkness.
 local remaining=16
 for step=0,16 do
  rectfill(20,20,23,23,7)
  darken(20,20,23,23,4+step/4)
  local lit=0
  for y=20,23 do
   for x=20,23 do if pget(x,y)==7 then lit+=1 end end
  end
  assert(lit==16-step and lit<=remaining,"distance fade coverage")
  remaining=lit
 end
 rectfill(20,20,23,23,7)
 for y=20,23 do
  for x=20,23 do assert(pget(x,y)==7,"fade leaked into later drawing") end
 end
 -- Distinguishable atlas colours expose any abrupt medium/far switch.
 mons={} items={}
 for v=0,31 do
  for u=0,31 do
   sset((theme-1)*32+u,96+v,2)
   sset(64+u,48+v,1)
  end
 end
 local original_cast=cast_wall
 local test_depth=1.5
 cast_wall=function(sx) return {d=test_depth,u=.25,side=false,key=1} end
 local previous=256
 for step=0,16 do
  test_depth=1.5+step/8
  flip()
  draw_view()
  local medium=0
  for y=view_cy-6,view_cy+9 do
   for x=view_cx-8,view_cx+7 do if pget(x,y)==2 then medium+=1 end end
  end
  assert(medium<=previous and previous-medium<=32,"wall detail switches abruptly")
  if step==0 then assert(medium==256,"near masonry changed") end
  if step==8 then assert(medium>0 and medium<256,"missing intermediate masonry") end
  if step==16 then assert(medium==0,"far masonry changed") end
  previous=medium
 end
 cast_wall=original_cast
 backdrop_theme=nil
 for message in all({"3 gold","chest: 12 gold","level 2","rat hits -3","hit rat -4","shield +1","blade notches +1","you fall on floor 2"}) do
  say(message)
  _draw()
 end
 printh("OUBLIETTE PASS: detail blend and distance fade")
_init=nil _draw=nil _update60=nil
'''
geometry_checks = r'''
_init()
do
 new_run()
 -- Check first-hit geometry against movement in all orientations.
 for facing=1,4 do
  fill_map()
  px=9 py=9 dir=facing shake=0
  mons={} items={}
  set_cell(px,py,tiles.floor)
  local nx,ny=front(1)
  set_cell(nx,ny,tiles.floor)
  local sx,sy=front(0,-1)
  set_cell(sx,sy,tiles.floor)
  draw_view()
  assert(wall_depth[view_cx]==1.5,"wall drawn one tile out of step")
  local r=rect_for_depth(2)
  local one_step_width=r[3]-r[1]
  local beside=cast_wall(1).d
  set_cell(sx,sy,tiles.wall)
  assert(cast_wall(1).d<beside,"current-tile opening has no depth")
  set_cell(sx,sy,tiles.floor)
  walk(1)
  draw_view()
  assert(px==nx and py==ny and wall_depth[view_cx]==.5,"camera did not advance with player")
  r=rect_for_depth(1)
  assert(r[1]<=view_cx-38 and r[3]>=view_cx+38 and r[4]>=vy1,"adjacent wall looks distant")
  local adjacent_width=r[3]-r[1]
  assert(one_step_width/adjacent_width>=.45 and one_step_width/adjacent_width<=.6,"one step recedes too sharply")
  walk(1)
  assert(px==nx and py==ny,"adjacent wall did not block movement")
 end
 -- A room corner must expose both the end face and the receding side.
 fill_map()
 px=5 py=10 dir=1 shake=0
 for y=5,10 do
  for x=4,8 do set_cell(x,y,tiles.floor) end
 end
 for y=5,8 do
  for x=6,8 do set_cell(x,y,tiles.wall) end
 end
 local end_face=cast_wall(view_cx+26)
 local side_face=cast_wall(view_cx+16)
 assert(end_face.y==8 and not end_face.side,"missing wall end face")
 assert(side_face.x==6 and side_face.side,"missing receding wall side")
 -- Compare every column against a small independent forward ray march.
 for facing=1,4 do
  dir=facing
  local f=dirs[dir]
  local right=dirs[dir%4+1]
  for sx=vx0,vx1 do
   local hit=cast_wall(sx)
   local slope=(sx-view_cx)/38
   local d=.005
   local x,y=px,py
   while cell(x,y)!=tiles.wall do
    x=flr(px+.5+f[1]*d+right[1]*slope*view_z(d))
    y=flr(py+.5+f[2]*d+right[2]*slope*view_z(d))
    d+=.005
   end
   assert(abs(hit.d-d)<.02,"ray skipped first wall")
  end
 end
 -- Geometry must hide entities behind a solid wall without changing pixels.
 dir=1 mons={} items={}
 draw_view()
 memcpy(0xa000,0x6000,0x2000)
 mons={{x=7,y=7,t=4,hp=8,mhp=8,elite=false}}
 set_cell(7,7,tiles.grate)
 draw_view()
 for a=0,0x1fff do
  assert(peek(0x6000+a)==peek(0xa000+a),"entity leaks through wall")
 end
 printh("OUBLIETTE PASS: geometry, occlusion, movement")
end
_init()
_init=nil
_draw=nil
_update60=nil
'''
mechanics_checks = r'''
_init()
new_run()
 fill_map()
 px=9 py=9 dir=1 shake=0
 set_cell(px,py,tiles.floor)
 set_cell(9,8,tiles.floor)
 mons={{x=9,y=8,t=4,hp=100,mhp=100,atk=0,wake=0,elite=false}}
 local target=mons[1]
 walk(1)
 assert(px==9 and py==9 and target.hp<100,"adjacent encounter does not match bump range")
 local before=target.hp
 use_z()
 assert(target.hp<before,"adjacent encounter does not match action range")
 -- Isolate player damage while still checking one monster phase per throw.
 local act=monsters_act
 local phases=0
 monsters_act=function() phases+=1 end
 new_run()
 assert(notches==0,"new run retains ammunition")
 fill_map()
 px=9 py=9 dir=1
 for y=3,9 do set_cell(9,y,tiles.floor) end
 items={} mons={} pots=0
 local blade={x=9,y=9,t=4}
 items={blade}
 take_item(blade)
 assert(notches==1 and atk==4 and #items==0,"blade pickup does not accumulate separately")
 notches=3 atk=50 lvl=10
 local target={x=9,y=5,t=4,hp=20,mhp=20,elite=true}
 mons={target}
 local before_turn=turns
 use_z()
 use_z()
 assert(target.hp==18 and notches==1,"throw includes attack bonus or consumes wrong amount")
 assert(turns==before_turn+2 and phases==2,"throw does not spend exactly one turn")
 set_cell(9,7,tiles.wall)
 use_z()
 assert(target.hp==18 and notches==1,"throw crosses wall")
 set_cell(9,7,tiles.floor)
 target.y=4
 use_z()
 assert(target.hp==18 and notches==1,"throw exceeds visible range")
 target.y=5
 local near={x=9,y=8,t=1,hp=10,mhp=10,elite=false}
 mons={target,near}
 use_z()
 assert(near.hp==9 and target.hp==18 and notches==0,"throw misses first enemy")
 near.hp=100
 use_z()
 assert(near.hp<99 and notches==0,"empty inventory breaks adjacent melee")
 notches=2 near.hp=100
 walk(1)
 assert(near.hp<99 and notches==2,"bump attack spends ammunition")
 near.hp=1
 local old_xp=xp
 use_z()
 assert(near.hp==0 and notches==1 and xp>old_xp,"thrown kill loses reward")
 -- Level normally and check every melee roll with a bare, partial and full blade.
 reset_player() state="play" mons={near} near.hp=100
 local roll,draws=0,0
 rnd=function(n) assert(n==4,"unexpected draw") draws+=1 return roll end
 local function swing(expected)
  local count,before=notches,turns
  near.hp=100 draws=0
  if count==0 then use_z() else walk(1) end
  assert(near.hp==100-expected,"melee at level "..lvl.." with "..count.." notches")
  assert(draws==1 and notches==count and turns==before+1,"melee side effects")
 end
 for level=1,14 do
  if level>1 then xp=lvl*10 level_check() end
  assert(lvl==level,"level progression")
  for count=0,3 do
   notches=count
   local penalty=0
   if level>=7 and count==0 then penalty+=1 end
   if level>=10 and count<2 then penalty+=1 end
   for r=0,3 do
    roll=r
    local damage=level+2+count+r-penalty
    near.elite=false swing(damage)
    near.elite=true swing(damage-1)
   end
  end
 end
 -- At level 14 a key protects both notches. Wear and throws take two
 -- points each, and replacing the notches immediately restores them.
 local chest={x=9,y=9,t=7}
 local melee_rnd=rnd
 near.elite=false roll=0 notches=2 keys=1
 items={chest} open_actions(chest) state="play"
 rnd=function() return 0 end -- potion only, so the chest cannot replace a lost notch
 use_lock_key()
 assert(keys==0 and notches==2,"key damaged blade")
 rnd=melee_rnd swing(18)
 items={chest} open_actions(chest) state="play"
 rnd=function() return 0 end
 break_lock()
 assert(notches==1 and #items==0,"failed to force lock wear")
 rnd=melee_rnd swing(16)
 local before_throw=near.hp
 draws=0 use_z()
 assert(notches==0 and near.hp==before_throw-1 and draws==0,"throw changed damage or rolled melee")
 swing(14)
 items={blade} take_item(blade) swing(16)
 items={blade} take_item(blade) swing(18)
 printh("OUBLIETTE PASS: melee scaling, keys, lock wear, shard throws and blade restoration")
 monsters_act=act
 printh("OUBLIETTE PASS: blade pickup/throws/range/walls/first target/turns/melee/rewards")
_init=nil _draw=nil _update60=nil
'''
listen_checks = r'''
_init() srand(7) new_run() fill_map()
px=9 py=9 items={}
for i=2,16 do
 set_cell(i,9,tiles.floor) set_cell(9,i,tiles.floor)
end
function source(x,y,t)
 return {x=x,y=y,t=t,hp=6,mhp=6,atk=2,wake=0}
end
-- Use player-relative positions independent of the cart's corridor scan.
local sounds=split("claws scratch,wet slaps,wings beat,bones rattle,boots scuff,a whisper")
for facing=1,4 do
 dir=facing
 for t=1,6 do
  for p in all({{0,3,"to your right"},{-3,0,"behind you"},{0,-3,"to your left"},{3,0,"ahead"}}) do
   local x,y=front(p[1],p[2])
   mons={source(x,y,t)}
   local before=turns
   srand(37) local expected=rnd() srand(37)
   listen_turn()
   assert(msg==sounds[t].." "..p[3].."." and msg_t>0 and #msg<=29,"wrong or clipped cue: "..msg)
   assert(rnd()==expected and turns==before+1 and dir==facing and food==3 and hp==26,"listen changes turn or rng")
   assert(abs(mons[1].x-px)+abs(mons[1].y-py)==2,"listener skipped enemy move")
  end
 end
 mons={} listen_turn() assert(msg=="silence.","empty hall has a cue")
end
dir=1
mons={source(9,6,3),source(12,9,1)}
listen_turn() assert(msg=="claws scratch to your right.","visible tie hides unseen threat")
mons={source(13,9,1),source(9,11,6)}
listen_turn() assert(msg=="a whisper behind you.","wrong nearest creature")
mons={source(9,3,2)}
listen_turn() assert(msg=="wet slaps ahead.","sixth tile silent")
set_cell(9,7,tiles.wall)
set_cell(11,10,tiles.floor)
mons={source(9,6,6),source(16,9,3),source(11,10,4),source(7,9,1)}
mons[4].hp=0
listen_turn() assert(msg=="silence.","heard through stone, around corner, beyond range or dead")
mons={source(8,9,1)}
listen_turn() assert(hp<26 and msg=="claws scratch to your left." and sub(reply,1,10)=="rat flanks","listen hides attack")
printh("OUBLIETTE PASS: directional listening, silence, range, walls, ties, RNG and combat priority")
_init=nil _draw=nil _update60=nil
'''
rest_checks = r'''
_init() new_run() fill_map() px=9 py=9 dir=1
 -- Rest exposes the player on every side without attacking or recovering.
 for facing=1,4 do
  dir=facing
  local x,y=front(1)
  local enemy={x=x,y=y,t=1,hp=10,mhp=10,atk=4,wake=0}
  mons={enemy}
  hp=10 maxhp=26 food=3 def=0 notches=2
  local before_turn=turns
  eat_food()
  assert(hp<10 and food==3,"combat rest recovers or wastes ration")
  assert(enemy.hp==10 and notches==2,"rest attacks enemy")
  assert(px==9 and py==9 and turns==before_turn+1,"rest moves or spends wrong turn count")
 end
 mons[1].hp=0
 hp=10 lvl=1
 eat_food()
 assert(hp==13 and food==2,"dead enemy prevents safe rest")
 mons={} food=0 hp=10
 listen_turn()
 assert(hp==10 and food==0,"empty rest grants recovery")
 mons={{x=9,y=8,t=1,hp=100,mhp=100,atk=4,wake=0}}
 hp=1
 listen_turn()
 assert(state=="dead" and rest_death,"fatal rest misses achievement")
 view_dirty=true
 _draw()
 new_run()
 assert(not rest_death,"achievement persists into new run")
 fill_map() px=9 py=9 dir=1
 set_cell(9,9,tiles.floor) set_cell(9,8,tiles.floor)
 mons={} food=0 hp=10
 listen_turn()
 mons={{x=9,y=8,t=1,hp=100,mhp=100,atk=4,wake=0}}
 hp=1
 walk(1)
 assert(state=="dead" and not rest_death,"later combat death gets rest achievement")
 printh("OUBLIETTE PASS: combat and safe eating/listening")
_init=nil
_draw=nil
_update60=nil
'''
potion_checks = r'''
_init() srand(7) new_run() fill_map()
px=9 py=9 dir=1 hp=10 pots=8
rooms={{x=8,y=8,w=3,h=3},{x=13,y=8,w=3,h=3}}
for y=8,10 do for x=8,15 do set_cell(x,y,tiles.floor) end end
local key,roll,draws=-1,0,0
btn=function(n) return key==n end
btnp=btn
local function tap(n)
 key=n _update60() key=-1 _update60()
end
local original=rnd
rnd=function(n)
 if n==16 then draws+=1 return roll end
 if n then return 1 end
 return .99
end
local function toss(value)
 local count,before,used=pots,turns,draws
 roll=value
 tap(5) tap(2)
 assert(action_list[action_index].n=="potion" and pots==count and draws==used,"throw preview")
 key=4 _update60() _update60() key=-1 _update60()
 assert(turns==before+1 and pots==count-1 and draws==used+1,"throw cost or roll")
end
local function foe(x,y,t,h)
 return {x=x,y=y,t=t,hp=h,mhp=h,atk=2,wake=0}
end
mons={} items={}
tap(4) tap(5) tap(2) tap(5)
assert(hp==10 and turns==0 and pots==8 and draws==0,"Z or cancel used a potion")
toss(10) assert(hp==21 and msg=="your wounds close +11 hp","healing")
food=0 toss(13.99) assert(hp==26,"heal cap or no-food throw")
-- One blast hits behind and diagonally. Only the survivor can retaliate.
local gob,rat,tank=foe(9,10,5,6),foe(8,8,1,4),foe(9,8,4,9)
local hall,other,dead=foe(11,9,1,10),foe(13,9,1,10),foe(8,9,5,0)
mons={gob,rat,tank,hall,other,dead}
toss(5.99)
assert(gob.hp==0 and rat.hp<1 and tank.hp==3 and dead.hp==0,"blast targets")
assert(hall.hp==10 and other.hp==10 and gold==3 and lvl==2 and xp==1,"blast range or rewards")
assert(msg=="fire hits 3 +3g / level 2" and reply=="skel hits -1" and hp==30,"blast turn order")
-- In a passage, only adjacent monsters freeze. They cannot be absorbed.
px=11 mons={foe(10,9,2,9),foe(9,9,2,9),foe(12,9,1,5)}
toss(6)
assert(msg=="2 frozen for 2 turns" and not reply and mons[1].ice==1 and mons[2].hp==9,"freeze area")
tap(0) assert(hp==30 and mons[1].ice==0 and mons[2].hp==9,"early thaw or merge")
tap(1) assert(hp<30 and mons[1].mass==2,"late thaw")
-- Two shifts survive a healing throw and a failed lock.
mons={} floor_n=8
toss(14)
local glass=msg
assert(glass=="glass breaks. nothing happens" and floor_n==8,"revealed shift")
toss(10)
toss(14.99)
assert(msg==glass and floor_n==8,"revealed stack")
keys=2 set_cell(px,py,tiles.grate)
tap(4) tap(3) tap(4)
assert(state=="actions" and floor_n==8,"failed lock moved player")
rnd=original tap(2) tap(4)
assert(floor_n==13 and msg=="a long fall / f13" and keys==1,"missing stacked long fall")
mons={} inspect_grate() state="play" use_lock_key()
assert(floor_n==14 and msg=="floor 14: moss","shift applied twice")
-- Force the hidden rolls, then break the grate and generate the landing normally.
local function fall(f,rolls,expected)
 floor_n=f mons={} pots=#rolls
 for value in all(rolls) do
  rnd=function(n) rnd=original assert(n==16) return value end
  throw_potion()
  assert(msg==glass and floor_n==f,"direction leaked")
 end
 inspect_grate() state="play"
 rnd=function() rnd=original return 0 end
 notches=0 break_lock()
 assert(floor_n==expected and next_drop==1 and open_cell(px,py),"forced descent")
end
fall(8,{14},11)
fall(8,{15},7) assert(msg=="a short fall / f7","missing short fall")
fall(8,{14,14,14},15)
fall(8,{15,15},5) assert(msg=="a short fall / f5","missing stacked short fall")
fall(8,{14,15},9) assert(msg=="floor 9: crypt","cancellation leaked")
fall(2,{15,15},1)
fall(2,{15,15,14,14},3) assert(msg=="floor 3: brick","clamped before landing")
fall(1,{15},4)
next_drop=3 hp=1 keys=1 mons={foe(px+1,py,1,5)}
inspect_grate() state="play" use_lock_key()
assert(state=="dead" and floor_n==4,"fatal unlock escaped")
new_run() assert(floor_n==1 and next_drop==1,"restart retained shift")
printh("OUBLIETTE PASS: potion inputs, room and passage, rewards, frost, healing, stacked falls, cancellation and reset")
_init=nil _draw=nil _update60=nil
'''
gold_checks = r'''
_init() fill_map() state="play" px=9 py=9 dir=1
set_cell(9,9,tiles.floor) set_cell(9,8,tiles.floor)
-- Exercise each reward roll through melee and shard kills. Every kill
-- still consumes a coin roll before its independent potion roll.
for t=1,6 do
 for roll=0,3 do
  for shard=0,1 do
   reset_player() lvl=10 gold=12 notches=shard
   items={} mons={{x=9,y=8,t=t,hp=1,elite=shard==1}}
   local draws=0
   rnd=function(n)
    draws+=1
    if n then
     assert(n==4 and draws<=2-shard,"unexpected damage or gold roll")
     return roll
    end
    assert(draws==3-shard,"potion roll moved")
    return shard==1 and .14 or .139
   end
   use_z()
   local coins=0
   if t==4 then coins=({0,0,1,2})[roll+1] end
   if t==5 then coins=({2,3,4,5})[roll+1] end
   assert(gold==12+coins and xp==mon_db[t].xp+1,"wrong bounty for "..mon_db[t].n)
   assert(msg==mon_db[t].n.." undone"..(coins>0 and " +"..coins.."g" or ""),"wrong gold message")
   assert(draws==3-shard and #items==(t==5 and 1-shard or 0) and turns==1 and notches==0,"kill side effects")
  end
 end
end
printh("OUBLIETTE PASS: species gold, melee and shard kills, XP, potion rolls and feedback")
_init=nil _draw=nil _update60=nil
'''
pursuit_checks = r'''
_init() fill_map() state="play"
for y=4,10 do for x=7,11 do set_cell(x,y,tiles.floor) end end
px=9 py=10 dir=1
function rat(x,y)
 return {x=x,y=y,t=1,hp=4,mhp=4,atk=1,wake=0}
end
-- Three ahead, one to the right. Hold the idle wander roll at its cutoff.
local side=rat(10,6)
mons={side}
rnd=function(n) return n and 1 or .08 end
walk(1)
assert(py==9 and side.x==10 and side.y==6 and side.wake==0,"room entry pulled an off-axis rat")
-- Prove the player actually sees this rat.
motion_t=0
draw_view() memcpy(0xa000,0x6000,0x2000)
mons={} draw_view()
local visible=false
for i=vy0*64,(vy1+1)*64-1 do
 if peek(0xa000+i)!=peek(0x6000+i) then visible=true break end
end
assert(visible,"rat hidden in pursuit fixture")
mons={side}
turn_left() turn_right() listen_turn() walk(-1) walk(1)
assert(turns==6 and side.x==10 and side.y==6 and side.wake==0,"spending turns summoned rat")
walk(1)
assert(side.x==10 and side.y==7 and side.wake>0,"closing to three steps should start pursuit")
-- Outside detection a rat can still wander, even away from the player.
py=9 side=rat(10,6) mons={side}
rnd=function(n) return n and 1 or .079 end
listen_turn()
assert(side.x==11 and side.y==6 and side.wake==0,"idle wander became pursuit")
-- Same sightline and same advance, with and without a paid throw.
rnd=function(n) return n and 1 or .99 end
for shot=0,1 do
 local target=rat(9,5)
 side=rat(10,6) mons={target,side}
 turns=0 notches=1
 if shot==1 then use_z() else listen_turn() end
 assert(turns==1 and notches==1-shot and target.hp==4-shot,"wrong shard cost or damage")
 assert(target.x==9 and target.y==6 and target.wake>0,"clear passage should allow one advance")
 assert(side.x==10 and side.y==6 and side.wake==0,"alert spread across room")
end
-- At melee range the rat attacks instead of hunting, so only the hit wakes it.
local close=rat(9,8)
mons={close} notches=1
use_z()
assert(close.hp==3 and close.wake>0 and notches==0 and hp<26,"surviving shard target failed to react")
-- Break sight. The alert rat can wander away instead of tracking through stone.
close.y=6 set_cell(9,7,tiles.wall)
listen_turn()
assert(close.x==10 and close.y==6,"alert enemy tracked player through wall")
printh("OUBLIETTE PASS: visible off-axis enemies, idle turns, wandering, pursuit and paid throws")
_init=nil _draw=nil _update60=nil
'''
# Separate carts keep the combined game and check code below 8192 tokens.
combat_checks = r'''
_init()
 -- Either rotation gives a pursuer one move, then one attack when adjacent.
 for rotate in all({turn_left,turn_right}) do
  new_run()
  fill_map() px=9 py=9 dir=1
  for y=7,9 do set_cell(9,y,tiles.floor) end
  items={} notches=2
  local enemy={x=9,y=7,t=1,hp=10,mhp=10,atk=4,wake=0}
  mons={enemy}
  rotate()
  assert(dir==(rotate==turn_left and 4 or 2),"rotation changes wrong heading")
  assert(enemy.x==9 and enemy.y==8 and hp==26 and turns==1,"rotation skips or doubles enemy move")
  rotate()
  assert(hp>=20 and hp<=22 and turns==2,"rotation skips or doubles adjacent attack")
  assert(px==9 and py==9 and food==3 and notches==2 and enemy.hp==10,"rotation moves, heals, or attacks")
 end
 -- A second key pressed with a fatal rotation cannot act after death.
 new_run()
 fill_map() px=9 py=9 dir=1 hp=1 notches=2
 set_cell(9,9,tiles.floor) set_cell(8,9,tiles.floor)
 mons={{x=8,y=9,t=1,hp=10,mhp=10,atk=4,wake=0}}
 local original_btnp=btnp
 btnp=function(n) return n==0 or n==1 or n==4 end
 _update60()
 btnp=original_btnp
 assert(state=="dead" and not rest_death and dir==4 and turns==1,"simultaneous keys spend another turn after death")
 assert(notches==2 and mons[1].hp==10,"simultaneous action attacks after fatal rotation")
 -- Compare identical attack rolls from all sides, with and without armour.
 for facing=1,4 do
  new_run()
  px=9 py=9 dir=facing
  local fx,fy=front(1)
  local enemy={x=fx,y=fy,t=1,hp=100,mhp=100,atk=4,wake=0}
  mons={enemy}
  for armour in all({0,100}) do
   def=armour hp=26 enemy.x=fx enemy.y=fy
   srand(21) monsters_act()
   local frontal=26-hp
   if armour==100 then assert(frontal==1,"frontal defence changed") end
   for side=1,4 do
    enemy.x=9+dirs[side][1] enemy.y=9+dirs[side][2]
    hp=26 srand(21) local response=monsters_act()
    assert(26-hp==frontal+(side==facing and 0 or 1),"side/rear bonus is not exactly +1 after defence")
    local hit="rat "..(side==facing and "hits -" or "flanks -")..(26-hp)
    assert(sub(response,1,#hit)==hit,"damage message hides facing bonus")
   end
  end
  -- Backward collision spends one enemy turn, never a player attack.
  new_run()
  fill_map() px=9 py=9 dir=facing notches=2
  fx,fy=front(1)
  local bx,by=front(-1)
  set_cell(px,py,tiles.floor)
  set_cell(fx,fy,tiles.floor) set_cell(bx,by,tiles.floor)
  enemy={x=bx,y=by,t=1,hp=100,mhp=100,atk=4,wake=0}
  mons={enemy} items={}
  walk(-1)
  assert(px==9 and py==9 and dir==facing and turns==1,"blocked retreat moves or spends wrong turns")
  assert(enemy.hp==100 and notches==2 and food==3 and hp<26,"backing into enemy attacks or skips retaliation")
  enemy.x=fx enemy.y=fy
  walk(1)
  assert(enemy.hp<100 and px==9 and py==9 and turns==2,"forward bump attack changed")
  mons={}
  walk(-1)
  assert(px==bx and py==by and dir==facing and turns==3,"clear backward movement changed")
 end
 printh("OUBLIETTE PASS: rotation enemy moves/attacks/death, simultaneous inputs, facing damage/messages/armour, blocked retreat, forward bump, clear retreat")
_init=nil
_draw=nil
_update60=nil
'''
shield_checks = r'''
_init()
new_run()
px=9 py=9 dir=1
local original_rnd=rnd
local roll=0
local calls=0
rnd=function(n)
 calls+=1
 if n then return 1 end -- Fixed damage roll; probability rolls use no argument.
 return roll
end
local bases={.05,0,.10,.20,.30,.40}
for t=1,6 do
 for bonus in all({0,2,20}) do
  for elite in all({false,true}) do
   local enemy={x=9,y=8,t=t,hp=100,mhp=100,atk=mon_db[t].a+bonus,elite=elite,wake=0,mass=10}
   mons={enemy}
   local chance=min(.75,bases[t]+bonus*.05+(elite and .10 or 0))
   for r in all({0,chance-.001,chance,.99}) do
    roll=r calls=0 def=2 hp=100
    local response=monsters_act()
    local broken=t!=2 and r<chance
    assert(def==(broken and 1 or 2),"shield chance boundary/species/strength/elite/cap")
    assert(hp==100-max(1,enemy.atk-2),"shield breaks before protecting current hit")
    if broken then assert(sub(response,-9)=="shield -1","shield loss not reported") end
    if t==2 then assert(calls==1,"slime rolls for shield loss") end
   end
  end
 end
end
-- Multiple hits consume at most the available defense, including flank attacks.
mons={}
for side=1,4 do
 add(mons,{x=9+dirs[side][1],y=9+dirs[side][2],t=5,hp=100,atk=4,wake=0})
end
roll=0 def=1 hp=100 calls=0
monsters_act()
assert(def==0 and calls==5,"multiple attackers overdraw shield or roll without defense")
-- An approaching enemy does not break a shield until it actually attacks.
fill_map()
for y=7,9 do set_cell(9,y,tiles.floor) end
mons={{x=9,y=7,t=5,hp=100,atk=4,wake=0}}
def=1 hp=100
monsters_act()
assert(def==1 and hp==100,"movement breaks shield")
rnd=original_rnd
-- Real seed-7 purchase: rat breaks the new shield, slime attacks afterwards.
new_run() fill_map() px=9 py=9 dir=1 gold=30 def=0 hp=26
for x=8,10 do for y=9,10 do set_cell(x,y,tiles.floor) end end
prisoner={x=9,y=8,key=id(9,8)*2+1,trader=true,t=5,name="shield",price=30}
mons={{x=8,y=9,t=1,hp=5,mhp=5,atk=1,wake=0},
 {x=10,y=9,t=2,hp=7,mhp=7,atk=2,wake=0}}
open_actions(prisoner)
srand(7) state="play" buy_prisoner_item()
assert(gold==0 and prisoner.sold and def==0 and hp==20 and turns==1,"shield purchase reproduction changed")
assert(msg=="shield +1" and reply=="2 foes hit -6 / shield -1" and shield_loss==1 and shield_t>0,"later attack hides purchased shield loss")
printh("OUBLIETTE PASS: shield species/strength/elite/cap boundaries, slime immunity, damage order, messages, multiple hits, no defense, movement")
_init=nil _draw=nil _update60=nil
'''
menu_checks = r'''
_init()
new_run()
fill_map() px=9 py=9 dir=1 hp=10 notches=2
for y=7,9 do set_cell(9,y,tiles.floor) end
local enemy={x=9,y=7,t=1,hp=100,mhp=100,atk=4,wake=0}
mons={enemy} items={}
local old_btnp,old_btn=btnp,btn
local key=-1
btnp=function(n) return n==key end
btn=function(n) return n==key end
function press(n)
 key=n _update60()
 key=-1 _update60()
end
srand(21) local expected=rnd() srand(21)
press(5)
assert(state=="actions" and #action_list==3 and action_index==1 and action_list[1].n=="listen","listen is not the default with food")
press(3) assert(action_index==2 and action_list[2].n=="eat","down does not choose eat")
press(2) assert(action_index==1,"up does not choose listen")
press(2) assert(action_index==3 and action_list[3].n=="potion","up does not wrap to potion")
press(0) press(1)
assert(dir==1 and px==9 and py==9,"menu arrows move player")
assert(rnd()==expected,"menu consumes gameplay rng")
press(5)
assert(state=="play" and turns==0 and enemy.y==7 and hp==10 and food==3 and pots==1,"menu opening/navigation/cancel spends resources or enemy turn")
-- Held menu/confirm keys must not cancel or trigger a gameplay action.
key=5 _update60() _update60()
assert(state=="actions" and turns==0 and action_index==1,"held X closes menu or reopening keeps eat selected")
key=-1 _update60()
key=4 _update60() _update60()
assert(state=="play" and turns==1 and enemy.y==8,"listen skips or doubles enemy move")
assert(msg=="claws scratch ahead." and msg_t>0,"menu confirmation lost Listen cue")
assert(food==3 and hp==10 and notches==2 and enemy.hp==100,"listen consumes food/heals or held Z attacks")
key=-1 _update60()
press(5) press(3) press(4)
assert(food==3 and hp<10 and turns==2 and enemy.hp==100,"combat eating heals, attacks, or wastes food")
hp=1
press(5) press(4)
assert(state=="dead" and rest_death and food==3 and turns==3,"fatal listen loses rest achievement")
press(4)
assert(state=="play" and not rest_death,"restart retains menu/death state")
mons={} items={} hp=10 maxhp=31 lvl=2 food=1
press(5) press(3) press(4)
assert(state=="play" and hp==14 and food==0 and turns==1,"eat does not heal/consume exactly once")
press(5)
assert(#action_list==2 and action_list[2].n=="potion","no-food throw unavailable")
press(5) pots=0 press(5)
assert(#action_list==1 and action_list[1].n=="listen","empty inventory still offers supplies")
press(2) press(3)
assert(action_index==1,"single-action menu selection escapes list")
press(4)
assert(state=="play" and msg=="silence." and food==0 and hp==14 and turns==2,"empty-inventory listen changes supplies or healing")
hp=maxhp food=2
press(5) press(3) press(4)
assert(food==2 and hp==maxhp and turns==3,"full-health eating wastes food or skips turn")
hp=maxhp-1
press(5) press(3) press(4)
assert(food==1 and hp==maxhp and turns==4,"eating exceeds maxhp")
btnp=old_btnp btn=old_btn
printh("OUBLIETTE PASS: action menu choices/navigation/cancel/palette/RNG, held keys, listen with food, eating/supplies/combat/full health, fatal listen/restart")
_init=nil _draw=nil _update60=nil
'''
chest_checks = r'''
_init()
local old_btnp,old_btn,old_rnd=btnp,btn,rnd
local key=-1
btnp=function(n) return n==key end
btn=function(n) return n==key end
function press(n)
 key=n _update60()
 key=-1 _update60()
end
function chest_scene()
 new_run() fill_map() px=9 py=10 dir=1 keys=2
 for y=7,10 do set_cell(9,y,tiles.floor) end
 local chest={x=9,y=9,t=7}
 local enemy={x=9,y=7,t=1,hp=100,mhp=100,atk=4,wake=0}
 items={chest} mons={enemy}
 return chest,enemy
end
-- Reaching a chest spends only the movement turn and keeps its contents/key.
local c,m=chest_scene()
press(2)
assert(state=="actions" and action_lock==c and px==9 and py==9,"reaching chest does not prompt")
assert(keys==2 and gold==0 and item_at(9,9)==c and turns==1 and m.y==8,"walking auto-opens chest or doubles enemy turn")
assert(#action_list==3 and action_list[1].n=="use a key" and action_list[2].n=="break the lock" and action_list[3].n=="leave","chest choices missing")
press(0) press(1) press(2)
assert(action_index==3 and dir==1 and px==9 and py==9 and turns==1,"chest navigation moves player or fails to wrap")
press(4)
assert(state=="play" and keys==2 and gold==0 and #items==1 and hp==26 and turns==1,"leave spends a turn or opens chest")
-- Z can reopen a chest underfoot. Cancel preserves it.
m.x=8 m.y=9 set_cell(8,9,tiles.floor)
press(4)
assert(state=="actions" and action_lock==c and turns==1,"cannot inspect chest underfoot")
press(5)
assert(state=="play" and #items==1 and turns==1,"cancel spends a turn")
-- Z inspection from in front is free; held Z cannot spend a key or loot twice.
c,m=chest_scene()
srand(21) local expected=rnd() srand(21)
key=4 _update60() _update60() _update60()
assert(state=="actions" and turns==0 and keys==2 and m.y==7,"held Z auto-opens chest")
assert(rnd()==expected,"inspecting chest consumes rng")
key=-1 _update60()
key=4 _update60() _update60() _update60()
assert(state=="play" and keys==1 and #items==0 and gold>=14 and gold<=35,"key does not open chest exactly once")
assert(turns==1 and m.y==8 and pots+notches+def==2,"key skips or doubles enemy turn/reward")
key=-1 _update60()
-- No-key selection is unavailable but leaves breaking/leaving accessible.
c,m=chest_scene() keys=0
press(4) press(4)
assert(state=="actions" and action_list[1].free and msg=="no keys","no-key choice exits prompt")
assert(keys==0 and turns==0 and gold==0 and #items==1 and m.y==7,"no-key choice spends resources or enemy turn")
-- Each failed attempt advances enemies; failure stays selected for retry.
press(3)
rnd=function(n) return (n or 1)*.1 end
for attempt=1,3 do
 press(4)
 assert(state=="actions" and action_index==2 and turns==attempt,"failed attempt closes prompt or skips/doubles turn")
 assert(#items==1 and keys==0 and gold==0,"failed attempt opens chest or consumes key")
end
assert(m.y==9 and hp==23,"failed attempts do not let enemy approach and attack")
hp=1 press(4)
assert(state=="dead" and hp==0 and turns==4 and not rest_death and #items==1,"fatal attempt reopens modal or awards rest achievement")
rnd=old_rnd press(4)
assert(state=="play" and not action_lock and turns==0,"restart retains chest state")
-- Just below the 10% boundary succeeds, keeps keys, and still lets enemies act.
c,m=chest_scene()
press(4) press(3)
rnd=function(n) return (n or 1)*.099 end
press(4)
assert(state=="play" and #items==0 and keys==2 and gold==16 and pots==2,"successful break loses loot or consumes key")
assert(turns==1 and m.y==8,"successful break skips enemy turn")
assert(msg=="chest 16g +1 potion","chest hid the potion")
rnd=old_rnd
-- Opening and arriving can both be fatal; neither may cover the death screen.
c,m=chest_scene() m.x=8 m.y=10 set_cell(8,10,tiles.floor) hp=1
press(4) press(4)
assert(state=="dead" and turns==1 and keys==1 and #items==0 and not rest_death,"fatal key use mishandles death or loot")
c,m=chest_scene() m.y=8 hp=1
press(2)
assert(state=="dead" and turns==1 and keys==2 and #items==1,"fatal arrival opens chest or retains modal")
c,m=chest_scene() mons={} open_actions(c)
key=-1 _update60()
press(5) press(5)
assert(state=="actions" and not action_lock and action_list[action_index].n=="listen","chest menu leaks into normal actions")
btnp=old_btnp btn=old_btn rnd=old_rnd
printh("OUBLIETTE PASS: chest arrival/inspection/choices/cancel/held keys, keys/rewards, break chance/retries/enemy turns/death, HUD visibility, action menu reset")
_init=nil _draw=nil _update60=nil
'''
menu_render_checks = r'''
_init() new_run() mons={}
-- Check all three selections and the smaller menus against the play frame.
for i=1,5 do
 local y=({12,19,26,23,19})[i]
 if i==4 then pots=0 end
 if i==5 then food=0 end
 state="play" view_dirty=true _draw()
 memcpy(0xa000,0x6000,0x2000)
 open_actions() action_index=min(i,#action_list) _draw()
 assert(pget(6,y)==9,"missing action highlight")
 for offset=41*64,0x1fff do
  assert(peek(0x6000+offset)==peek(0xa000+offset),"action strip covers corridor or HUD")
 end
end
assert(peek(0x5f5f)==0x10 and peek(0x5f60+13)==world_palette[14],"menu changes dungeon palette")
-- A failed attempt can leave the three-choice menu open during shield loss.
shield_t=45 shield_loss=1
open_actions({x=px,y=py,t=7}) state="play" _draw()
memcpy(0xa000,0x6000,0x2000)
for screen in all({"actions","dead","rest"}) do
 rest_death=screen=="rest"
 state=rest_death and "dead" or screen
 view_dirty=true _draw()
 for offset=83*64,0x1fff do
  assert(peek(0x6000+offset)==peek(0xa000+offset),screen.." obscures shield loss, HP or messages")
 end
 local timer=msg_t
 msg_t=0 view_dirty=true _draw()
 for offset=114*64,0x1fff do
  assert(peek(0x6000+offset)==0,screen.." shows stale exploration controls")
 end
 msg_t=timer
end
printh("OUBLIETTE PASS: action strip selection and sightline, menu palette, shield badge, lock and death HUD visibility")
_init=nil _draw=nil _update60=nil
'''
grate_checks = r'''
_init()
local old_btnp,old_btn,old_rnd=btnp,btn,rnd
local key=-1
btnp=function(n) return n==key end
btn=function(n) return n==key end
function press(n)
 key=n _update60()
 key=-1 _update60()
end
function roll(v)
 rnd=function() rnd=old_rnd return v end
end
function grate_scene()
 new_run() fill_map() px=9 py=10 dir=1 keys=2
 for y=7,10 do set_cell(9,y,tiles.floor) end
 set_cell(9,9,tiles.grate)
 local m={x=9,y=7,t=1,hp=100,mhp=100,atk=4,wake=0}
 mons={m} items={}
 return m
end
local m=grate_scene()
press(2)
assert(state=="actions" and action_lock.grate and floor_n==1 and keys==2,"arrival bypasses grate lock")
assert(turns==1 and m.y==8 and px==9 and py==9,"grate arrival skips/doubles movement turn")
press(2) press(4)
assert(state=="play" and floor_n==1 and turns==1 and keys==2,"leave descends or spends a turn")
press(4)
m.wake=8
key=4 _update60() _update60() _update60()
assert(state=="play" and floor_n==2 and turns==2 and keys==1,"key/held Z does not descend exactly once")
assert(not trail[id(9,10)],"descent retained old tracks")
assert(m.wake==7 and hp>=25 and hp<=26,"descent skips old-floor attack or recovery order")
assert(px==arrival.x and py==arrival.y and not action_lock and gold==0 and pots==1,"descent loses shaft or awards chest loot")
key=-1 _update60()
m=grate_scene() keys=0
press(4) press(4)
assert(state=="actions" and turns==0 and floor_n==1 and m.y==7,"inspection/no-key choice spends a turn")
press(3)
for attempt=1,3 do
 roll(.1) press(4)
 assert(state=="actions" and action_index==2 and turns==attempt and floor_n==1,"failed grate attempt closes or descends")
end
assert(keys==0 and gold==0 and m.y==9 and hp<26,"grate retries skip enemy approach/attack or consume resources")
hp=1 roll(.1) press(4)
assert(state=="dead" and hp==0 and floor_n==1 and not rest_death,"fatal failure escapes floor")
m=grate_scene() keys=0 hp=20
press(4) press(3) roll(.099) press(4)
assert(state=="play" and floor_n==2 and turns==1 and keys==0 and hp==24,"successful break mishandles descent or key")
assert(m.y==8 and gold==0 and pots==1 and arrival.x==px and arrival.y==py,"successful break skips enemy turn or shaft")
for choice=1,2 do
 m=grate_scene() keys=1 hp=1 m.y=9
 set_cell(9,9,tiles.floor) set_cell(9,10,tiles.grate)
 press(4)
 if choice==2 then press(3) roll(.099) end
 press(4)
 assert(state=="dead" and hp==0 and floor_n==1 and turns==1 and not rest_death,"successful unlock bypasses fatal attack")
 assert(keys==choice-1,"fatal unlock spends wrong key count")
end
btnp=old_btnp btn=old_btn rnd=old_rnd
printh("OUBLIETTE PASS: grate inspection/arrival/key/leave/retries/chance, enemy turns before descent, recovery/death order, no chest loot, arrival shaft, held keys")
_init=nil _draw=nil _update60=nil
'''
lock_notch_checks = r'''
_init()
local old_rnd=rnd
-- Real chest/grate resolution, including rewards/descent, after controlled rolls.
for grate in all({false,true}) do
 for count in all({0,1,4,13,30}) do
  local chance=min(75,10+count*5)/100
  for success in all({false,true}) do
   for wear in all({.249,.25}) do
    new_run() fill_map() px=9 py=9 dir=1
    set_cell(9,9,tiles.floor)
    mons={} notches=count keys=2
    local lock={x=9,y=9,t=7,grate=grate}
    items=grate and {} or {lock}
    open_actions(lock) action_index=2
    assert(lock_break_chance()==min(75,10+count*5),"notch bonus/floor/cap")
    local calls=0
    rnd=function(n)
     calls+=1
     if calls==1 then return success and chance-.001 or chance end
     if count>0 and calls==2 then return wear end
     if grate then return old_rnd(n) end
     return 0 -- Chest rewards potion, so a notch loss cannot be hidden by loot.
    end
    state="play" break_lock()
    rnd=old_rnd
    local lost=count>0 and wear<.25
    assert(notches==count-(lost and 1 or 0),"notch wear boundary or more than one lost")
    assert(keys==2 and turns==1,"notch attempt consumes key or wrong turns")
    if success then
     assert(state=="play" and (grate and floor_n==2 or not grate and #items==0),"pre-loss success odds or shared unlock failed")
    else
     assert(state=="actions" and action_index==2 and floor_n==1,"failure loses retry selection")
     assert(action_list[2].hint==lock_break_hint(),"retry shows stale notch odds")
     if count==0 then assert(calls==1,"unarmed failure rolls notch damage") end
    end
    if lost then assert(sub(msg,-8)=="notch -1","notch loss missing from result") end
   end
  end
 end
end
printh("OUBLIETTE PASS: chest/grate notch success floor/scaling/cap, independent wear boundaries, pre-loss odds, rewards/descent, retries/hints/messages/turns")
_init=nil _draw=nil _update60=nil
'''
opening_checks = r'''
_init() new_run()
-- The overhead opening appears in every facing and stays fixed when we turn.
for facing=1,4 do
 px=9 py=9 dir=facing
 cls(7) clip(vx0,vy0,vx1-vx0+1,vy1-vy0+1)
 draw_opening(px,py,true,0,0)
 local changed=0
 for y=vy0,view_cy-1 do
  for x=vx0,vx1 do if pget(x,y)!=7 then changed+=1 end end
 end
 assert(changed>0,"arrival shaft invisible directly overhead")
 local x,y=front(1)
 dir=dir%4+1 dir=dir%4+1
 cls(7) draw_opening(x,y,true,0,0)
 for offset=0,0x1fff do assert(peek(0x6000+offset)==0x77,"shaft follows camera behind player") end
end
-- Openings behind solid masonry cannot leak through it.
fill_map() px=9 py=9 dir=1 mons={} items={} arrival=nil
set_cell(9,9,tiles.floor) set_cell(9,8,tiles.floor)
draw_view() memcpy(0xa000,0x6000,0x2000)
set_cell(9,5,tiles.grate) arrival={x=9,y=5}
draw_view()
for offset=0,0x1fff do
 assert(peek(0x6000+offset)==peek(0xa000+offset),"opening leaks through wall")
end
-- A busy near view still fits the frame budget and preserves RNG and framing.
fill_map() px=9 py=9 dir=1
for y=6,11 do for x=7,11 do set_cell(x,y,tiles.floor) end end
arrival={x=9,y=8} set_cell(9,8,tiles.grate)
mons={{x=10,y=8,t=2,hp=28,mhp=28,mass=4,elite=true}}
srand(41) local expected=rnd() srand(41)
view_dirty=true _draw() flip() view_dirty=true _draw()
assert(stat(1)<1 and rnd()==expected,"openings exceed frame budget or change gameplay RNG")
assert(pget(0,vy0-1)==5 and pget(0,vy1+1)==5,"openings escape viewport")
printh("OUBLIETTE PASS: shaft all facings/overhead/world anchoring, wall occlusion, simultaneous openings and elite slime CPU/RNG/viewport")
_init=nil _draw=nil _update60=nil
'''
slime_checks = r'''
_init()
function slime(x,y,h,maxh,a)
 return {x=x,y=y,t=2,hp=h,mhp=maxh,atk=a,wake=0}
end
-- Both participants spend their action, regardless of list order.
for reverse=0,1 do
 new_run() fill_map() px=9 py=9 dir=1
 set_cell(9,9,tiles.floor) set_cell(9,8,tiles.floor) set_cell(10,8,tiles.floor)
 local a=slime(9,8,3,7,2)
 local b=slime(10,8,5,12,3)
 b.elite=true b.wake=8
 mons=reverse==0 and {a,b} or {b,a}
 items={}
 local survivor,absorbed=mons[1],mons[2]
 local x,y=survivor.x,survivor.y
 listen_turn()
 assert(survivor.hp==8 and survivor.mhp==19 and survivor.atk==5 and survivor.mass==2,"merge loses wounds or strength")
 assert(survivor.elite and survivor.wake==7,"merge loses elite/awake state")
 assert(survivor.x==x and survivor.y==y and hp==26 and turns==1,"merge also moves or attacks")
 assert(absorbed.hp==0 and not monster_at(absorbed.x,absorbed.y),"absorbed slime still occupies a tile")
 assert(xp==0 and gold==0 and #items==0,"absorption awards a kill")
 assert(reply=="slimes combine x2","nearby merge is silent")
 survivor.x=9 survivor.y=8
 listen_turn()
 assert(hp>=20 and hp<=22 and turns==2,"merged slime does not resume with combined attack")
end
-- A cluster takes multiple turns to combine; damage already dealt stays dealt.
new_run() fill_map() px=9 py=9 dir=1
set_cell(9,9,tiles.floor)
for x=8,10 do set_cell(x,8,tiles.floor) end
local a,b,c=slime(9,8,7,7,2),slime(10,8,7,7,2),slime(8,8,7,7,2)
mons={a,b,c} items={}
listen_turn()
assert(a.mass==2 and c.hp==7 and hp==26,"slime chain merges in one turn")
listen_turn()
assert(a.mass==3 and a.hp==21 and a.atk==6 and c.hp==0 and hp==26,"next-turn merge fails or attacks")
lvl=10 xp=0 gold=0
srand(21)
hit_monster(a,a.hp)
assert(xp==12 and gold==0 and #items<=1,"merged slime should scale only XP")
assert(not monster_at(9,8) and not monster_at(10,8) and not monster_at(8,8),"merged kill leaves an enemy")
-- Already-combined slimes add their masses rather than just one more unit.
a=slime(9,8,9,14,4) a.mass=2
b=slime(10,8,15,21,6) b.mass=3
mons={a,b}
monsters_act()
assert(a.mass==5 and a.hp==24 and a.mhp==35 and a.atk==10,"combined partners lose mass or stats")
-- Diagonal, separated, dead, and other-species neighbours cannot combine.
for kind=1,4 do
 fill_map() px=1 py=1
 a=slime(9,9,7,7,2)
 b=slime(kind==3 and 11 or 10,kind==2 and 10 or 9,7,7,2)
 if kind==1 then b.t=1 end
 if kind==4 then b.hp=0 end
 set_cell(a.x,a.y,tiles.floor) set_cell(b.x,b.y,tiles.floor)
 mons={a,b}
 monsters_act()
 assert(not a.mass and not b.mass and a.hp==7,"invalid slime partner combines")
end
-- Moving next to a partner cannot buy a second action in the same phase.
fill_map() px=9 py=9 dir=1 hp=26
for y=7,9 do set_cell(9,y,tiles.floor) end
set_cell(8,8,tiles.floor)
a=slime(9,7,7,7,2) b=slime(8,8,7,7,2)
mons={a,b}
monsters_act()
assert(a.y==8 and not a.mass and not b.mass and hp==26,"slime moves and combines in one turn")
monsters_act()
assert(a.mass==2 and b.hp==0 and hp==26,"adjacent pair cannot merge on following turn")
printh("OUBLIETTE PASS: slime merge actions/order/wounds/stats/elites/occupancy/rewards, multi-turn growth, partner rules, movement")
_init=nil _draw=nil _update60=nil
'''
slime_render_checks = r'''
_init() new_run()
function slime(x,y,h,maxh,a)
 return {x=x,y=y,t=2,hp=h,mhp=maxh,atk=a,wake=0}
end
-- Rendered slime area grows; a large slime remains clipped to the viewport.
local area=0
for mass=1,4 do
 cls(0)
 a=slime(5,9,7*mass,7*mass,2*mass) a.mass=mass
 draw_world_mon(a,rect_for_depth(1.5),1)
 local green=0
 for y=vy0,vy1 do
  for x=vx0,vx1 do if pget(x,y)==11 then green+=1 end end
 end
 assert(green>area,"merged slime does not visibly grow")
 area=green
end
new_run() fill_map() px=5 py=10 dir=1
for y=4,10 do set_cell(5,y,tiles.floor) end
a=slime(5,9,112,112,32) a.mass=16 a.elite=true
mons={a} items={}
_draw() flip() view_dirty=true _draw()
assert(stat(1)<1,"giant slime exceeds frame budget")
cls(7)
draw_visible_object({kind="monster",d=1,r=rect_for_depth(1.5),obj=a})
for y=0,127 do
 for x=0,127 do
  if x<vx0 or x>vx1 or y<vy0 or y>vy1 then
   assert(pget(x,y)==7,"giant slime escapes viewport")
  end
 end
end
printh("OUBLIETTE PASS: slime visible size, clipping and CPU budget")
_init=nil _draw=nil _update60=nil
'''
prisoner_layout_checks = r'''
_init()
local found=0
for seed=1,64 do
 srand(seed) new_run()
 if prisoner then
  found+=1
  assert(cell(prisoner.x,prisoner.y)==tiles.wall,"prisoner carves a passage")
  local neighbors=0
  for v in all(dirs) do
   local x,y=prisoner.x+v[1],prisoner.y+v[2]
   if open_cell(x,y) then
    neighbors+=1
    assert(cell(x,y)==tiles.floor and x+y>10,"door at entrance/grate")
    assert(prisoner.key==id(prisoner.x,prisoner.y)*2+(v[2]!=0 and 1 or 0),"door rendered on wrong face")
    local exits=0
    for w in all(dirs) do if open_cell(x+w[1],y+w[2]) then exits+=1 end end
    assert(exits<=2,"door not in secluded corner")
   end
  end
  assert(neighbors==1 and prisoner.trader and not prisoner.sold,"invalid prisoner placement/state")
 end
end
assert(found>0 and found<64,"prisoner missing or guaranteed")
local old_rnd=rnd
rnd=function(v) return v and v[1] or .8 end
place_prisoner() assert(not prisoner,"80% boundary spawns prisoner")
rnd=function(v) return v and v[1] or .799 end
place_prisoner() assert(prisoner,"below 80% fails to spawn")
fill_map() place_prisoner() assert(not prisoner,"empty map retains prisoner")
rnd=old_rnd
printh("OUBLIETTE PASS: prisoner 64 seeds, secluded solid wall, accessible face, spawn boundary, reset and no candidates")
_init=nil _draw=nil _update60=nil
'''
landmark_checks = r'''
_init() new_run() fill_map()
assert(next(marks)==nil,"stale landmark")
px=9 py=9 dir=1 mons={} items={}
set_cell(px,py,tiles.floor)
local key=id(9,8)*2+1
for mark=0,5 do
 theme=mark%4+1
 marks[key]=nil
 draw_view()
 memcpy(0xa000,0x6000,0x2000)
 marks[key]=mark
 srand(7) local expected=rnd() srand(7)
 flip() draw_view()
 assert(stat(1)<.5 and rnd()==expected,"landmark cpu or gameplay rng")
 assert(peek(0x5f54)==0 and peek(0x5f55)==0x60,"remapped video memory")
 local changed=0
 for offset=0,0x1fff do
  if peek(0x6000+offset)!=peek(0xa000+offset) then changed+=1 end
 end
 assert(changed>60,"missing landmark "..mark)
 memcpy(0xa000,0x6000,0x2000)
 dir=2 draw_view() dir=1 draw_view()
 for offset=0,0x1fff do
  assert(peek(0x6000+offset)==peek(0xa000+offset),"landmark moved on return")
 end
 assert(not z_action(),"landmark offers an action")
 walk(1)
 assert(state=="play" and px==9 and py==9 and turns==0 and msg=="stone refuses you","landmark is passable")
 shake=0
end
printh("OUBLIETTE PASS: six stable wall landmarks, no interactions, CPU, RNG and restored video memory")
_init=nil _draw=nil _update60=nil
'''
prisoner_door_checks = r'''
_init() new_run()
for facing=1,4 do
 fill_map() px=9 py=9 dir=facing
 set_cell(px,py,tiles.floor) mons={} items={}
 local x,y=front(1)
 local door={x=x,y=y,key=id(x,y)*2+(dirs[dir][2]!=0 and 1 or 0),trader=true}
 view_dirty=true _draw()
 memcpy(0xa000,0x6000,0x2000)
 prisoner=door
 srand(99) local expected=rnd() srand(99)
 flip() view_dirty=true _draw()
 assert(rnd()==expected and stat(1)<1,"door changes rng or exceeds frame budget")
 local changed=0
 for offset=0,0x1fff do
  if peek(0x6000+offset)!=peek(0xa000+offset) then changed+=1 end
 end
 assert(changed>20,"door invisible in facing")
 -- A second wall behind this one must not show through it.
 prisoner=nil view_dirty=true _draw()
 memcpy(0xa000,0x6000,0x2000)
 x,y=front(2)
 door.x=x door.y=y door.key=id(x,y)*2+(dirs[dir][2]!=0 and 1 or 0)
 prisoner=door view_dirty=true _draw()
 for offset=0,0x1fff do
  assert(peek(0x6000+offset)==peek(0xa000+offset),"hidden door leaks through wall")
 end
end
printh("OUBLIETTE PASS: prisoner door all facings, occlusion, RNG and frame budget")
_init=nil _draw=nil _update60=nil
'''
prisoner_trade_checks = r'''
_init()
local old_btnp,old_btn=btnp,btn
local key=-1
btnp=function(n) return n==key end
btn=function(n) return n==key end
function press(n)
 key=n _update60() key=-1 _update60()
end
for t in all({1,2,4,5,6}) do
 new_run() fill_map() px=9 py=9 dir=1
 set_cell(9,9,tiles.floor) set_cell(8,9,tiles.floor)
 mons={} items={}
 prisoner={x=9,y=8,key=id(9,8)*2+1,trader=true,t=t,name="item",price=20}
 gold=19
 local old=pots+keys+notches+def+food
 srand(99) local expected=rnd() srand(99)
 press(4)
 assert(state=="actions" and #action_list==2 and action_list[1].free and turns==0,"inspection spends turn or omits offer")
 assert(rnd()==expected,"inspection rerolls offer")
 press(4)
 assert(state=="actions" and gold==19 and not prisoner.sold and turns==0,"unaffordable trade charges player")
 press(5)
 press(2)
 assert(state=="actions" and px==9 and py==9 and turns==0,"door bump moves or spends turn")
 press(3) press(4)
 assert(state=="play" and gold==19 and turns==0,"leave charges player")
 gold=20
 mons={{x=8,y=9,t=2,hp=100,mhp=100,atk=2,wake=0}}
 press(4)
 key=4 _update60() _update60() key=-1 _update60()
 assert(state=="play" and gold==0 and prisoner.sold and turns==1 and hp<26,"purchase/held key skips enemy or duplicates charge")
 assert(pots+keys+notches+def+food==old+1 and #items==0,"wrong item or duplicate pickup")
 press(4)
 assert(#action_list==1 and action_list[1].n=="leave","sold offer replenishes")
 press(4)
 assert(turns==1 and gold==0,"sold prisoner charges again")
end
btnp=old_btnp btn=old_btn
printh("OUBLIETTE PASS: prisoner five items, free inspect/bump/leave, stable offer, insufficient gold, exact charge, held keys, enemy turn, sold out")
_init=nil _draw=nil _update60=nil
'''
motion_checks = r'''
_init() srand(7) new_run()
fill_map() mons={} items={} arrival=nil
-- Leave both surfaces visible across the whole width, including the edges.
cast_wall=function() return {d=8,u=0,side=false,key=1} end
_draw()
memcpy(0xa000,0x6000,0x2000)
function check_motion(dx,dy)
 flip()
 view_dirty=true _draw()
 assert(peek(0x5f54)==0,"sprite source not restored")
 -- Sample unfaded rows independently of the backdrop cache and its packing.
 for y in all({8,9,10,30,65,89,90,91}) do
  local ceiling=y<view_cy
  local z=(ceiling and 16.5 or 22)/abs(y-dy-view_cy)
  local ty=(ceiling and 80 or 32)+flr((z-.25)*2*16)%16
  local tx=ceiling and theme*16 or (theme-1)*32
  for x=vx0,vx1 do
   local u=flr((x-dx-view_cx)*z/38*16+8)%(ceiling and 16 or 32)
   assert(pget(x,y)==sget(tx+u,ty),"ground drift at "..x..","..y)
  end
 end
 for y in all({0,1,3,7,92,95,105,116,127}) do
  for a=y*64,y*64+63 do
   assert(peek(0x6000+a)==peek(0xa000+a),"camera moved frame or HUD")
  end
 end
end
for t=1,4 do
 theme=t
 for move in all({{-5,0},{5,0},{0,-2},{0,2}}) do
  motion_x,motion_y=move[1],move[2]
  for frame=6,0,-1 do
   motion_t=frame
   check_motion(flr(motion_x*frame/6+.5),flr(motion_y*frame/6+.5))
  end
  -- Maximum displacement when a hit coincides with the move.
  motion_t=6 turns=0
  for n=2,3 do
   shake=n
   check_motion(motion_x+n%3-1,motion_y+n%3-1)
  end
  shake=0
 end
end
printh("OUBLIETTE PASS: floor and ceiling during turns, steps, shake and settle, fixed HUD")
_init=nil _draw=nil _update60=nil
'''
trail_checks = r'''
_init() srand(7) new_run()
fill_map() px=9 py=9 dir=1 mons={} items={} arrival=nil
for y=6,9 do set_cell(9,y,tiles.floor) end
local start,near,far=id(9,9),id(9,8),id(9,6)
walk(-1) turn_right() turn_left()
assert(not trail[start] and not trail[near],"wall or rotation laid tracks")
mons={{x=9,y=8,t=1,hp=100,mhp=100,atk=1,wake=0}}
walk(1)
assert(not trail[start] and not trail[near],"bump attack laid tracks")
mons={} items={{x=9,y=8,t=1}}
use_z()
assert(trail[start]==dirs[1] and trail[near]==dirs[1] and not trail[far],"pickup step or unvisited tile")
turn_right() turn_left() walk(-1)
assert(trail[near]==dirs[1] and trail[start]==dirs[3],"lost approach on turn or retreat")
motion_t=0 shake=0 hurt_t=0 hit_t=0
-- Compare the same view with and without prints, including occluded tiles.
function compare(k,visible)
 trail={} draw_view()
 memcpy(0xa000,0x6000,0x2000)
 trail[k]=dirs[1]
 flip() draw_view()
 assert(stat(1)<.5,"track draw budget")
 local changed=false
 for i=0,0x1fff do
  if peek(0xa000+i)!=peek(0x6000+i) then
   assert(i>=64*vy0 and i<64*(vy1+1),"tracks outside viewport")
   changed=true
  end
 end
 assert(changed==visible,"track visibility "..k)
end
srand(41) local expected=rnd() srand(41)
compare(near,true) compare(far,true)
set_cell(9,8,tiles.wall) compare(far,false)
set_cell(9,8,tiles.grate) compare(near,false)
assert(rnd()==expected,"tracks changed rng")
new_run()
assert(not trail[near],"restart retained tracks")
printh("OUBLIETTE PASS: bootprints, turns, retreat, blocking, pickup, walls, grates, restart and rendering")
_init=nil _draw=nil _update60=nil
'''
hint_checks = r'''
_init() fill_map()
px=9 py=9 dir=1 state="play"
for y=4,9 do set_cell(9,y,tiles.floor) end
local free="no turn spent"
function hints(text,cost)
 cls() draw_hud()
 memcpy(0xa000,0x6000,0x2000)
 cls()
 if text then
  print(text,4,115,10)
  print("x menu",100,115,10)
  centered(cost or "1 turn / enemies act",122,6)
 end
 for i=114*64,0x1fff do
  assert(peek(0xa000+i)==peek(0x6000+i),"hint pixels: "..tostr(text))
 end
end
srand(7) local expected=rnd() srand(7)
msg_t=1 hints()
msg_t=0 state="dead" hints()
state="actions" hints()
state="play" hints("arrows move  z use","steps and turns let foes act")
hp=10 hints("arrows move  z use","steps and turns let foes act")
items={{x=9,y=8,t=1}} hints("up or z take item")
items[1].t=7 hints("z inspect chest",free)
items[1].y=9 hints("z inspect chest",free)
local rat={x=9,y=8,hp=4}
mons={rat} hints("up or z attack")
notches=2 hints("z throw -1 notch","up melee / 1 turn each")
lvl=7 hints("z throw -1 notch","up melee / 1 turn each")
notches=1 hints("z throw -1 notch -2 atk","up melee / 1 turn each")
assert(lock_break_hint()=="15% open / 25% loss -2 atk","first notch warning")
lvl=10 notches=2 hints("z throw -1 notch -2 atk","up melee / 1 turn each")
assert(lock_break_hint()=="20% open / 25% loss -2 atk","second notch warning")
notches=3 hints("z throw -1 notch","up melee / 1 turn each")
assert(lock_break_hint()=="25% open / 25% loss","spare notch warning")
lvl=1 notches=2
set_cell(9,9,tiles.grate) hints("z inspect grate",free)
set_cell(9,9,tiles.floor) items={}
rat.y=5 hints("z throw -1 notch")
rat.y=4 hints("arrows move  z use","steps and turns let foes act")
rat.y=5 set_cell(9,7,tiles.wall) hints("arrows move  z use","steps and turns let foes act")
set_cell(9,8,tiles.grate) hints("z inspect grate",free)
set_cell(9,8,tiles.wall) prisoner={x=9,y=8} hints("z talk",free)
assert(rnd()==expected and turns==0 and hp==10 and pots==1 and notches==2 and rat.hp==4,"preview acted")
-- The warning covers unseen flanks and takes precedence over full HP.
hp=maxhp rat.x=8 rat.y=9 open_actions()
assert(action_list[2].hint=="can't eat near foes" and not action_list[2].free,"missing combat warning")
rat.hp=0 open_actions()
assert(action_list[2].hint=="hp full / keep food","dead foe blocks meal")
hp-=1 open_actions()
assert(action_list[2].hint=="1 food +1hp","meal exceeds missing HP")
printh("OUBLIETTE PASS: idle hint pixels, action priority, costs, range, occlusion, RNG and Eat safety")
_init=nil _draw=nil _update60=nil
'''
feedback_checks = r'''
_init() srand(7) new_run()
local original_rnd=rnd
local key=-1
btnp=function(n) return n==key end
btn=btnp
function tap(n)
 key=n _update60()
 key=-1 _update60()
end
function scene()
 reset_player() fill_map()
 for y=7,11 do for x=7,11 do set_cell(x,y,tiles.floor) end end
 px=9 py=9 dir=1 hp=16 state="play" items={}
 mons={{x=8,y=9,t=3,hp=6,mhp=6,atk=2,wake=0}}
 rnd=function(n) return n and 1 or .99 end
end
-- Check the actual pixels, not just the strings left after the enemy phase.
function lines(a,b)
 assert(msg==a and reply==b and msg_t>0,"unexpected turn result: "..msg.." / "..tostr(reply))
 assert(#a<=30 and #b<=30,"feedback clipped")
 cls() draw_msg()
 memcpy(0xa000,0x6000,0x2000)
 cls()
 if a!="" then print(">",2,115,9) print(a,8,115,7) end
 print("!",2,122,8) print(b,8,122,15)
 for i=114*64,0x1fff do
  assert(peek(0xa000+i)==peek(0x6000+i),"feedback row differs")
 end
end
scene()
tap(5) tap(3) tap(4)
lines("can't eat in combat","bat flanks -3")
assert(turns==1 and food==3 and hp==13,"failed Eat changed cost")
mons={} tap(5) tap(3) tap(4)
assert(msg=="ration and a breath" and not reply and food==2 and hp==16,"stale hit on safe Eat")
scene() xp=6
add(mons,{x=9,y=8,t=2,hp=1,mhp=7,atk=2,wake=0})
tap(2)
lines("slime undone / level 2","bat flanks -2")
assert(turns==1 and lvl==2 and hp==29 and xp==0,"level-up and damage order")
scene() xp=2
add(mons,{x=9,y=8,t=5,hp=1,mhp=10,atk=4,wake=0})
tap(2)
lines("gob undone +3g / level 2","bat flanks -2")
assert(gold==3 and lvl==2,"goblin gold lost on level-up")
-- The same item should be reported with and without an incoming attack.
local labels=split("potion,iron key,6 gold,blade notches +1,shield +1,ration")
for kind=1,6 do
 for trade=0,1 do
  if trade==0 or kind!=3 then
   for attacked=0,1 do
    scene()
    if attacked==0 then mons={} else mons[1].t=2 end
    if trade==1 then
     gold=30
     prisoner={x=9,y=8,t=kind,trader=true,price=10,name="supplies"}
     set_cell(9,8,tiles.wall)
     tap(4) tap(4)
     assert(prisoner.sold and gold==20,"trade failed")
    else
     items={{x=9,y=8,t=kind}}
     if attacked==1 then mons[1].y=8 end
     tap(2)
     assert(#items==0,"pickup failed")
    end
    assert(turns==1,"acquisition turn cost")
    if attacked==0 then
     assert(msg==labels[kind] and not reply,"safe acquisition")
    else
     lines(labels[kind],kind==5 and "slime flanks -2" or "slime flanks -3")
    end
   end
  end
 end
end
scene()
tap(1)
lines("turn right","bat flanks -3")
mons[1].x=10 mons[1].y=8
tap(2)
lines("","bat flanks -3")
-- A notch from the chest can either increase the count or replace a broken one.
for wear in all({.25,.249}) do
 scene() notches=2
 items={{x=9,y=8,t=7}}
 local rolls={0,wear,21,.6,.4,1}
 rnd=function() return deli(rolls,1) end
 tap(4) tap(3) tap(4)
 local lost=wear<.25
 lines("chest 35g +1 notch"..(lost and " / notch -1" or ""),"bat flanks -3")
 assert(notches==(lost and 2 or 3) and #items==0 and turns==1,"chest notch or wear miscounted")
end
scene()
notches=1
rnd=function(n) return n and 1 or .2 end
items={{x=9,y=8,t=7}}
tap(4) tap(3) tap(4)
lines("lock holds / notch -1","bat flanks -3")
assert(notches==0 and state=="actions","broken notch retry")
scene()
keys=1 set_cell(9,8,tiles.grate)
tap(4) rnd=original_rnd tap(4)
assert(floor_n==2 and keys==0 and msg=="floor 2: moss" and sub(reply,1,10)=="bat flanks","descent hides enemy turn")
scene()
add(mons,{x=9,y=7,t=2,hp=7,mhp=7,atk=2,wake=0})
add(mons,{x=10,y=7,t=2,hp=7,mhp=7,atk=2,wake=0})
tap(0)
lines("turn left","bat hits -2")
for i=1,90 do _update60() end
cls() draw_msg()
assert(msg_t==0 and pget(2,115)==0 and pget(2,122)==0,"expired result")
scene() hp=1 tap(5) tap(3) tap(4)
lines("can't eat in combat","bat flanks -3")
assert(state=="dead" and rest_death,"lost death or achievement")
rnd=original_rnd tap(4)
assert(state=="play" and not reply and msg=="you land below an open shaft.","stale reply on restart")
printh("OUBLIETTE PASS: two feedback rows, Eat, level-up, pickups, purchases, lock, merge, expiry and restart")
_init=nil _draw=nil _update60=nil
'''
combat_audio_checks = r'''
_init()
fill_map() px=9 py=9 dir=1
rooms={} items={}
for y=7,10 do set_cell(9,y,tiles.floor) end
local sounds,roll="",0
sfx=function(n,ch) sounds..=n.."/"..ch.." " end
rnd=function(n) return n==16 and roll or 0 end
local function rat(y,h)
 return {x=9,y=y,t=1,hp=h,mhp=h,wake=0,atk=2}
end
local function check(expected)
 assert(sounds==expected,"combat audio: "..sounds)
 sounds=""
end
mons={rat(8,10)}
hit_monster(mons[1])
check("12/0 1/1 ")
notches=1 mons={rat(7,10)}
throw_blade(mons[1])
check("13/0 ")
mons={} pots=5
for r in all({6,10,14,15}) do
 roll=r throw_potion()
 check("")
end
-- Fire kills one rat, levels up and leaves two attackers to break two shields.
roll=0 xp=9 def=1 mons={rat(9,1),rat(8,20),rat(10,20)}
mons[1].x=8 set_cell(8,9,tiles.floor)
throw_potion()
assert(shield_loss==2 and def==0 and lvl==2,"shield loss after level")
check("14/0 16/3 1/1 1/1 15/2 ")
printh("OUBLIETTE PASS: separate combat channels, potion rolls and one crack per turn")
_init=nil _draw=nil _update60=nil
'''
wall_audio_checks = r'''
_init()
fill_map() px=8 py=8 dir=1
set_cell(px,py,tiles.floor)
local sound,health=nil,hp
sfx=function(n) sound=n end
for t=1,4 do
 theme=t
 local wave=0x3200+68*(3+t)
 assert(peek(wave+66)==128 and peek(wave+65)==1,"wall waveform flags")
 local note=peek2(wave+68*4)
 assert(note&0x81c0==0x8000+(3+t)*64,"knock uses wrong waveform")
 for step=-1,1,2 do
  sound=nil
  walk(step)
  assert(sound==7+t and msg=="stone refuses you","wrong wall sound")
  assert(turns==0 and hp==health and px==8 and py==8,"wall collision spent a turn or health")
 end
end
sound=nil
prisoner={x=8,y=7,trader=true,name="potion",price=18}
walk(1)
assert(state=="actions" and not sound,"prisoner door played a knock")
take_hit({x=8,y=7,t=1,atk=2})
assert(sound==1,"damage lost its own cue")
printh("OUBLIETTE PASS: four wall instruments, forward/back bumps, prisoner door and damage cue")
_init=nil _draw=nil _update60=nil
'''
effects_checks = r'''
_init() srand(7) new_run()
fill_map() px=9 py=9 dir=1
for y=7,11 do for x=7,11 do set_cell(x,y,tiles.floor) end end
mons={} items={}
local old_btnp,old_btn=btnp,btn
local key=2
btnp=function(n) return n==key end
btn=function(n) return n==key end
_update60()
assert(py==8 and turns==1 and motion_t>0,"walk feedback delays action")
key=1 _update60()
assert(dir==2 and turns==2,"animation swallows next input")
key=-1
srand(99) local expected=rnd() srand(99)
for frame=1,50 do _update60() end
assert(rnd()==expected and turns==2 and py==8,"idle effects advance simulation or rng")
assert(motion_t==0,"motion never settles")
local x,y=front(1)
mons={{x=x,y=y,t=1,hp=100,mhp=100,atk=3,wake=0}}
hit_monster(mons[1],1)
assert(hit_t>0 and hurt_t>0 and turns==3,"retaliation erases outgoing hit feedback")
-- Force multiple losses to verify aggregation independently of breakage RNG.
local old_act=monsters_act
def=2
monsters_act=function() def=0 return "2 foes hit -6 / shield -2" end
tick()
assert(shield_t>0 and shield_loss==2 and def==0,"later attackers hide equipment loss")
monsters_act=old_act
for frame=1,50 do _update60() end
assert(hit_t==0 and hurt_t==0 and shield_t==0 and turns==4,"feedback timers spend turns or persist")
hit_t=10 hurt_t=10 shield_t=45 motion_t=6
new_run()
assert(hit_t+hurt_t+shield_t+motion_t==0,"restart retains effects")
btnp=old_btnp btn=old_btn
printh("OUBLIETTE PASS: immediate movement/input, idle RNG/turns, simultaneous hit/hurt, equipment-loss persistence, expiry/restart")
_init=nil _draw=nil _update60=nil
'''
for asset in ("audio", "landmarks"):
    subprocess.run([sys.executable, "-B", root / f"scripts/oubliette-{asset}.py", "--check"], check=True)
with tempfile.TemporaryDirectory(prefix="oubliette-check-") as tmp:
    for name, fixture in (("full_cart", '\n_init() new_run() _draw() printh("OUBLIETTE PASS: full cartridge startup/draw") _init=nil _draw=nil _update60=nil\n'), ("landmarks", landmark_checks), ("wall_audio", wall_audio_checks), ("combat_audio", combat_audio_checks), ("potions", potion_checks), ("gold", gold_checks), ("pursuit", pursuit_checks), ("tracks", trail_checks), ("menu_render", menu_render_checks), ("prisoner_door", prisoner_door_checks), ("prisoner_layout", prisoner_layout_checks), ("prisoner_trade", prisoner_trade_checks), ("core", checks), ("palette", palette_checks), ("fade", fade_checks), ("listen", listen_checks), ("rest", rest_checks), ("geometry", geometry_checks), ("mechanics", mechanics_checks), ("combat", combat_checks), ("shield", shield_checks), ("menu", menu_checks), ("chest", chest_checks), ("grate", grate_checks), ("lock_notch", lock_notch_checks), ("openings", opening_checks), ("slime", slime_checks), ("slime_render", slime_render_checks), ("motion", motion_checks), ("effects", effects_checks), ("feedback", feedback_checks), ("hints", hint_checks)):
        target = Path(tmp) / f"{name}.p8"
        target.write_text(cart.replace("__gfx__", fixture + "__gfx__", 1) if name == "full_cart" else check_cart(cart, fixture))
        try:
            result = subprocess.run(
                ["/Applications/PICO-8.app/Contents/MacOS/pico8", "-x", str(target)],
                capture_output=True, text=True, timeout=30,
            )
        except subprocess.TimeoutExpired as error:
            print((error.stdout or b"").decode(), end="")
            print((error.stderr or b"").decode(), end="")
            raise
        print(result.stdout, end="")
        print(result.stderr, end="")
        assert result.returncode == 0 and "OUBLIETTE PASS" in result.stdout, f"PICO-8 {name} checks failed"

# Reuse the native measurements for both budget checks.
for check in ("check-render", "check-tokens"):
    subprocess.run([sys.executable, "-B", root / "scripts/measure-oubliette.py", check],
                   check=True, timeout=100)

# A short recording exercises every input policy and the fresh-cart replay.
with tempfile.TemporaryDirectory(prefix="oubliette-monkey-") as tmp:
    directory = Path(tmp) / "recordings"
    runner = [sys.executable, "-B", root / "scripts/monkey-lives.py"]
    subprocess.run([*runner, "--limit", "300", "--output", directory], check=True, timeout=90)
    policies = json.loads((directory / "summary.json").read_text())["policies"]
    assert policies["curious"]["reached"]["2"] == 1, "explorer stuck on floor one"
    # On seed 1, the first throw follows a flank and consumes exactly one turn.
    early, between = (json.loads((directory / f"{name}-1.json").read_text())["events"]
                      for name in ("early", "between"))
    turn = next((i for i, (a, b) in enumerate(zip(early, between)) if a != b), None)
    assert turn and "flanks -" in early[turn-1], "missing shared flank before throw"
    assert "turn right" in between[turn] and "nothing happens" in early[turn+2]
    assert [int(e.split()[2]) for e in early[turn-1:turn+3]] == [25, 25, 25, 26]
    assert [int(e.split()[9]) for e in early[turn-1:turn+3]] == [1, 1, 1, 0]
    # The first change must be declining vs spending the last key at a chest.
    comparison = json.loads((directory / "comparison.json").read_text())
    pair, = comparison["pairs"]
    greedy = json.loads((directory / "greedy-1.json").read_text())
    i = pair["first_input"]
    assert i and pair["first_event"] == i and pair["seed"] == 1
    assert between[i-1].startswith("actions ") and between[i-1].split()[10] == "1"
    assert between[i].split()[10] == "1" and greedy["events"][i].split()[10] == "0"
    assert "chest " in greedy["events"][i] and comparison["totals"]["last_key_chest"] == [0, 1]
    assert comparison["tied"] == 1 and comparison["identical"] == 0
    assert pair["right"]["outcome"] == "limit"
    # Shopper turns toward the F2 cell. Inspecting is free, and buying takes a turn.
    shopping = json.loads((directory / "shopping.json").read_text())
    assert (shopping["left_policy"], shopping["right_policy"]) == ("greedy", "shopper")
    assert shopping["totals"]["gold_spent"] == [0, 10]
    shopper = json.loads((directory / "shopper-1.json").read_text())
    offer, sale = shopper["trades"]
    assert offer["action"] == "offer" and offer["item"] == "ration" and offer["floor"] == 2
    assert sale == dict(offer, action="buy", input=offer["input"]+1)
    i = offer["input"]
    assert shopper["inputs"][i-1:i+1] == [4, 16]
    before, menu, after = (e.split() for e in shopper["events"][i-1:i+2])
    assert menu[0] == "actions" and before[2] == menu[2] and int(after[2]) == int(menu[2])+1
    assert int(menu[11]) == offer["wallet"] == int(after[11])+offer["price"]
    assert int(after[12]) == int(menu[12])+1
    assert policies["shopper"]["runs"][0]["items_bought"] == {"ration": 1}
    # Veteran turns away at Shopper's first grate, explores new squares, then returns.
    preparation = json.loads((directory / "veteran.json").read_text())
    assert (preparation["left_policy"], preparation["right_policy"]) == ("shopper", "veteran")
    pair, = preparation["pairs"]
    i = pair["first_input"]
    veteran = json.loads((directory / "veteran-1.json").read_text())
    assert i and i == pair["first_event"] and shopper["inputs"][i-1] == 4
    assert veteran["inputs"][i-1] in (1, 2)
    assert shopper["events"][i].startswith("actions 1 ") and shopper["events"][i+1].startswith("play 2 ")
    grate = shopper["events"][i].split()[3:5]
    rows = [e.split() for e in veteran["events"]]
    descent = next(j for j, row in enumerate(rows) if row[1] == "2")
    assert rows[descent-1][3:5] == grate
    visited = {tuple(row[3:5]) for row in rows[:i]}
    assert any(tuple(row[3:5]) not in visited and row[3:5] != grate for row in rows[i:descent])
    # On seed 28 the same approach faces a grate on F3 and F4. Only F3 defers it.
    deep = Path(tmp) / "deep"
    subprocess.run([*runner, "--mode", "veteran-pair", "--first-seed", "28", "--limit", "930",
                    "--output", deep], check=True, timeout=60)
    pair, = json.loads((deep / "comparison.json").read_text())["pairs"]
    assert pair["right"]["visited_floors"] == [1, 2, 3, 4, 5]
    rows = [e.split() for e in json.loads((deep / "veteran-28.json").read_text())["events"]]
    for floor in ("3", "4"):
        seen = next(j for j, row in enumerate(rows) if row[1] == floor and row[3:6] == ["16", "8", "3"])
        stepped = next(j for j, row in enumerate(rows) if row[1] == floor and row[3:5] == ["16", "9"])
        assert rows[stepped][0] == "actions" and (stepped == seen+1) == (floor == "4")
    # Seed 8 leaves with 12 gold, then returns with exactly 30 for the same notch.
    returning = Path(tmp) / "returning"
    subprocess.run([*runner, "--mode", "shop-pair", "--first-seed", "8", "--limit", "200",
                    "--output", returning], check=True, timeout=45)
    report = json.loads((returning / "comparison.json").read_text())
    assert report["totals"]["offers"] == [0, 1] and report["totals"]["bought_after_saving"] == [0, 1]
    assert report["totals"]["affordable_at_first_visit"] == [0, 0]
    purchase = json.loads((returning / "shopper-8.json").read_text())
    offer, sale = purchase["trades"]
    assert offer["item"] == sale["item"] == "blade notch" and offer["wallet"] == 12
    assert sale["wallet"] == sale["price"] == 30 and purchase["inputs"][offer["input"]] == 32
    assert purchase["events"][sale["input"]].split()[11] == "0"
    sale["price"] += 1
    tampered = Path(tmp) / "tampered.json"
    tampered.write_text(json.dumps(purchase))
    result = subprocess.run([*runner, "--replay", tampered], capture_output=True, text=True, timeout=75)
    assert result.returncode and "Replay diverged on prisoner trades" in result.stderr
    # Saved batches must pair by seed and reject unequal input budgets.
    saved = [*runner, "--compare", directory, "greedy", directory, "between"]
    reverse = Path(tmp) / "reverse"
    subprocess.run([*saved, "--output", reverse], check=True, timeout=10)
    assert json.loads((reverse / "comparison.json").read_text())["totals"]["chest_key"] == [1, 0]
    other = Path(tmp) / "other"
    other.mkdir()
    for field in ("limit", "seed"):
        changed = json.loads((directory / "summary.json").read_text())
        if field == "limit":
            changed["limit"] += 1
        else:
            changed["policies"]["between"]["runs"][0]["seed"] += 1
        (other / "summary.json").write_text(json.dumps(changed))
        result = subprocess.run([*runner, "--compare", directory, "greedy", other, "between",
                                 "--output", other / field], capture_output=True, text=True, timeout=10)
        assert result.returncode and "identical seed sets and input limits" in result.stderr
    sample = directory / "monkey-1.json"
    record = json.loads(sample.read_text())
    assert any(code >= 64 for code in record["inputs"]), "no held inputs"
    assert any((code & 63).bit_count() > 1 for code in record["inputs"]), "no simultaneous inputs"
    record["events"][1] = "incorrect state"
    sample.write_text(json.dumps(record))
    result = subprocess.run([*runner, "--replay", sample], capture_output=True, text=True, timeout=75)
    assert result.returncode and "Replay diverged at input 1" in result.stderr, result.stderr
    print("OUBLIETTE PASS: Monkey Lives holds, simultaneous inputs, descent, potions, paired keys, shopping, Veteran exploration and replay drift")
