-- Test-only landing targets (x, surface y). Negative y means cross above this height.
-- The pilot knows the route but has to make every jump using the buttons.
local routes={
 "11,105,30,89,14,73,30,57,15,41,28,25,52,25,64,120,93,120,94,109,114,93,97,77,114,61,98,45,119,29",
 "114,80,8,120,103,120,120,112",
 "11,105,23,89,11,73,23,57,14,41,30,30,55,57,41,73,54,89,41,105,52,120,73,120,73,105,87,89,73,73,87,57,73,41,87,30,107,41,120,57,106,73,119,89,127,120,121,120,119,113",
 "17,33,40,-17,51,93,83,105,85,93,103,-76,126,112,120,112",
 "45,109,62,120,90,120,95,105,109,89,95,73,109,57,95,41,115,27",
 "90,37,71,-25,13,54,20,78,36,78,53,-65,114,96,108,120,95,120,76,-107,24,120,8,112",
 "11,105,25,89,11,73,25,57,13,41,26,25,89,-34,103,69,116,89,94,105,87,89,84,73,67,58,52,67",
 "23,53,10,73,23,93,12,120,40,120,41,105,54,89,41,73,54,57,41,41,54,25,68,-34,73,63,86,83,75,103,105,120,105,105,119,89,105,73,119,57,105,41,116,25",
 "111,120,110,104,108,88,14,88,14,73,20,56,112,55,110,41,109,25,8,24",
 "10,105,21,89,10,73,21,57,10,41,22,25,88,-32,115,45,106,66,117,86,102,106,84,120,41,120,41,105,53,89,41,73,53,57,71,53,84,53"
}
local held,old=0,0
btn=function(i) return held&(1<<i)!=0 end
btnp=function(i) return btn(i) and old&(1<<i)==0 end
sfx=function() end
local route,step,level,attempt
local function climb()
 if clear_t>0 then return 0 end
 if level!=room_id or attempt!=tries then
  attempt=tries
  level=room_id
  route=split(routes[level])
  step=1
 end
 local p=player
 -- Shaker tries to shed carried pixels before its next jump.
 if shaker and p.grounded and #p.cells>1 then
  return held==1 and 2 or 1
 end
 local x,y=p.x,p.y
 for c in all(p.cells) do y=max(y,p.y+c.y) end
 local target=route[step+1]
 local reached=target<0 and y<=-target or p.grounded and abs(y-target)<5
 -- Growth or a jump over sand can skip a planned landing.
 local ahead=step+2<=#route and p.grounded and abs(x-route[step+2])<4 and abs(y-route[step+3])<5
 if step+2<=#route and (ahead or reached and abs(x-route[step])<4) then
  step+=2
 elseif p.grounded and step>1 and target>0 and y-target>25 and route[step-1]>target then
  -- A missed landing put us more than a full jump below the next ledge.
  step-=2
 end
 local dx=route[step]-x
 local steering=dx-3*p.dx
 local move=steering>1 and 2 or steering< -1 and 1 or 0
 if route[step]==127 then move=2 end -- hug the wall for LV3's one-pixel drop
 local higher=y>abs(route[step+1])+4 and abs(dx)<24
 local blocked=abs(dx)>5 and p.dx==0 and old&move!=0
 if p.grounded and (higher or blocked) then
  move+=16
 elseif held&16!=0 and p.dy<-.8 then
  move+=16
 end
 return move
end

srand(seed)
_init()
if start>1 then room_id=start load_room(start) end
if clean then
 -- Isolated geometry check only. The other policies get live hazards.
 update_lava=function() lava_drops={} end
 update_sand=function() end
end
assert(#routes==#rooms,"missing route")
for tick=1,limit do
 old=held
 if tape then held=tonum("0x"..sub(tape,tick*2-1,tick*2))
 else held=climb() end
 _update60()
 -- Screen shake consumes the game rng. Other frames are safe to skip.
 if shake>0 then _draw() end
 local x,y=flr(player.x),flr(player.y)
 printh("f "..held.." "..room_id.." "..x.." "..y.." "..#player.cells.." "..tries.." "..loops.." "..zoom_level.." "..clear_t)
 assert(x>=0 and x<128 and y>=0 and y<=120 and #player.cells>0,"body bounds")
 assert(not collides_player(),"body embedded in terrain")
 if loops>0 or (single and room_id!=start) then break end
end
printh("PIXELS MONKEY COMPLETE")
_init=nil _update60=nil _draw=nil
