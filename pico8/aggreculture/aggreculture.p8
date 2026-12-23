pico-8 cartridge // http://www.pico-8.com
version 43
__lua__
-- aggreculture
-- homestead sketch v1

run_seed=186

function _init()
 mode="seed_select"
end

function reset_farm()
 p={x=94,y=92,dx=0,dy=1}
 plots={}
 goal=5+flr(rnd(4))
 seeds=3+flr(rnd(3))
 harvest=0
 tick=0
 growth_rate=120+flr(rnd(5))*15
 spawn_base=260+flr(rnd(5))*20
 spawn_t=spawn_base
 blight_speed=.35+rnd(.2)
 crop_col=rnd(1)<.5 and 10 or 11
 crop_leaf=11
 swing_t=0
 strike_t=0
 result_t=0
 loss_t=0
 active_tool=1
 z_hold=0
 z_ready=false
 for row=0,3 do
  for col=0,5 do
   add(plots,{x=10+col*11,y=24+row*11,s=0,age=0})
  end
 end
 generate_map()
 enter_room(1,1,94,92)
 msg="brown plots: till then plant"
 msg_t=240
end

function start_overworld()
 srand(run_seed)
 reset_farm()
 mode="overworld"
 sfx(0)
end

function _update60()
 if mode=="seed_select" then
  update_seed_select()
  return
 end
 if mode=="tool_menu" then
  update_tool_menu()
  return
 end
 if mode=="win" then
  if btnp(4) or btnp(5) then
   mode="seed_select"
  end
  return
 end

 tick+=1
 if msg_t>0 then msg_t-=1 end
 if swing_t>0 then swing_t-=1 end
 if result_t>0 then result_t-=1 end
 if loss_t>0 then loss_t-=1 end
 update_player()
 update_crops()
 if wx==1 and wy==1 then
  update_pests()
  spawn_t-=1
  if spawn_t<=0 then
   spawn_blight()
   spawn_t=max(140,spawn_base-harvest*18)
  end
 end

 update_tool_input()
 if mode=="overworld" and btnp(5) then use_active_tool() end
 -- Remember a recent strike opportunity without extending the hit range.
 if active_tool!=1 or mode!="overworld" then strike_t=0
 elseif #pests>0 and strike_target() then strike_t=12
 elseif strike_t>0 then strike_t-=1 end
end

function update_tool_input()
 if not z_ready then
  if not btn(4) then z_ready=true end
  return
 end
 if btn(4) then
  z_hold+=1
  if z_hold>=24 then
   mode="tool_menu"
   sfx(2)
  end
 elseif z_hold>0 then
  active_tool=3-active_tool
  z_hold=0
  say("x tool: "..tool_name())
  sfx(2)
 end
end

function update_tool_menu()
 if btnp(0) or btnp(2) then
  active_tool=1
  sfx(1)
 end
 if btnp(1) or btnp(3) then
  active_tool=2
  sfx(1)
 end
 if not btn(4) then
  mode="overworld"
  z_hold=0
  say("x tool: "..tool_name())
 end
end

function tool_name()
 return active_tool==1 and "hoe" or "farm"
end

function update_seed_select()
 local changed=false
 if btnp(0) then run_seed-=1 changed=true end
 if btnp(1) then run_seed+=1 changed=true end
 if btnp(2) then run_seed+=100 changed=true end
 if btnp(3) then run_seed-=100 changed=true end
 run_seed=(run_seed+10000)%10000
 if changed then sfx(1) end
 if btnp(5) then
  run_seed=flr(rnd(10000))
  sfx(2)
 end
 if btnp(4) then start_overworld() end
end

function seed_text()
 local s=tostr(run_seed)
 while #s<4 do s="0"..s end
 return s
end

function room_at(x,y)
 if x<0 or x>2 or y<0 or y>2 then return nil end
 return rooms[y*3+x+1]
end

function connect_rooms(x,y,dx,dy)
 local a=room_at(x,y)
 local b=room_at(x+dx,y+dy)
 if not a or not b then return end
 if dx==1 then a.exits.e=true b.exits.w=true end
 if dx==-1 then a.exits.w=true b.exits.e=true end
 if dy==1 then a.exits.s=true b.exits.n=true end
 if dy==-1 then a.exits.n=true b.exits.s=true end
end

function generate_map()
 rooms={}
 for y=0,2 do
  for x=0,2 do
   add(rooms,{
    x=x,y=y,
    biome=flr(rnd(3))+1,
    exits={n=false,e=false,s=false,w=false},
    obstacles={},supplies={},pests={},plots={},marks={}
   })
  end
 end
 room_at(1,1).biome=0

 -- every room gets a route toward the farm
 for y=0,2 do
  for x=0,2 do
   if x<1 then connect_rooms(x,y,1,0)
   elseif x>1 then connect_rooms(x,y,-1,0)
   elseif y<1 then connect_rooms(x,y,0,1)
   elseif y>1 then connect_rooms(x,y,0,-1) end
  end
 end

 -- the seed adds optional loops to the guaranteed routes
 for y=0,2 do
  for x=0,1 do
   if rnd(1)<.4 then connect_rooms(x,y,1,0) end
  end
 end
 for y=0,1 do
  for x=0,2 do
   if rnd(1)<.4 then connect_rooms(x,y,0,1) end
  end
 end

 for r in all(rooms) do generate_room(r) end
 room_at(1,1).plots=plots
end

function generate_room(r)
 local obstacle_count=r.biome==0 and 3 or 7+flr(rnd(5))
 local supply_count=r.biome==0 and 2 or 1+flr(rnd(3))
 for i=1,obstacle_count do
  local x,y=find_open_spot(r)
  add(r.obstacles,{x=x,y=y,k=flr(rnd(2))+1})
 end
 for i=1,supply_count do
  local x,y=find_open_spot(r)
  add(r.supplies,{x=x,y=y})
 end
end

function find_open_spot(r)
 for tries=1,40 do
  local x=8+flr(rnd(113))
  local y=22+flr(rnd(84))
  if open_spot(r,x,y) then return x,y end
 end
 return 60+rnd(12),100+rnd(8)
end

function open_spot(r,x,y)
 if r.biome==0 then
  if x<79 and y<78 then return false end
  if x>78 and y<64 then return false end
  if x<43 and y>86 then return false end
  if abs(x-94)+abs(y-92)<18 then return false end
 end
 if r.exits.n and y<30 and abs(x-64)<13 then return false end
 if r.exits.s and y>96 and abs(x-64)<13 then return false end
 if r.exits.w and x<24 and abs(y-64)<13 then return false end
 if r.exits.e and x>104 and abs(y-64)<13 then return false end
 for o in all(r.obstacles) do
  if abs(x-o.x)+abs(y-o.y)<11 then return false end
 end
 for s in all(r.supplies) do
  if abs(x-s.x)+abs(y-s.y)<9 then return false end
 end
 return true
end

function enter_room(x,y,px,py)
 strike_t=0
 wx=x wy=y
 local r=room_at(wx,wy)
 obstacles=r.obstacles
 supplies=r.supplies
 pests=r.pests
 plots=r.plots
 marks=r.marks
 p.x=px p.y=py
 say(biome_name(r.biome).." "..(wx+1)..","..(wy+1))
end

function biome_name(b)
 if b==0 then return "homestead" end
 if b==1 then return "meadow" end
 if b==2 then return "grove" end
 return "stonewild"
end

function update_player()
 local mx=0
 local my=0
 if btn(0) then mx=-1 end
 if btn(1) then mx=1 end
 if btn(2) then my=-1 end
 if btn(3) then my=1 end

 if mx!=0 or my!=0 then
  if mx!=0 and my!=0 then mx*=.7 my*=.7 end
  local nx=p.x+mx
  local ny=p.y+my
  if not blocked(nx,p.y) then p.x=nx end
  if not blocked(p.x,ny) then p.y=ny end
  if abs(mx)>abs(my) then
   p.dx=sgn(mx) p.dy=0
  else
   p.dx=0 p.dy=sgn(my)
  end
  collect_supplies()
  try_travel()
 end
end

function in_gate(v)
 return abs(v-64)<=10
end

function blocked(x,y)
 local r=room_at(wx,wy)
 if x<2 and (not r.exits.w or not in_gate(y)) then return true end
 if x>125 and (not r.exits.e or not in_gate(y)) then return true end
 if y<16 and (not r.exits.n or not in_gate(x)) then return true end
 if y>111 and (not r.exits.s or not in_gate(x)) then return true end
 if r.biome==0 then
  if x>81 and y>18 and y<53 then return true end
  if x<42 and y>88 then return true end
 end
 for o in all(obstacles) do
  if abs(x-o.x)<5 and abs(y-o.y)<5 then return true end
 end
 return false
end

function try_travel()
 if p.x<0 then
  enter_room(wx-1,wy,123,p.y)
 elseif p.x>127 then
  enter_room(wx+1,wy,4,p.y)
 elseif p.y<13 then
  enter_room(wx,wy-1,p.x,108)
 elseif p.y>114 then
  enter_room(wx,wy+1,p.x,19)
 end
end

function collect_supplies()
 for i=#supplies,1,-1 do
  local s=supplies[i]
  if abs(p.x-s.x)+abs(p.y-s.y)<7 then
   deli(supplies,i)
   seeds+=1
   say("found a wild seed")
   sfx(4)
  end
 end
end

function in_swing(e,x,y)
 return abs(e.x-x)+abs(e.y-y)<12
end

function strike_target()
 local x,y=p.x+p.dx*10,p.y+p.dy*10
 for e in all(pests) do
  if in_swing(e,x,y) then return true,x,y end
 end
 return false,x,y
end

function plot_ahead()
 local x,y=p.x+p.dx*7,p.y+p.dy*7
 for q in all(plots) do
  if abs(q.x+4-x)<7 and abs(q.y+4-y)<7 then return q end
 end
 return nil,x,y
end

-- Preview and input share the same reach, snap and target priority.
function tool_target()
 if active_tool==2 then
  local q,x,y=plot_ahead()
  if not q then return "face a plot",x,y end
  local action="till"
  if q.s==1 then action=seeds>0 and "plant" or "no seeds"
  elseif q.s==2 then action="growing"
  elseif q.s==3 then action="harvest" end
  return action,q.x+4,q.y+4,q
 end

 local hit,x,y=strike_target()
 if hit then return "strike",x,y end
 local tx,ty=flr(x/9)*9,flr(y/9)*9
 if plot_near(tx,ty) then
  -- A snapped dig can overlap multiple plots. Highlight the one Farm will use.
  local q=plot_ahead()
  if q then return "farm plot",q.x+4,q.y+4,q end
  return "blocked",x,y
 end
 local reason=dig_block(tx,ty)
 if reason=="exit path" then return reason,tx+4,ty+4 end
 if reason then return reason,x,y end
 return "dig",tx+4,ty+4
end

function use_active_tool()
 local action,x,y,q=tool_target()
 if active_tool==2 then
  use_plot(q,action)
  return
 end
 swing_t=10
 if strike_t>0 and action!="strike" then
  result="strike missed"
  result_t=90
 end
 strike_t=0
 if action=="strike" then
  local hits=0
  for i=#pests,1,-1 do
   if in_swing(pests[i],x,y) then
    deli(pests,i)
    hits+=1
   end
  end
  seeds+=hits
  result=hits==1 and "cleared +1 seed" or "clear! +"..hits.." seeds"
  result_t=120
  msg_t=0
  sfx(4)
 elseif action=="dig" then
  work_ground(x-4,y-4)
 else
  if action=="exit path" then say("exit path: walk, no digging")
  elseif action=="map edge" then say("cross only at arrows")
  elseif action=="farm plot" then say("tap z for farm, then x")
  else say("clear ground needed") end
  sfx(3)
 end
end

function use_plot(q,action)
 if not q then
  say("face a garden plot")
  sfx(3)
 elseif action=="till" then
  q.s=1
  say(seeds>0 and "soil tilled! x to plant" or "soil tilled! find seeds")
  sfx(1)
 elseif action=="no seeds" then
  say("no seeds--harvest or defend")
  sfx(3)
 elseif action=="plant" then
  q.s=2 q.age=0 seeds-=1
  say("seed planted")
  sfx(2)
 elseif action=="growing" then
  say("still growing")
  sfx(3)
 elseif action=="harvest" then
  q.s=1 q.age=0
  harvest+=1 seeds+=2
  say("harvest! seeds returned")
  sfx(4)
  if harvest>=goal then
   mode="win"
   sfx(5)
  end
 end
end

function update_crops()
 if tick%growth_rate!=0 then return end
 for r in all(rooms) do
  for q in all(r.plots) do
   if q.s==2 then
    q.age+=1
    if q.age>=3 then q.s=3 end
   end
  end
 end
end

function any_crop()
 for q in all(plots) do
  if q.s>=2 then return true end
 end
 return false
end

function nearest_crop(e)
 local best=nil
 local bd=999
 for q in all(plots) do
  if q.s>=2 then
   local d=abs(e.x-q.x-4)+abs(e.y-q.y-4)
   if d<bd then bd=d best=q end
  end
 end
 return best
end

function spawn_blight()
 if #pests>=4 or not any_crop() then return end
 local side=flr(rnd(4))
 local e={x=2,y=16+rnd(108),step=0}
 if side==1 then e.x=125 end
 if side==2 then e.x=44+rnd(36) e.y=16 end
 if side==3 then e.x=44+rnd(36) e.y=125 end
 add(pests,e)
 say("a blight smells the field!")
 sfx(6)
end

function update_pests()
 if tick%3!=0 then return end
 for i=#pests,1,-1 do
  local e=pests[i]
  local q=nearest_crop(e)
  if q then
   local tx=q.x+4
   local ty=q.y+4
   if abs(e.x-tx)+abs(e.y-ty)<5 then
    q.s=1 q.age=0
    deli(pests,i)
    loss_t=120
    msg_t=0
    sfx(7)
   else
    if abs(tx-e.x)>1 then e.x+=sgn(tx-e.x)*blight_speed end
    if abs(ty-e.y)>1 then e.y+=sgn(ty-e.y)*blight_speed end
   end
  end
 end
end

function work_ground(tx,ty)
 local mark,mi=find_mark(tx,ty)
 if not mark then
  mark={x=tx,y=ty,h=0}
  add(marks,mark)
  mi=#marks
 end
 mark.h+=1
 local need=hoe_need(room_at(wx,wy).biome)
 if mark.h>=need then
  deli(marks,mi)
  add(plots,{x=tx,y=ty,s=1,age=0})
  say("new farm plot ready")
  sfx(4)
 else
  say("working soil "..mark.h.."/"..need)
  sfx(1)
 end
end

function hoe_need(b)
 if b==2 then return 3 end
 if b==3 then return 4 end
 return 2
end

function find_mark(x,y)
 for i=1,#marks do
  local m=marks[i]
  if m.x==x and m.y==y then return m,i end
 end
end

function plot_near(x,y)
 for q in all(plots) do
  if abs(q.x+4-x-4)<9 and abs(q.y+4-y-4)<9 then return q end
 end
end

function dig_block(x,y)
 local r=room_at(wx,wy)
 local cx=x+4
 local cy=y+4
 if r.exits.n and y<30 and abs(cx-64)<13 or
    r.exits.s and y>96 and abs(cx-64)<13 or
    r.exits.w and x<24 and abs(cy-64)<13 or
    r.exits.e and x>104 and abs(cy-64)<13 then return "exit path" end
 if x<4 or x>116 or y<18 or y>101 then return "map edge" end
 if r.biome==0 then
  if x<79 and y<78 then return "blocked" end
  if x>77 and y<54 then return "blocked" end
  if cx<43 and cy>86 then return "blocked" end
 end
 for o in all(obstacles) do
  if abs(cx-o.x)+abs(cy-o.y)<11 then return "blocked" end
 end
 for s in all(supplies) do
  if abs(cx-s.x)+abs(cy-s.y)<9 then return "blocked" end
 end
end

function say(t)
 msg=t msg_t=120
end

function panel(x,y,w,h)
 rectfill(x+1,y+2,x+w+1,y+h+2,0)
 rectfill(x,y,x+w,y+h,1)
 rect(x,y,x+w,y+h,9)
 line(x+1,y,x+w-1,y,10)
 for a=x,x+w,w do
  for b=y,y+h,h do
   pset(a,b,1)
   pset(a+sgn(x+w/2-a)*2,b+sgn(y+h/2-b)*2,10)
  end
 end
end

function keycap(x,y,k)
 rectfill(x,y,x+6,y+6,10)
 print(k,x+2,y+1,1)
end

function _draw()
 if mode=="seed_select" then
  pal()
  draw_seed_select()
  return
 end
 -- Warm earth, mid-green grass and lime leaves on the display palette.
 pal(13,134,1) pal(14,139,1) pal(11,138,1)
 draw_world()
 if mode=="tool_menu" then
  draw_tool_screen()
 elseif mode=="win" then
  panel(12,32,103,57)
  spr(40,56,35,2,2)
  for i=1,3 do
   spr(45,54-i*9,38+i)
   spr(45,66+i*9,38+i)
  end
  print("morning harvest!",32,53,10)
  print(harvest.."/"..goal.." crops gathered",26,63,7)
  line(22,71,105,71,5)
  print("z or x: choose seed",26,75,10)
 end
end

function draw_seed_select()
 cls(1)
 sspr(0,72,128,56,0,0)
 line(0,56,127,56,10)
 print("grow crops. fight blights!",12,61,7)
 line(14,74,38,74,5)
 line(89,74,113,74,5)
 print("world seed",44,72,10)
 rectfill(40,80,87,96,0)
 rect(40,80,87,96,5)
 print("\^w\^t"..seed_text(),49,84,7)
 spr(4,15,80,2,2)
 spr(12,96,81,2,2)
 print("l/r +/-1      u/d +/-100",16,101,6)
 line(8,110,119,110,5)
 keycap(15,115,"z")
 print("start",26,116,10)
 keycap(76,115,"x")
 print("random",87,116,7)
end

function draw_world()
 local r=room_at(wx,wy)
 -- Draw decorations without consuming seeded gameplay randomness.
 local b=r.biome
 local tile=b==3 and 126 or b==1 and 124 or 125
 cls(b==3 and 5 or b==1 and 14 or 3)
 for i=1,65 do
  local x=(i*37+wy*19)%127
  local y=15+(i*i*3+i*13+wx*7)%95
  local flower=i%7==0 and b!=3
  spr(flower and (b==2 and 127 or 47) or tile,x,y)
 end
 if b==0 then
  sspr(48,32,48,40,0,83)
  sspr(0,32,48,40,79,14)
  for x=14,74,9 do sspr(96,44,9,8,x,69) end
 end

 draw_edges(r)
 for m in all(marks) do draw_mark(m) end
 for q in all(plots) do draw_plot(q) end
 for o in all(obstacles) do draw_obstacle(o) end
 for s in all(supplies) do draw_supply(s) end
 for e in all(pests) do draw_blight(e) end
 draw_farmer()

 rectfill(0,0,127,13,1)
 -- Outcomes survive tool hints, even when a crop and a blight go at once.
 local y=(result_t>0 or loss_t>0) and 1 or 4
 spr(58,1,y-1)
 spr(59,27,y-1)
 spr(60,51,y-1)
 spr(61,86,y-1)
 print(seed_text(),10,y,7)
 print((wx+1)..","..(wy+1),35,y,7)
 print("bag:"..seeds,59,y,10)
 print("crop:"..harvest.."/"..goal,94,y,11)
 if result_t>0 then print(result,4,8,7) end
 if loss_t>0 then print("blight ate crop",65,8,9) end
 rectfill(0,114,127,120,1)
 rectfill(0,121,127,127,0)
 if mode=="overworld" then
  draw_target()
 elseif mode=="tool_menu" then
  print("world paused",40,115,6)
 else
  print("seed "..seed_text(),46,115,6)
 end
end

function brackets(x,y,c)
 for dx=-1,1,2 do
  for dy=-1,1,2 do
   local a,b=x+dx*5,y+dy*5
   line(a,b+dy,a-2*dx,b+dy,1)
   line(a+dx,b,a+dx,b-2*dy,1)
   line(a,b,a-2*dx,b,c)
   line(a,b,a,b-2*dy,c)
  end
 end
end

function travel_hint()
 local exits=room_at(wx,wy).exits
 if p.dx!=0 and (p.dx<0 and p.x<=12 or p.dx>0 and p.x>=115) then
  if not (p.dx<0 and exits.w or p.dx>0 and exits.e) then return "no exit here" end
  if in_gate(p.y) then return p.dx<0 and "walk west" or "walk east" end
  return p.y<64 and "exit: go down" or "exit: go up"
 end
 if p.dy!=0 and (p.dy<0 and p.y<=26 or p.dy>0 and p.y>=101) then
  if not (p.dy<0 and exits.n or p.dy>0 and exits.s) then return "no exit here" end
  if in_gate(p.x) then return p.dy<0 and "walk north" or "walk south" end
  return p.x<64 and "exit: go right" or "exit: go left"
 end
end

function draw_target()
 local action,x,y,q=tool_target()
 local ready=action=="dig" or action=="till" or action=="plant" or action=="harvest" or action=="strike"
 local hint=not ready and not q and travel_hint()
 local c=ready and 10 or 6
 clip(0,14,128,100)
 if action=="strike" then
  c=7
  for e in all(pests) do
   if in_swing(e,x,y) then brackets(e.x,min(e.y,113),c) end
  end
 elseif q or action=="dig" or (action=="exit path" and not hint) then
  brackets(x,y,c)
 elseif not hint then
  -- Keep the blocked marker visible at the screen edges.
  x=mid(2,x,125) y=mid(16,y,111)
  line(x-2,y-2,x+2,y+2,1)
  line(x-2,y+2,x+2,y-2,1)
  pset(x,y,7)
 end
 clip()
 spr(active_tool==1 and 63 or 61,2,114)
 print(tool_name(),12,115,11)
 if ready then keycap(36,114,"x") end
 print(hint or action,ready and 46 or 36,115,hint and 10 or c)
 keycap(97,114,"z")
 print(active_tool==1 and "farm" or "hoe",107,115,7)
 print(msg_t>0 and msg or "hold z: tool belt",4,122,7)
end

function draw_tool_screen()
 panel(9,22,109,83)
 print("tool belt",46,29,10)
 draw_tool_card(16,1,"hoe",38)
 draw_tool_card(68,2,"farm",40)
 local help=active_tool==1 and "dig soil + strike blights" or "till, plant and harvest"
 print(help,64-#help*2,79,7)
 line(18,87,109,87,5)
 print("arrows pick  release z",20,94,6)
end

function draw_tool_card(x,id,name,icon)
 local active=id==active_tool
 rectfill(x,39,x+43,74,active and 5 or 0)
 rect(x,39,x+43,74,active and 10 or 13)
 spr(icon,x+14,44,2,2)
 if active then print(">",x+5,63,10) end
 print(name,x+22-#name*2,63,active and 10 or 6)
end

function draw_edges(r)
 rect(0,14,127,113,1)
 rect(1,15,126,112,5)
 -- Stop at the starter beds on the homestead.
 if r.exits.w then draw_gate(0,64,1,0,r.biome==0 and 9 or 26) end
 if r.exits.e then draw_gate(127,64,-1,0,19) end
 if r.exits.n then draw_gate(64,14,0,1,r.biome==0 and 9 or 21) end
 if r.exits.s then draw_gate(64,113,0,-1,14) end
end

function draw_gate(x,y,dx,dy,depth)
 -- Keep the full 21-pixel opening, then let the ruts fade into the field.
 for i=-10,10 do
  local u,v=x+i*dy,y+i*dx
  local d=abs(i)
  local n=(i*5+x+y)%9
  local len=max(3,depth-flr(n/3)-max(0,d-6)*4)
  if d<=2 then len-=2 end
  line(u,v,u+len*dx,v+len*dy,4)
  if d>=3 and d<=6 then
   for j=n+1,len-2,9 do
    local k=min(len-1,j+(d==4 and 6 or 2))
    line(u+j*dx,v+j*dy,u+k*dx,v+k*dy,13)
    if d==5 then pset(u+j*dx,v+j*dy,15) end
   end
  elseif n<6 and len<depth-1 then
   pset(u+(len+2)*dx,v+(len+2)*dy,4)
  end
 end
 for side=-1,1,2 do
  local a,b=x+11*dy*side,y+11*dx*side
  rectfill(a,b,a+3*dx+dy*side,b+3*dy+dx*side,1)
  line(a+dx,b+dy,a+2*dx,b+2*dy,10)
 end
 for i=-4,4 do
  local a=x+(1+abs(i))*dx+i*dy
  local b=y+(1+abs(i))*dy+i*dx
  local len=abs(i)<=1 and 9 or 6
  line(a,b,x+len*dx+i*dy,y+len*dy+i*dx,1)
  if abs(i)<4 then
   line(a+dx,b+dy,x+(len-1)*dx+i*dy,y+(len-1)*dy+i*dx,10)
  end
 end
end

function draw_plot(q)
 local x,y=q.x,q.y
 local tile=q.s==0 and (flr(x/11)+flr(y/11))%2 or 2
 sspr(96+tile*10,32,9,9,x,y)
 if q.s>=2 then
  pal(10,crop_col)
  spr(42+(q.s==3 and 3 or q.age),x+1,y)
  pal(10,10)
 end
end

function draw_mark(m)
 rectfill(m.x,m.y,m.x+8,m.y+8,4)
 rect(m.x,m.y,m.x+8,m.y+8,9)
 for i=1,m.h do
  local yy=m.y+1+i*2
  line(m.x+1,yy,m.x+7,yy,5)
 end
end

function draw_obstacle(o)
 spr(o.k==1 and 34 or 32,o.x-7,o.y-9,2,2)
end

function draw_supply(s)
 spr(36,s.x-7,s.y-6,2,2)
 if (tick+s.x*9)%90<16 then
  line(s.x+3,s.y-6,s.x+5,s.y-6,7)
  line(s.x+4,s.y-7,s.x+4,s.y-5,7)
 end
end

function draw_farmer()
 local x,y=flr(p.x),flr(p.y)
 local pose=p.dy==1 and 0 or p.dy==-1 and 2 or 4
 local moving=mode=="overworld" and (btn(0) or btn(1) or btn(2) or btn(3))
 local step=moving and tick%12<6
 ovalfill(x-5,y+3,x+5,y+5,1)
 local left=p.dx<0 or p.dx==0 and tick%24>=12 and step
 spr(pose+(step and 6 or 0),x-7,y-9,2,2,left)
 if swing_t>0 then
  local hx=x+p.dx*8
  local hy=y+p.dy*8
  line(x+p.dx*3,y+p.dy*3,hx,hy,9)
  line(hx-p.dy*3,hy-p.dx*3,hx+p.dy*3,hy+p.dx*3,7)
 end
end

function draw_blight(e)
 local x,y=flr(e.x),flr(e.y)
 ovalfill(x-4,y+4,x+4,y+5,1)
 spr(tick%16<8 and 12 or 14,x-7,y-7,2,2)
end

__gfx__
00000111110000000000011111000000000001111100000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00001aaaa910000000001aaaa910000000001aaaa910000000000111110000000000011111000000000001111100000000080000000800000008000000080000
00001a9aa910000000001a9aa910000000001a9aa910000000001aaaa910000000001aaaa910000000001aaaa910000001102000002011000000200000200000
00014888884100000001488888410000000148888841000000001a9aa910000000001a9aa910000000001a9aa910000017710111110177100000011111000000
0019aaaaaaa910000019aaaaaaa910000019aaaaaaa910000001488888410000000148888841000000014888884100001d7d1888821d7d100000188882100000
01aa9aa9aa9aa10001aa9aa9aa9aa10001aa9aa9aa9aa1000019aaaaaaa910000019aaaaaaa910000019aaaaaaa9100001518e882221510000018e8822210000
00114f1ff1f4100000114444444410000011444ff1f1100001aa9aa9aa9aa10001aa9aa9aa9aa10001aa9aa9aa9aa10000112222222110000011222222211000
00014ffffff410000001444444441000000144fffff1000000114f1ff1f4100000114444444410000011444ff1f110000001aa222aa1000001d1aa222aa1d100
00001888888100000000188888810000000148888810000000014ffffff410000001444444441000000144fffff1000000012aa2aa2100001d712aa2aa217d10
00017c777c71100000017cc7cc71000000018c77c100000000001888888100000000188888810000000148888810000000211222221120001751122222115710
0001fcacaacf10000001f7ccc7f1000000001cffc100000000017c777c71100000017cc7cc71000000018c77c100000000000171710000001510017171001510
00014c1ccc14100000014ccccc41000000001c44c10000000001fcacaacf10000001f7ccc7f1000000001cffc100000000002100012000000100210001200100
00001410141000000000141014100000000014101410000000014c1ccc14100000014ccccc41000000001c44c100000000000000000000000000000000000000
00014410144100000001441014410000000144101441000000001410111000000000141011100000000014101110000000000000000000000000000000000000
00011110111100000001111011110000000111101111000000014410000000000001441000000000000144100000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000011110000000000001111000000000000111100000000000000000000000000000000000000000
00000011110000000000000000000000000000000000000000001111000000000000000000000000000000000000000000110000001110000000000000000000
000011bbb310000000000000000000000000000000000000000176d5100000000000000000111100000000000000111001bb111001a7a1000000b00000070000
0001bbbee31110000000000000000000000001411141000000176d51000000000011110001bbb1000000000001101b1001ebbb101a7aaa100b00b000007a7000
001bebeebbe331000000001111100000000001f9fa9100000176d51410000000001bbb111bbe31000100111001bbbe10001be1001aaaa910003b003000070000
013beeebeeeee3100000017666d100000000001888100000176d5119410000000013ebb1bee3100001b1bb10003be11011ab11100199910000030300003b0000
01eeeeeee3ee331000001766ddd51000000001499941000016d5100194100000000133e1e3310000003be100011b1bb11be11bb11bb1bb100000000000030000
13ebb33e33e33310000166ddddd51000000019a7aaa910001d510000194100000000111e111000000003100001eb1e10013b3e1001ebe1000000000000000000
1beeeeee333e333100016dd5dd55100000001aa3a3a9100001100000019410000000000b10000000001410000013100000131000001310000000000000000000
13eee333e3333331001dd55dd555510000001aaa3aa9100000000000001941000000000b10000000009a000008888800009a900000aaa0000000000000001100
01333e3333331310001d5d5555515100000019aa3a9910000000000000019410000001141100000009aa400088ff88800048400000a9a0000066000000117610
001133314311100000015555511110000000014999410000000000000000141000011499941100000aa4100088ff888009aaa9000003000006d5000001766510
0000111494100000000011111110000000000011111000000000000000000100001499949994100000410000088888000aa3a9000b3b3b00000100d000151900
00000014941000000000000000000000000000000000000000000000000000000149944449994100003bb0000088800009aaa900003b30000000050000090000
0000014944110000000000000000000000000000000000000000000000000000014444444444410000be00000008000000494000000300000000000000900000
00001444144410000000000000000000000000000000000000000000000000000011111111111000003000000000000000000000000000000000000009000000
00001111111110000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000001111111110000000000000000000000000000000000000000000000000000049999999404999999940499999994000
00000000000000000000000010000000001ddddddd10000000000000000000000000000000000000000000000000000044444444204444444420444444442000
00000000000000000000000171000000001ddddddd10000000009000090000000000000000000000009000000000000049944444204444499420499999992000
00000111111111111111111717111111111111111110000000009000090000000000000000000000009000000000000042444994204444424420422222222000
00000199999999999999997999799999999999999910000000003000030000000000000000000000003000000000000044444244204499444420444444442000
00000188848888848888817999718888848888848810000011b1311b131111111111111111111111b13000000000000044444444204424444420499999992000
00001888848888848888179fff9718888488888488810000444b3444b344444444444444444444444b3000000000000044499444204444449920422222222000
000012222222222222217999999971222222222222210000444b3444b344444444444444444444444b3090090000000024424444202444442420244444442000
0001884eee884eee88179fffffff971eee884eee884e10005555b5555b555555555555555555555544b191190000000011111111101111111110111111111000
000188488888488881799ff111ff99718888488888481000ccccccccccccccccccccccccccccccc5444434430000000000000000000000000000000000000000
00018848888848888179991c1c1999978888488888481100ccccccfcccccccccccccccccccccccc544b43b430000000000000000000000000000000000000000
0012222222222222179ff1cc1cc1ff971222222222222100ccccc777cccccc777777ccccccccccc5555b34b30000000000000000000000000011000000000000
0014eee884eee88179fff1111111fff971eee884eee88100ccccbbbbbccccccccccc66ccc6666ccccccb34b31100000000000000000000001149110000000000
0184888884888817999991cc1cc199999718888488888410ccbbbbbbbcccccccccccccccccccccccccccb44b41000000011100000000000149fa941000000000
0184888884888179ffffff1c1c1ffffff971888488888410cc33bbbbb33ccccccccccc6666cccccccccc54444100000001f10000000000149aa9994100000000
012222222222179ffffffff111ffffffff97122222222210ccc3333333cccccccccccccccccccccccccc55544100000001914444444001944999449100000000
1eee884eee8817999999fffffffff99999971eee884eee81ccccc333cccccccccccccccccccccccccccccc544100000001419999999001494444494100000000
11111111111179fffff44444444444fffff9711111111111ccc6666cccccccccccccccccccccccccfccccc544100000001411111111000149999941000000000
111111111117111111111111111111111111171111111111cc666666ccccccc666ccccccccccccc777cccc544100000001410000000000011444110000000000
000141999999999999419999999994199999999999941100ccccccccccccccccccccccccccccccbbbbbccc544110000001110000000000000111000000000000
000141ffffffffffff41fffffffff41ffffffffffff41100ccccccccccccccccccccccccccccbbbbbbbccc544410000000000000000000000000000000000000
000141f111111111ff4111111111111ff111111111f41100cccc77777ccccccccccccccccccc33bbbbb33c544410000000000000000000000000000000000000
00014191ccc1ccc1994144444444411991ccc1ccc1941100ccccccccccccccccccccccccccccc3333333cc554410000000000000000000000000000000000000
000141f1ccc1ccc1ff4149494949411ff1ccc1ccc1f41100ccccccccccccccccccccccccc6666cc333ccccc54410000000000000000000000000000000000000
000141f1ccc1ccc1ff4149111119411ff1ccc1ccc1f41100cccccccccccccccccccccccccbbbbbccccccccc54410000000000000000000000000000000000000
00014191111111119941491aaa1941199111111111941100ccccccccccccc77777cccccbbbbbbbccccccccc54410000000300300000e00000000100000000900
000141f177717771ff41491aaa19411ff177717771f41100ccccccccccccbbbbbcccccc33bbbbb33ccccccc544100000000330000e0e00e00011010000a0a900
000141f177717771ff41491aaa19411ff177717771f41100ccccccccccbbbbbbbccccccc3333333cccccccc5441000000000300000e00e000100001000aee000
00014191e331737e9941491111194119917871b371941100cccc66666633bbbbb33cc6666c333cccccccccc54410000000000000000e0000000d000000030000
000141f3111e3181ff4149494949411ffe81e311b3f41100ccccccccccc3333333ccccccccccccccccccccc54410000000000000000000000000000000000000
00014144444444444f4149494949411f4444444444441100666cccccccccc333ccccccccccccccccccccccc54410000000000000000000000000000000000000
000141444444444449414949494a41194444444444441100ccc777cccccccccc666cccccccccccccccccccc54410000000000000000000000000000000000000
000141ffffffffffff4149494949411ffffffffffff41100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000141ffffffffffff4149494949411ffffffffffff41100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000141999999999999414949494941199999999999941100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000141111111111111414949494941111111111111141100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
0001ddd51ddd51ddd5114444444441dd51ddd51ddd511100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000155551555515555566666666666555155551555511100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000111111111111111555555555555511111111111111100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
000111111111111111111111111111111111111111111100ccccccccccccccccccccccccccccccccccccccc54410000000000000000000000000000000000000
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
11111d111111111111ddddd1ddddd111111111dd111111111dddddd1111dd1111111111d11111ddddddddd111111111111111dddddd111111ddd1111ddd1d111
dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd
dddddd111111dddd11111111dd1111111111111111dd1111111111dd111111111111dd11111111dddddd11111111111111dd111111111111dd1111111111dddd
dddddd177771dddd17777771dd1777777117777771dd1777777771dd177777711771dd17711771dddddd17777777711771dd177117777771dd1777777771dddd
dddd1117777111111777777111177777711777777111177777777111177777711771dd17711771dddddd17777777711771dd177117777771111777777771dddd
dddd1779999771177999977117799997711779999771177999999117799999911771dd17711771dddddd19977779911771dd177117799997711779999991dddd
dddd1774444771177444477117744447711774444771177444444117744444411771dd17711771dddddd14477774411771dd177117744447711774444441dddd
dddd1771111771177111199117711119911771111771177777711117711111111771dd17711771dddddd11177771111771dd177117711117711777777111dddd
dddd177111177117711114411771111441177111177117777771dd1771dddddd1771dd17711771dddddddd177771dd1771dd1771177111177117777771dddddd
dddd1aaaaaaaa11aa11aaaa11aa11aaaa11aaaaaa9911aa99991dd1aa1dddddd1aa1dd1aa11aa1dddddddd1aaaa1dd1aa1dd1aa11aaaaaa9911aa99991dddddd
dddd1aaaaaaaa11aa11aaaa11aa11aaaa11aaaaaa4411aa44441ee1aa1eeeedd1aa1de1aa11aa1deeeeddd1aaaa1dd1aa1ee1aa11aaaaaa4411aa44441deeddd
eeee1aa9999aa11aa1199aa11aa1199aa11aa99aa1111aa11111ee1aa1eeeeee1aa1ee1aa11aa1eeeeeeee1aaaa1ee1aa1ee1aa11aa99aa1111aa11111eeeeee
eeee1aa4444aa11aa1144aa11aa1144aa11aa44aa1111aa11111111aa11111111aa1111aa11aa1111111ee1aaaa1ee1aa1111aa11aa44aa1111aa1111111eeee
eeee1aa1111aa1199aaaaaa1199aaaaaa11aa1199aa11aaaaaaaa1199aaaaaa1199aaaa9911aaaaaaaa1ee1aaaa1ee199aaaa9911aa1199aa11aaaaaaaa1eeee
eeee1aa1ee1aa1144aaaaaa1144aaaaaa11aa1144aa11aaaaaaaa1144aaaaaa1144aaaa4411aaaaaaaa1ee1aaaa1ee144aaaa4411aa1144aa11aaaaaaaa1eeee
eeee1991ee19911119999991111999999119911119911999999991111999999111199991111999999991ee199991ee111999911119911119911999999991eeee
eeee1441ee1441ee14444441ee144444411441ee14411444444441ee14444441ee144441ee1444444441ee144441eeee144441ee1441ee14411444444441eeee
eeee1111ee1111ee11111111ee111111111111ee11111111111111ee11111111ee111111ee1111111111fe111111eeee111111ff1111ee111111111111117777
fffffffffffffffffffffffff777777777fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff777777777777777
ffffffffffffffffffffffff77777777777777ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff77777777777777
fffffffffffffffffffffff777777777777777777ffffffffffffffffffffffffffffaaaaaffffffffffffffffff77777fffff111fff77777777777777777777
ffffffffffffffffffffffff777777777777777777ffffffffffffffffffffffffaaaaaaaaaaaffffffff1ffff777777777ff16661ffffffffffffffffffffff
ffff77777fffffffff7777777777777777777777777777ff1fffffffffffffffaaaaaaaaaaaaaaaff1ff1ffff7777777777771d6d1ffffffffffffffffffffff
ff777777777fffffffffffffffffffffffffffffffff1ff1ffffffffffffffaaaaaaa77777aaaaaaaf11ffff77777117777771d6d1ffffffffffffffffffffff
f77777777777777ffffffffffffffffffffffffffffff11ffffffffffffffaaaaa77777777777aaaaafffffff7771881777771d6d17fffffffffffffffffffff
777777777777777777fffffffffddddddddffffffffffffffffffff1ffffaaaaa7777777777777aaaaa7777777718988177dd1d6d1ddd77fffffffffffffffff
f777777777777777777aafffddddddddddddddaaaaff3aaaaaa1af1aaaffaaaa777777777777777aaaaaaaafff18999881ddd1d6d1ddddddfffaaaaaafffffff
7777777777777777777777ddddddddddddddddddaaaa3aaaaaa311aaaaaaaaa77777777777777777aaaaaaaaa188fff8881111d6d1ddddddddaaaaaaaaaaaaaa
fffff3ffffffffffffffdd3ddddddddddddddddd3dda33aaaaa3a3aaaaaaaa7777777777777777777aaaaaa3188f11ff888881d6d1ddddddddda3aaaaaaaaaaa
aaaaa3aaaaaaaaaaaaaddd3dddddddddd3dddddd3d3333aaaaa333aaaaaaa777777777777777777777aaaaa188ff11fff8888816d1ddddd3dddd3aa3aaaaaaaa
aaaa333aaaa3aaaaad3ddd33ddddddddd3dddddd333333dd3a33a33aaaaadddddddd77777777777777aaaaa11111111111111116d1ddd3d3dddd33d3aaaaaaaa
aaaa33aaaa33aaaddd3dd33dddddddddd333333333333333333333ddddddddddddddddddd777777777aaaa331841111841888184d133d3d33dd33dd33daaaaaa
3aaa333aaa333ddddd33d333ddddd3333333333333333333333333333ddddddddddddddddddddddd77ddd3331881ff18817f7184d13333bbbbbbbbbbbbbbbbbb
3333333aaa33ddddd33dd33333333333333333333333333333333333333333dddddddddddddddddd333333331881411881888184d1bbbbbbbbbbbbbbbbbbbbbb
bbbbbbbbbbbbbbbb333333333333333333333333333333333333333333333333333333333333333bbbbbbbbb144141144144414411bbbbb3abbbbb33bbb9a33b
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb111111111111111111b33abbbbb3abbbbb339abb
ab3bbbbbbb3bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbabbbbb33abbbbbb3abbbbbb33abbbbb33abbbbbb3abbbb9a3
9aba93bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33ab9a
b9a9bbbbbbb3bbbbbbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbb3bbbbbbbbb3bbbbbbbb333abbbbbb33abbbbbbb33abbbbbb333abbbbbb33abbbbbbb33abbb9aba9
ba9bbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbbb333abbbbbbb33abbbbbbb33abbbbbbb333abbbbbbb33abbbbb9a33ab9a9b
a9b3b9abbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbb333abbbbbbb333abbbbbbb333abbbbbbb333abbbbbbb333abbb9abb339ab
9aba9b9abbb3bbbbbbbbbb3bbbbbbbbbbb3bbbbbbbbbb33bbbbbbbbbb3bbbbbbbbbb333abbbbbbbb333abbbbbbbb33abbbbbbbb333abbbbbbbb33aab9aba9b9a
b9a9bbb9aba9bbbbbbbb3bbbbbbbbbbb3bbbbbbbbbbb3bbbbbbbbbbb33bbbbbbbbbb333aabbbbbbbb33aabbbbbbbb333abbbbbbbb333abbbbbbbb333a9a9aba9
ba9b33bb9a99abbbb3bbbbbbbbbbbb3bbbbbbbbbbbb3bbbbbbbbbbbb3bbbbbbbbbbb333aabbbbbbbb333aabbbbbbbb333abbbbbbbbb333ab9abbbb9a3a9a9a9b
a9bbb9aba9bb9a33bbbbbbbbbbbb3bbbbbbbbbbbb33bbbbbbbbbbbb3bbbbbbbbbbbb333aabbbbbbbbb333abbbbbbbbb333aabbbbbbbbb333a9abbbb9a93339ab
9abbbb9a9bbb39aba9bbbbbbbb33bbbbbbbbbbbb33bbbbbbbbbbbb33bbbbbbbbbbbb3333abbbbbbbbbb333abbbbbbbbbb333abbbbbbbbbb3339aba9b9aba9393
b9bbbbb9a3a9bb9a9bbbbbbb33bbbbbbbbbbbbb33bbbbbbbbbbbbb3bbbbbbbbbbbbb3333abbbbbbbbbb3333abbbbbbbbbb333aabbbbbbbbbb339a9bbb9a9bb4b
b4bbbbb39a99aba9bbbbbb33bbbbbbbbbbbbbb3bbbbbbbbbbbbbb33bbbbbbbbbbbbb3333aabbbbbbbbbb333aabbbbbbbbbb3333abbbbbbbb9aba939aba9bbb4b
343339aba9bb9a9bbbbb33bbbbbbbbbbbbbb33bbbbbbbbbbbbbb33bbbbbbbbbbbbbb3333aabbbbbbbbbbb333aabbbbbbbbbbb333aabbbbbbb9a9b339a9bbbb43
3433339a93bbb9aba933bbbbbbbbbbbbbbb33bbbbbbbbbbbbbbb33bbbbbbbbbbbbbb3333aabbbbbbbbbbb3333aabbbbbbbbbbb3333abbbbbbb9aba939a333343
34333339a3bbb39a93bbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbb33bbbbbbbbbbbbbbb3333aabbbbbbbbbbbb3333aabbbbbbbbbbb3333aabbbb339a93339333343
343333339339a3a9bbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbbb3333aabbbbbbbbbbbb3333aabbbbbbbbbbbb3333a3339a3a933334333343
3433333343339a933333b3b3bbbbbbb33bbbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbbb33333aabbbbbbbbbbbb3333aabbbbbbbbbbb3333333339a9333334333343
34333333433339a33333333333b3bb33bbbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbbbb33333aabbbbbbbbbbbbb3333aabbbbbb3bb333333333339a333334333343
__label__
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
11111d111111111111ddddd1ddddd111111111dd111111111dddddd1111dd1111111111d11111ddddddddd111111111111111dddddd111111ddd1111ddd1d111
dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd
dddddd111111dddd11111111dd1111111111111111dd1111111111dd111111111111dd11111111dddddd11111111111111dd111111111111dd1111111111dddd
dddddd177771dddd17777771dd1777777117777771dd1777777771dd177777711771dd17711771dddddd17777777711771dd177117777771dd1777777771dddd
dddd1117777111111777777111177777711777777111177777777111177777711771dd17711771dddddd17777777711771dd177117777771111777777771dddd
dddd1779999771177999977117799997711779999771177999999117799999911771dd17711771dddddd19977779911771dd177117799997711779999991dddd
dddd1774444771177444477117744447711774444771177444444117744444411771dd17711771dddddd14477774411771dd177117744447711774444441dddd
dddd1771111771177111199117711119911771111771177777711117711111111771dd17711771dddddd11177771111771dd177117711117711777777111dddd
dddd177111177117711114411771111441177111177117777771dd1771dddddd1771dd17711771dddddddd177771dd1771dd1771177111177117777771dddddd
dddd1aaaaaaaa11aa11aaaa11aa11aaaa11aaaaaa9911aa99991dd1aa1dddddd1aa1dd1aa11aa1dddddddd1aaaa1dd1aa1dd1aa11aaaaaa9911aa99991dddddd
dddd1aaaaaaaa11aa11aaaa11aa11aaaa11aaaaaa4411aa44441ee1aa1eeeedd1aa1de1aa11aa1deeeeddd1aaaa1dd1aa1ee1aa11aaaaaa4411aa44441deeddd
eeee1aa9999aa11aa1199aa11aa1199aa11aa99aa1111aa11111ee1aa1eeeeee1aa1ee1aa11aa1eeeeeeee1aaaa1ee1aa1ee1aa11aa99aa1111aa11111eeeeee
eeee1aa4444aa11aa1144aa11aa1144aa11aa44aa1111aa11111111aa11111111aa1111aa11aa1111111ee1aaaa1ee1aa1111aa11aa44aa1111aa1111111eeee
eeee1aa1111aa1199aaaaaa1199aaaaaa11aa1199aa11aaaaaaaa1199aaaaaa1199aaaa9911aaaaaaaa1ee1aaaa1ee199aaaa9911aa1199aa11aaaaaaaa1eeee
eeee1aa1ee1aa1144aaaaaa1144aaaaaa11aa1144aa11aaaaaaaa1144aaaaaa1144aaaa4411aaaaaaaa1ee1aaaa1ee144aaaa4411aa1144aa11aaaaaaaa1eeee
eeee1991ee19911119999991111999999119911119911999999991111999999111199991111999999991ee199991ee111999911119911119911999999991eeee
eeee1441ee1441ee14444441ee144444411441ee14411444444441ee14444441ee144441ee1444444441ee144441eeee144441ee1441ee14411444444441eeee
eeee1111ee1111ee11111111ee111111111111ee11111111111111ee11111111ee111111ee1111111111fe111111eeee111111ff1111ee111111111111117777
fffffffffffffffffffffffff777777777fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff777777777777777
ffffffffffffffffffffffff77777777777777ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff77777777777777
fffffffffffffffffffffff777777777777777777ffffffffffffffffffffffffffffaaaaaffffffffffffffffff77777fffff111fff77777777777777777777
ffffffffffffffffffffffff777777777777777777ffffffffffffffffffffffffaaaaaaaaaaaffffffff1ffff777777777ff16661ffffffffffffffffffffff
ffff77777fffffffff7777777777777777777777777777ff1fffffffffffffffaaaaaaaaaaaaaaaff1ff1ffff7777777777771d6d1ffffffffffffffffffffff
ff777777777fffffffffffffffffffffffffffffffff1ff1ffffffffffffffaaaaaaa77777aaaaaaaf11ffff77777117777771d6d1ffffffffffffffffffffff
f77777777777777ffffffffffffffffffffffffffffff11ffffffffffffffaaaaa77777777777aaaaafffffff7771881777771d6d17fffffffffffffffffffff
777777777777777777fffffffffddddddddffffffffffffffffffff1ffffaaaaa7777777777777aaaaa7777777718988177dd1d6d1ddd77fffffffffffffffff
f777777777777777777aafffddddddddddddddaaaaff3aaaaaa1af1aaaffaaaa777777777777777aaaaaaaafff18999881ddd1d6d1ddddddfffaaaaaafffffff
7777777777777777777777ddddddddddddddddddaaaa3aaaaaa311aaaaaaaaa77777777777777777aaaaaaaaa188fff8881111d6d1ddddddddaaaaaaaaaaaaaa
fffff3ffffffffffffffdd3ddddddddddddddddd3dda33aaaaa3a3aaaaaaaa7777777777777777777aaaaaa3188f11ff888881d6d1ddddddddda3aaaaaaaaaaa
aaaaa3aaaaaaaaaaaaaddd3dddddddddd3dddddd3d3333aaaaa333aaaaaaa777777777777777777777aaaaa188ff11fff8888816d1ddddd3dddd3aa3aaaaaaaa
aaaa333aaaa3aaaaad3ddd33ddddddddd3dddddd333333dd3a33a33aaaaadddddddd77777777777777aaaaa11111111111111116d1ddd3d3dddd33d3aaaaaaaa
aaaa33aaaa33aaaddd3dd33dddddddddd333333333333333333333ddddddddddddddddddd777777777aaaa331841111841888184d133d3d33dd33dd33daaaaaa
3aaa333aaa333ddddd33d333ddddd3333333333333333333333333333ddddddddddddddddddddddd77ddd3331881ff18817f7184d13333bbbbbbbbbbbbbbbbbb
3333333aaa33ddddd33dd33333333333333333333333333333333333333333dddddddddddddddddd333333331881411881888184d1bbbbbbbbbbbbbbbbbbbbbb
bbbbbbbbbbbbbbbb333333333333333333333333333333333333333333333333333333333333333bbbbbbbbb144141144144414411bbbbb3abbbbb33bbb9a33b
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb111111111111111111b33abbbbb3abbbbb339abb
ab3bbbbbbb3bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbabbbbb33abbbbbb3abbbbbb33abbbbb33abbbbbb3abbbb9a3
9aba93bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb3bbbbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33abbbbbb33ab9a
b9a9bbbbbbb3bbbbbbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbb3bbbbbbbbb3bbbbbbbb333abbbbbb33abbbbbbb33abbbbbb333abbbbbb33abbbbbbb33abbb9aba9
ba9bbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbbbb3bbbbbbbbb3bbbbbbbbb3bbbbbbbbb333abbbbbbb33abbbbbbb33abbbbbbb333abbbbbbb33abbbbb9a33ab9a9b
a9b3b9abbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbbb3bbbbbbbbb333abbbbbbb333abbbbbbb333abbbbbbb333abbbbbbb333abbb9abb339ab
9aba9b9abbb3bbbbbbbbbb3bbbbbbbbbbb3bbbbbbbbbb33bbbbbbbbbb3bbbbbbbbbb333abbbbbbbb333abbbbbbbb33abbbbbbbb333abbbbbbbb33aab9aba9b9a
b9a9bbb9aba9bbbbbbbb3bbbbbbbbbbb3bbbbbbbbbbb3bbbbbbbbbbb33bbbbbbbbbb333aabbbbbbbb33aabbbbbbbb333abbbbbbbb333abbbbbbbb333a9a9aba9
ba9b33bb9a99abbbb3bbbbbbbbbbbb3bbbbbbbbbbbb3bbbbbbbbbbbb3bbbbbbbbbbb333aabbbbbbbb333aabbbbbbbb333abbbbbbbbb333ab9abbbb9a3a9a9a9b
a9bbb9aba9bb9a33bbbbbbbbbbbb3bbbbbbbbbbbb33bbbbbbbbbbbb3bbbbbbbbbbbb333aabbbbbbbbb333abbbbbbbbb333aabbbbbbbbb333a9abbbb9a93339ab
9abbbb9a9bbb39aba9bbbbbbbb33bbbbbbbbbbbb33bbbbbbbbbbbb33bbbbbbbbbbbb3333abbbbbbbbbb333abbbbbbbbbb333abbbbbbbbbb3339aba9b9aba9393
b9bbbbb9a3a9bb9a9bbbbbbb33bbbbbbbbbbbbb33bbbbbbbbbbbbb11111111111111111111bbbbbbbbb3333abbbbbbbbbb333aabbbbbbbbbb339a9bbb9a9bb4b
b4bbbbb39a99aba9bbbbbb33bbbbbbbbbbbbbb3bbbbbbbbbbbbbb311111111111111111111bbbbbbbbbb333aabbbbbbbbbb3333abbbbbbbb9aba939aba9bbb4b
343339aba9bb9a9bbbbb33bbbbbbbbbbbbbb33bbbbbbbbbbbbbb3311111111111111111111bbbbbbbbbbb333aabbbbbbbbbbb388aabbbbbbb9a9b889a9bbbb43
3433339a93bbb9aba933bbbbbbbbbbbbbbb33bbbbbbbbbbbbbbb3311111111111111111111bbbbbbbbbbb3333aabbbbbbbbbbb8833abbbbbbb9ab8839a333343
34333339a3bbb39a93bbbbbbbbbbbbbbbb33bbbbbbbbbbbbbb1111aaaaaaaaaaaaaaaa99991111bbbbbbbb3333aabbbbbbbbbbb3233aabbbb332293339333343
343333339339a3a9bbbbbbbbbbbbbbbb33bbbbbbbbbbbbbbbb1111aaaaaaaaaaaaaaaa99991111bbbbbbbb3333aabbbbbbbbbbbb2333a3339a32233334333343
3433333343339a933333b3b3bbbbbbb33bbbbbbbbbbbbbbbbb1111aaaaaaaaaaaaaaaa99991111bbbbbbbbb3333aabbbbbbbbbbb311111111119333334333343
3433b333433339a33333333333b3bb33bbbbbbbbbbbbbbbbb31111aaaaaaaaaaaaaaaa99991111bbbbbbbbbb3333aabbbbbb3bb331111111111a333334333343
3b33b3333333333333333333333333333b33333333333333331111aaaa9999aaaaaaaa9999111133333333333333333333333333188888888221133333333333
333b33333333333333333333333333b33b33333333333333331111aaaa9999aaaaaaaa99991111333333333333333333333333118ee888822222211333333333
33333333333333333333333333333333b333333333333333331111aaaa9999aaaaaaaa999911113333333333333b3333333333118ee888822222211333333333
333333333333333333333333333333333333333333333333331111aaaa9999aaaaaaaa999911113333333333b33b333333331111222222222222211133333333
333333333333333333333333333333333333333333333311114444888888888888888888884444111133333333b3333333331111222222222222211133333333
3333333333333333333333333333333333333333333333111144448888888888888888888844441111333333333333333311dd11aaa222222aaaa11d11333333
3333338833333333333333883333333333333333333333111144448888888888888888888844441111333b33333333333311dd11aaa222222aaaa11d11333333
3333338833333333333333883333333333333333333333111144448888888888888888888844441111b33b333333333311dd77112aaaa22aaaa22117dd113333
33111133223333333b33223311113333333333333311119999aaaaaaaaaaaaaaaaaaaaaaaaaaaa99991111333333333311dd77112aaaa22aaaa22117dd113333
33111133223333b33b33223311113333333333333311119999aaaaaaaaaaaaaaaaaaaaaaaaaaaa99991111333333333311775511122222222221111577113333
11777711331111111111331177771133333333333311119999aaaaaaaaaaaaaaaaaaaaaaaaaaaa99991111333333333311775511122222222221111577113333
11777711331111111111331177771133333333333311119999aaaaaaaaaaaaaaaaaaaaaaaaaaaa99991111333333333311551133311771177113333155113333
11dd77dd11888888882211dd77dd11333333331111aaaaaaaa9999aaaaaaaa9999aaaaaaaa9999aaaaaaaa111133333311551133311771177113333155113333
11dd77dd11888888882211dd77dd11333333331111aaaaaaaa9999aaaaaaaa9999aaaaaaaa9999aaaaaaaa111133333333113333211333333112233311333333
3311551188ee8888222222115511333333333b1111aaaaaaaa9999aaaaaaaa9999aaaaaaaa9999aaaaaaaa111133333333113333211333333112233311333333
3311551188ee888822222211551133333333331111aaaaaaaa9999aaaaaaaa9999aaaaaaaa9999aaaaaaaa111111111133b33333333333333333333333333333
333311112222222222222211113333333333333333111111114444ffff1111ffffffff1111ffff44441111311111111133b33333333333333333333333333333
333311112222222222222211113333333333333333111111114444ffff1111ffffffff1111ffff4444111117766dd55511333333333333333333333333333333
33333311aaaa222222aaaa11333333333333333333111111114444ffff1111ffffffff1111ffff4444111117766dd55511333333333333333333333333333333
33333311aaaa222222aaaa11333333333333333333111111114444ffff1111ffffffff1111ffff44441117766dd5511133333333333333333333333333333333
3333331122aaaa22aaaa2211333333333333333333333311114444ffffffffffffffffffffffff44441117766dd551113333333333333333333333333b333333
3333331122aaaa22aaaa2211b33333333333333333333311114444ffffffffffffffffffffffff44441117766dd551113333333333333333333333b33b333333
333322111122222222221111223333333333333333333311114444ffffffffffffffffffffffff441177766dd5511444113333333333333333333333b3333333
333322111122222222221111223333333333333333333311114444ffffffffffffffffffffffff441177766dd551144411333333333333333333333333333333
3333333333117711771133333333333333333333333333333311118888888888888888888888881177666dd5511119994411333333333333333b333333333333
3333333333117711771133333333333333333333333333333311118888888888888888888888881177666dd5511119994411333333333333b33b333333333333
333333332211333b3311223333333333333333333333333b3311118888888888888888888888881166ddd55113333111994411333333333333b3333333333333
33333333221133333b11223333333333333333333333b33b3311118888888888888888888888881166ddd5511333311199441133333333333333333333333333
333333333333333333333333333333333333333333333311117777cccc777777777777cccc777711dd5551133333333311994411333333333333333333333333
333333333333333333333333333333333333333333333311117777cccc777777777777cccc777711dd5551133333333311994411333333333333333333333333
33333333333333333333333333333333333333333b333311117777cccc77777a777777cccc777711111111333333333333119944113333333333333a33333333
33333333333333333333333333333333333333b33b333311117777cccc77777a777777cccc777711111111333333333333119944113333333333333a33333333
3333333333333333333333333333333333333333b333331111ffffccccaaaa7a7caaaaaaaaccccff111111333333333333119944113333333333337a73333333
33333333333333333333333333333333333333333333331111ffffccccaaaacaccaaaaaaaaccccffff11113333333333b33b1199441113333333333a33333333
33333333333333333333333333333333333333333333331111ffffccccaaaacaccaaaaaaaaccccffff1111333333333333b31199441113333333333a33333b33
33333333333333333333333333333333333333333333331111ffffccccaaaaccccaaaaaaaaccccffff111133333333333333331199444113333333333333333b
333333333333333333333333333333333333333333333311114444cccc1111cccccccccccc111144441111333333333333333311994441133333333333333333
333333333333333333333333333333333333333333333311114444cccc1111cccccccccccc111144441111333333333333333333114441133333333333b33333
3333333333333333333333333b333333333a333333333311114444cccc1111cccccccccccc11114444111133333a333333333333114441133333333b33b33333
3333333333333333333333b33b333333333a333333333311114444cccc1111cccccccccccc11114444111133333a33333333333333111333333333333b333333
333333333333333333333333b3333333337a7333333333333311114444111133331111444411113333333333337a733333333333331113333333333333333333
33333333333333333333333333333333333a3333333333333311114444111111111111444411113333333333333a333333333333333333333333333333333333
33333333333333333333333333333333333a3333333111111111114444111111111111444411111111333333333a333333333333333333333333333333333333
33333333333333333333333333333333333333311111111111111144441111111111114444111111111111333333333333333333333333333333333333333333
33333333333333333333333333333333333331111111111111444444441111111111114444444411111111113333333333333333333333333333333333333333
3333333333333333333333333333333333331111111111111144444444111111111111444444441111111111133333333333333333b333333333333333333333
333333333b333333333333333333333333311111111111111144444444111111111111444444441111111111113333333333333b33b333333333333333333333
331111113b3333333333333333333333333111111111111111444444441111111111114444444411111111111133333333333333111111333333333333333333
33111111b33333333333333333333333333311111111111111111111111111111111111111111111111111111333333333333333111111333333333333333333
11aa77aa1133333333333333333333333311a111111111111111111111111111111111111111111111111111333333333333b311aa77aa113333333333333333
11aa77aa1133333333333333333333333311aa71111111111111111111111111111111111111111111111133333333333b33b311aa77aa113333333333333333
aa77aaaaaa113333333111111333333311aa77aaaaa11111111111111111111111111111111111111133333111111333333b11aa77aaaaaa1133333331111113
aa77aaaaaa1133333331111113333b3311aa77aaaaaa113333311111111111111111111111aaaa113333333111111333333311aa77aaaaaa1133333331111113
aaaaaaaa99119443311aa77aa113333411aaaaaaaa99119443311aa77aa11b333411aaaaaaaa99119443311aa77aa113333411aaaaaaaa99119443311aa77aa1
aaaaaaaa99119443311aa77aa113333411aaaaaaaa99119443311aa77aa113333411aaaaaaaa99119443311aa77aa113333411aaaaaaaa99119443311aa77aa1
11999999114442211aa77aaaaaa113344411999999114442211aa77aaaaaa113344411999999114442211aa77aaaaaa113344411999999114442211aa77aaaaa
11999999114442211aa77aaaaaa113344411999999114442211aa77aaaaaa113344411999999114442211aa77aaaaaa113344411999999114442211aa77aaaaa
bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa9
bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa991194411bbbb11bbbb1192411aaaaaaaa9
11eebbee1122224441199999911444244211eebbee1122224441199999911444244211eebbee1122224441199999911444244211eebbee112222444119999991
11eebbee1122224441199999911444244211eebbee1122224441199999911444244211eebbee1122224441199999911444244211eebbee112222444119999991
44113311444442411bbbb11bbbb119244444113311444442411bbbb11bbbb119244444113311444442411bbbb11bbbb119244444113311444442411bbbb11bbb
44113311444442411bbbb11bbbb119244444113311444442411bbbb11bbbb119244444113311444442411bbbb11bbbb119244444113311444442411bbbb11bbb
9999999999999244211eebbee1122224499999999999999244211eebbee1122224499999999999999244211eebbee1122224499999999999999244211eebbee1
9999999999999244211eebbee1122224499999999999999244211eebbee1122224499999999999999244211eebbee1122224499999999999999244211eebbee1
22222222222222444441133114444424422222222222222244444113311444442442222222222222224444411331144444244222222222222222444441133114
22222222222222444441133114444424422222222222222244444113311444442442222222222222224444411331144444244222222222222222444441133114
44444444444442449999999999999922244444444444444244999999999999992224444444444444424499999999999999222444444444444442449999999999
44444444444442449999999999999922244444444444444244999999999999992224444444444444424499999999999999222444444444444442449999999999
11111111111111442222222222222221111111111111111144222222222222222111111111111111114422222222222222211111111111111111442222222222
11111111111111442222222222222221111111111111111144222222222222222111111111111111114422222222222222211111111111111111442222222222
33333333333333224444444444444422333333333333333322444444444444442233333333333333332244444444444444223333333333333333224444444444
__sfx__
00020000182501c25020250242500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00020000140501605018050160501405000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000400001a0501d05021050240500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000100000c02000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000400002005024050270502c05000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00080000180501c0502105024050270502c05030050000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0004000016350133500f3500b35000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00040000103500d3500a35007350000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
