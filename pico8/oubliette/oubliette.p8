pico-8 cartridge // http://www.pico-8.com
version 43
__lua__
-- oubliette
-- playtest build V0.1.0
-- turn-by-turn first-person dungeon crawl

mw,mh=19,19
vx0,vy0,vx1,vy1=1,8,126,91
view_cx,view_cy=64,47

-- The middle band has its own stone, fire, and shadow colours.
world_palette=split("0,129,133,131,4,5,6,7,8,9,10,11,140,134,128,143")

-- Irregular 4x4 coverage, transparent to black; stable between redraws.
dark_patterns=split("0xffff,0xfeff,0xfedf,0x7edf,0x7ede,0x7ade,0x7ad6,0x7a96,0x5a96,0x5a94,0x5294,0x5284,0x1284,0x1280,0x0280,0x0200,0x0000")

dirs={{0,-1},{1,0},{0,1},{-1,0}}
dnames=split("n,e,s,w")

tiles={
 wall=1,
 floor=0,
 grate=2
}

themes=split("crypt,moss,brick,pit")

-- Sprite indices follow the species and pickup orders below.
mon_spr=split("0,2,4,6,8,10")
mon_size=split("20,24,26,32,30,32")
mon_idle=split("42,44,100,102,132,134")
sp_ooze,sp_reach,sp_glide=38,40,174
sp_grate,sp_shaft,sp_torch=12,14,170
sp_potion,sp_key,sp_coin,sp_sword,sp_shield,sp_ration=32,33,34,35,36,37
item_spr={sp_potion,sp_key,sp_coin,sp_sword,sp_shield,sp_ration,46}

-- Species: name, health, attack, XP, shield-break chance.
mon_db={}
for row in all(split("rat,4,1,2,0.05;slime,6,2,3,0;bat,5,2,4,0.1;skel,8,3,5,0.2;gob,10,4,7,0.3;wraith,14,5,10,0.4",";")) do
 local name,hp,attack,xp,wear=unpack(split(row))
 add(mon_db,{n=name,h=hp,a=attack,xp=xp,breakage=wear})
end

function reset_player()
 hp,maxhp,lvl,xp=26,26,1,0
 gold,pots,keys,food=0,1,0,3
 atk,notches,def=4,0,0
 turns,floor_n,next_drop=0,1,1
 motion_t,hit_t,hurt_t,shield_t=0,0,0,0
 rest_death,action_keys_held=false,false
end

function _init()
 -- Unpack six wall details and the door before lighting reuses rows 48..79.
 -- Source rectangles and destinations in the 32px grid at 0x8000.
 poke(0x5f55,0x80)
 cls()
 for rect in all(split("0,48,32,11,0,9;64,48,32,10,32,0;0,59,32,9,64,5;0,68,32,12,96,20;64,58,16,22,8,42;80,58,16,22,36,36,24,22;96,48,32,32,64,32",";")) do
  sspr(unpack(split(rect)))
 end
 poke(0x5f55,0x60)
 reset_player()
 g,mons,items={},{},{}
 px,py,dir,theme=1,1,1,1
 shake,torch_frame,idle_frame=0,0,0
 motion_x,motion_y,shield_loss=0,0,0
 poke(0x5f2d,1)
 -- Rows 8..91 use the world palette (ten full bytes and four bits).
 memset(0x5f70,0,16)
 memset(0x5f71,255,10)
 poke(0x5f7b,15)
 state="title"
 msg,reply,msg_t,view_dirty="z enters the oubliette",nil,999,true
end

function _update60()
 if motion_t+hit_t+hurt_t+shield_t>0 then view_dirty=true end
 motion_t=max(0,motion_t-1)
 hit_t=max(0,hit_t-1)
 hurt_t=max(0,hurt_t-1)
 shield_t=max(0,shield_t-1)
 local idle=flr(time()*8)%16
 if idle!=idle_frame then idle_frame=idle view_dirty=true end
 local nf=flr(time()*7.5)%2
 if nf!=torch_frame then
  torch_frame=nf
  view_dirty=true
 end
 if msg_t>0 then
  msg_t-=1
  if msg_t==0 then view_dirty=true end
 end
 if shake>0 then
  shake-=1
  view_dirty=true
 end

 local b0,b1,b2,b3=btnp(0),btnp(1),btnp(2),btnp(3)
 local b4,b5=btnp(4),btnp(5)
 -- Release the menu key before confirming, cancelling, or acting again.
 if action_keys_held then
  b4,b5=false,false
  if not btn(4) and not btn(5) then action_keys_held=false end
 end
 if b0 or b1 or b2 or b3 or b4 or b5 then view_dirty=true end

 if state=="title" or state=="dead" then
  if b4 or b5 then new_run() end
  return
 end

 if state=="actions" then
  if b5 then state="play" action_keys_held=true
  elseif b2 then action_index=(action_index-2)%#action_list+1
  elseif b3 then action_index=action_index%#action_list+1
  elseif b4 then
   state="play"
   action_keys_held=true
   action_list[action_index].run()
  end
  return
 end

 if b0 then turn_left()
 elseif b1 then turn_right()
 elseif b2 then walk(1)
 elseif b3 then walk(-1)
 elseif b4 then use_z()
 elseif b5 then open_actions() end
end

function _draw()
 if not view_dirty then return end
 view_dirty=false
 poke(0x5f5f,0)
 cls(0)
 if state=="title" then
  draw_title()
 else
  draw_view()
  draw_hud()
  draw_msg()
  if state=="dead" then draw_dead() end
  if state=="actions" then draw_actions() end
 end
 -- Sprite blits reset palettes, so apply the display palette last.
 pal(1,129,1)
 pal(2,133,1)
 pal(3,131,1)
 for c=0,15 do pal(c,world_palette[c+1],2) end
 poke(0x5f5f,0x10)
end

function new_run()
 reset_player()
 state="play"
 new_floor()
 say("you land below an open shaft.")
end

function new_floor(response)
 theme=(floor_n-1)%#themes+1
 -- Preserve the first RNG draw used by existing floor seeds.
 rnd(9000)
 g,mons,items={},{},{}
 fill_map()
 carve_dungeon()
 place_grate()
 place_loot(6+flr(floor_n*.8))
 place_mons(5+floor_n*2)
 place_prisoner()
 -- Face the passage from the parent room. Offset 1 can be an exit.
 for i=2,6,2 do
  local r=rooms[i]
  local a=r.parent
  for offset=2,0,-2 do
   local key=r.x==a.x and id(r.x+offset,r.y+(r.y>a.y and r.h or -1))*2+1
    or id(r.x+(r.x>a.x and r.w or -1),r.y+offset)*2
   if not prisoner or key!=prisoner.key then
    marks[key]=(floor_n+i/2-2)%6
    break
   end
  end
 end
 -- The shaft is in the NW corner of the first room, at least 3x3.
 px,py,dir=1,1,2
 arrival,action_lock={x=px,y=py},nil
 local landing=next_drop==1 and "floor "..floor_n..": "..themes[theme]
  or (next_drop<0 and "a short fall" or "a long fall").." / f"..floor_n
 next_drop=1
 say(landing,response)
end

function id(x,y)
 return y*mw+x+1
end

function inb(x,y)
 return x>=0 and y>=0 and x<mw and y<mh
end

function cell(x,y)
 if not inb(x,y) then return tiles.wall end
 return g[id(x,y)] or tiles.wall
end

function set_cell(x,y,v)
 if inb(x,y) then g[id(x,y)]=v end
end

function open_cell(x,y)
 return cell(x,y)!=tiles.wall
end

function fill_map()
 prisoner,trail,marks=nil,{},{}
 for i=1,mw*mh do g[i]=tiles.wall end
end

function carve_dungeon()
 -- Room sites reserve two or more solid tiles between their footprints.
 -- ponytail: a 3x3 room lattice keeps routing safe on the 19x19 map;
 -- use a larger placement search only if larger floors need freer shapes.
 rooms,passages={},{}
 -- A spare column between rows keeps east/west steps from wrapping.
 local sites={}
 for row=0,2 do
  for col=0,2 do
   local x,y=1+col*6,1+row*6
   local slot=row*4+col
   sites[slot]={slot=slot,x=x,y=y,w=3+flr(rnd(2)),h=3+flr(rnd(2))}
  end
 end
 rooms[1]=sites[0]
 sites[0]=nil
 local count=6+flr(rnd(3))
 while #rooms<count do
  local frontier={}
  for a in all(rooms) do
   for step in all({-4,1,4,-1}) do
    local b=sites[a.slot+step]
    if b then add(frontier,{a,b}) end
   end
  end
  local a,b=unpack(add(passages,rnd(frontier)))
  b.parent=a
  sites[b.slot]=nil
  add(rooms,b)
 end

 -- One optional extra connection makes a loop without punching room walls.
 local loops={}
 for a in all(rooms) do
  for b in all(rooms) do
   if a.slot<b.slot and distance(a,b.x,b.y)==6 and a.parent!=b and b.parent!=a then
    add(loops,{a,b})
   end
  end
 end
 if #loops>0 and rnd()<.75 then add(passages,rnd(loops)) end
 for room in all(rooms) do
  for y=room.y,room.y+room.h-1 do
   for x=room.x,room.x+room.w-1 do
    set_cell(x,y,tiles.floor)
   end
  end
 end
 for edge in all(passages) do
  -- Adjacent room centers are six steps apart. Both ends are already open.
  local a,b=unpack(edge)
  for i=1,5 do
   set_cell(a.x+1+sgn(b.x-a.x)*i,a.y+1+sgn(b.y-a.y)*i,tiles.floor)
  end
 end
end

function free_floor()
 -- Interior tiles are x+y-2 steps from (1,1) without walls.
 local choices={}
 for y=1,mh-2 do
  for x=1,mw-2 do
   if cell(x,y)==tiles.floor and x+y>6 and not monster_at(x,y) and not item_at(x,y) then
    add(choices,{x,y})
   end
  end
 end
 if #choices==0 then return end
 local p=rnd(choices)
 return p[1],p[2]
end

function exits(x,y)
 local n=0
 for v in all(dirs) do
  if open_cell(x+v[1],y+v[2]) then n+=1 end
 end
 return n
end

function place_prisoner()
 prisoner=nil
 -- Leave the player wondering whether they missed a door.
 if rnd()>=.8 then return end
 local choices={}
 for y=1,mh-2 do
  for x=1,mw-2 do
   if cell(x,y)==tiles.floor and x+y>10 and exits(x,y)<=2 then
    for v in all(dirs) do
     local wx,wy=x+v[1],y+v[2]
     if cell(wx,wy)==tiles.wall and exits(wx,wy)==1 then
      add(choices,{x=wx,y=wy,key=id(wx,wy)*2+abs(v[2]),trader=true})
     end
    end
   end
  end
 end
 if #choices==0 then return end
 prisoner=rnd(choices)
 local offer=rnd(split("1,potion,18;2,iron key,25;4,blade notch,30;5,shield,30;6,ration,10",";"))
 prisoner.t,prisoner.name,prisoner.price=unpack(split(offer))
end

function prisoner_at(x,y)
 return prisoner and prisoner.x==x and prisoner.y==y
end

function buy_prisoner_item()
 if action_lock.sold then return end
 if gold<action_lock.price then
  say("not enough gold") state="actions" return
 end
 gold-=action_lock.price
 action_lock.sold=true
 tick(take_item(action_lock))
end

function place_grate()
 -- Breadth-first order measures actual walking distance through the rooms.
 local queue={{1,1}}
 local visited={[id(1,1)]=true}
 -- all() follows cells appended during traversal.
 for p in all(queue) do
  for v in all(dirs) do
   local x,y=p[1]+v[1],p[2]+v[2]
   local k=id(x,y)
   if open_cell(x,y) and not visited[k] then
    visited[k]=true
    add(queue,{x,y})
   end
  end
 end
 local x,y=unpack(queue[#queue])
 set_cell(x,y,tiles.grate)
end

function place_loot(n)
 -- Cumulative thresholds in loot order, with gold as the fallback.
 local limits={.19,.33,.48,.58,.67,.82,1}
 local kinds=split("1,2,6,4,5,7,3")
 for i=1,n do
  local x,y=free_floor()
  if not x then return end
  local r,k=rnd(),1
  while r>=limits[k] do k+=1 end
  add(items,{x=x,y=y,t=kinds[k]})
 end
end

function place_mons(n)
 for i=1,n do
  local x,y=free_floor()
  if not x then return end
  local t=mid(1,flr(rnd(2+floor_n/2))+1,#mon_db)
  local elite=rnd()<min(.24,floor_n*.025)
  local hpv=mon_db[t].h+floor_n+(elite and 5 or 0)
  add(mons,{
   x=x,y=y,t=t,hp=hpv,mhp=hpv,
   atk=mon_db[t].a+flr(floor_n/3),
   elite=elite,wake=0
  })
 end
end

function turn_left()
 motion_t,motion_x,motion_y=6,-5,0
 dir=(dir+2)%4+1
 tick("turn left")
end

function turn_right()
 motion_t,motion_x,motion_y=6,5,0
 dir=dir%4+1
 tick("turn right")
end

function walk(step)
 local nx,ny=front(step)
 local m=monster_at(nx,ny)

 if m then
  if step>0 then hit_monster(m)
  else tick("enemy blocks retreat") end
  return
 end

 if not open_cell(nx,ny) then
  if step>0 and prisoner_at(nx,ny) then open_actions(prisoner) return end
  shake=6
  say("stone refuses you")
  sfx(7+theme) -- wall instruments 4..7, knocks 8..11
  return
 end

 -- Keep the approach visible after turning at a junction. Include the start.
 local heading=dirs[step>0 and dir or (dir+1)%4+1]
 local from=id(px,py)
 trail[from]=trail[from] or heading
 trail[id(nx,ny)]=heading
 px,py=nx,ny
 motion_t,motion_x,motion_y=6,0,step*2
 local it=item_at(px,py)
 local result=it and take_item(it)
 if cell(px,py)==tiles.grate then inspect_grate() end
 tick(result)
end

function inspect_grate()
 open_actions({grate=true})
end

-- One level-up point depends on each of the first two blade notches.
function blade_need()
 return lvl>=10 and 2 or lvl>=7 and 1 or 0
end

function blade_warning()
 return notches<=blade_need() and " -2 atk" or ""
end

function throw_blade(target)
 notches-=1
 hit_monster(target,1)
end

function room_at(x,y)
 for r in all(rooms) do
  if x>=r.x and x<r.x+r.w and y>=r.y and y<r.y+r.h then return r end
 end
end

function throw_potion()
 pots-=1
 local roll=rnd(16)
 if roll>=14 then
  -- Only the next successful descent reveals the latest shift.
  next_drop=roll>=15 and floor_n>1 and -1 or 3
  tick("glass breaks. nothing happens")
 elseif roll>=10 then
  local gain=min(11,maxhp-hp)
  hp+=gain
  tick(gain>0 and "your wounds close +"..gain.." hp" or "a warm glow. hp full")
 else
  local room=room_at(px,py)
  local fire,count,before,purse=roll<6,0,lvl,gold
  if fire then shake=3 sfx(14,0) end
  for m in all(mons) do
   if m.hp>0 and (room and room_at(m.x,m.y)==room or not room and distance(m,px,py)==1) then
    count+=1
    if fire then damage_monster(m,floor_n+5)
    else m.ice=2 end
   end
  end
  local result=fire and "flames erupt" or "the air freezes"
  if count>0 then result=fire and "fire hits "..count or count.." frozen for 2 turns" end
  if gold>purse then result..=" +"..(gold-purse).."g" end
  if lvl>before then result..=" / level "..lvl end
  tick(result)
 end
end

-- Resolve without acting so the idle HUD follows the same priority as Z.
function z_action()
 local free="no turn spent"
 if cell(px,py)==tiles.grate then return inspect_grate,nil,"z inspect grate",free end

 if notches>0 then
  for d=1,4 do
   local tx,ty=front(d)
   if not open_cell(tx,ty) then break end
   local target=monster_at(tx,ty)
   if target then
    return throw_blade,target,"z throw -1 notch"..blade_warning(),d==1 and "up melee / 1 turn each"
   end
  end
 end

 local x,y=front(1)
 if prisoner_at(x,y) then return open_actions,prisoner,"z talk",free end
 local m=monster_at(x,y)
 if m then return hit_monster,m,"up or z attack" end

 if cell(x,y)==tiles.grate then return inspect_grate,nil,"z inspect grate",free end

 local it=item_at(px,py)
 if it and it.t==7 then return open_actions,it,"z inspect chest",free end
 it=item_at(x,y)
 if it and open_cell(x,y) then
  if it.t==7 then return open_actions,it,"z inspect chest",free end
  return walk,1,"up or z take item"
 end

 return nil,nil,"arrows move  z use","steps and turns let foes act"
end

function use_z()
 local act,target=z_action()
 if act then act(target) else say("nothing answers") end
end

function add_action(name,hint,run,free)
 add(action_list,{n=name,hint=hint,run=run,free=free})
end

function open_actions(lock)
 action_lock,action_list=lock,{}
 if lock then
  local leave="leave it locked"
  if lock.trader then
   say("thrown in, like you. gold buys hope.")
   if not lock.sold then
    add_action("buy "..lock.name,lock.price.." gold / one item",buy_prisoner_item,gold<lock.price)
   end
   leave=lock.sold and "nothing left, friend" or "keep your gold"
  else
   local hint=lock.grate and "1 key / descend" or "1 key / open the chest"
   add_action("use a key",keys>0 and hint or "no keys",use_lock_key,keys<=0)
   add_action("break the lock",lock_break_hint(),break_lock)
  end
  add_action("leave",leave,function() end,true)
 else
  add_action("listen","locate nearby foes",listen_turn)
  if food>0 then
   local hint=foe_adjacent() and "can't eat near foes"
    or hp==maxhp and "hp full / keep food"
    or "1 food +"..min(maxhp-hp,2+lvl).."hp"
   add_action("eat",hint,eat_food)
  end
  if pots>0 then add_action("potion","throw 1 / random",throw_potion) end
 end
 action_index,action_keys_held=1,true
 state,view_dirty="actions",true
end

function distance(m,x,y)
 return abs(m.x-x)+abs(m.y-y)
end

function foe_adjacent()
 for m in all(mons) do
  if m.hp>0 and distance(m,px,py)==1 then return true end
 end
end

function eat_food()
 if food<=0 then say("no food") return end
 if foe_adjacent() then tick("can't eat in combat",true) return end
 if hp<maxhp then
  food-=1
  hp=min(maxhp,hp+2+lvl)
  tick("ration and a breath",true)
 else
  tick("already full",true)
 end
end

function listen_turn()
 -- Listen down open passages within pursuit range. On ties prefer
 -- an unseen source (right, behind, left) to one straight ahead.
 local best,clue=7,"silence."
 for i=1,4 do
  local v=dirs[(dir+i-1)%4+1]
  for d=1,best-1 do
   local x,y=px+v[1]*d,py+v[2]*d
   if not open_cell(x,y) then break end
   local m=monster_at(x,y)
   if m then
    best=d
    clue=split("claws scratch,wet slaps,wings beat,bones rattle,boots scuff,a whisper")[m.t]
     .." "..split("to your right,behind you,to your left,ahead")[i].."."
    break
   end
  end
 end
 tick(clue,true)
end

function tick(t,resting)
 local armor=def
 turns+=1
 -- Only pair results from this turn. Quiet steps can leave the HUD alone.
 local response=monsters_act()
 if def<armor then
  shield_loss,shield_t=armor-def,45
  sfx(15,2)
 end
 if hp<=0 then
  hp,state=0,"dead"
  rest_death=resting==true
  t=t or "you fall on floor "..floor_n
 end
 if t or response then say(t or "",response) end
end

function front(n,side)
 side=side or 0
 local f=dirs[dir]
 local r=dirs[dir%4+1]
 return px+f[1]*n+r[1]*side,py+f[2]*n+r[2]*side
end

function monster_at(x,y)
 for m in all(mons) do
  if m.hp>0 and m.x==x and m.y==y then return m end
 end
 return nil
end

function item_at(x,y)
 for it in all(items) do
  if it.x==x and it.y==y then return it end
 end
 return nil
end

function take_item(it)
 local label
 if it.t==1 then pots+=1 label="potion"
 elseif it.t==2 then keys+=1 label="iron key"
 elseif it.t==3 then
  local g=5+flr(rnd(12))
  gold+=g
  label=g.." gold"
 elseif it.t==4 then notches+=1 label="blade notches +1"
 elseif it.t==5 then def+=1 label="shield +1"
 elseif it.t==6 then food+=1 label="ration"
 elseif it.t==7 then open_actions(it) return
 end
 del(items,it)
 return label
end

function use_lock_key()
 if keys<=0 then
  state="actions"
  say("no keys")
  return
 end
 keys-=1
 open_lock()
end

function lock_break_chance()
 return min(75,10+notches*5)
end

function lock_break_hint()
 return lock_break_chance().."% open / "..(notches>0 and "25% loss"..blade_warning() or "no notches")
end

function break_lock()
 local opened=rnd()<lock_break_chance()/100
 local broken=notches>0 and rnd()<.25
 if broken then notches-=1 end
 if opened then
  open_lock()
 else
  tick("lock holds")
  if state!="dead" then
   action_list[2].hint=lock_break_hint()
   state="actions"
  end
 end
 if broken then say(msg.." / notch -1",reply) end
end

function open_lock()
 if action_lock.grate then
  tick("grate swings open")
  if state!="dead" then
   floor_n+=next_drop
   hp=min(maxhp,hp+4)
   state="play"
   new_floor(reply)
  end
 else
  local g=14+flr(rnd(22))
  gold+=g
  local loot
  if rnd()<.45 then pots+=1 loot="potion"
  elseif rnd()<.7 then notches+=1 loot="notch"
  else def+=1 loot="shield" end
  del(items,action_lock)
  tick("chest "..g.."g +1 "..loot)
 end
end

function hit_monster(m,thrown_damage)
 hit_t,shake=10,3
 -- Separate attack, hurt, shield and level-up channels for the same turn.
 sfx(thrown_damage and 13 or 12,0)
 local power=atk+notches-max(0,blade_need()-notches)
 local dmg=thrown_damage or max(1,power+flr(rnd(4))-1-(m.elite and 1 or 0))
 tick(damage_monster(m,dmg,thrown_damage))
end

-- Resolve one victim without advancing other monsters during a blast.
function damage_monster(m,dmg,thrown)
 local species=mon_db[m.t]
 local result
 m.hp-=dmg
 if m.hp<=0 then
  local mass=m.mass or 1
  xp+=(species.xp+floor_n)*mass
  result=species.n.." undone"
  -- Keep one roll per kill so potion drops and later turns stay in sync.
  local roll=flr(rnd(4))
  local coins=m.t==5 and 2+roll or m.t==4 and max(0,roll-1) or 0
  if coins>0 then
   gold+=coins
   result..=" +"..coins.."g"
  end
  if rnd()<.14 and m.t==5 then add(items,{x=m.x,y=m.y,t=1}) end
  local before=lvl
  level_check()
  if lvl>before then result..=" / level "..lvl end
 else
  m.wake=60
  result=(thrown and "throw " or "hit ")..species.n.." -"..dmg
 end
 return result
end

function level_check()
 while xp>=lvl*10 do
  xp-=lvl*10
  lvl+=1
  maxhp+=5
  hp=maxhp
  atk+=1
  if lvl%2==0 then def+=1 end
  sfx(16,3)
 end
end

function monsters_act()
 local acted={}
 local hits,damage,armor=0,0,def
 local response
 for m in all(mons) do
  if m.hp>0 and not acted[m] then
   acted[m]=true
   if (m.ice or 0)>0 then m.ice-=1
   elseif m.t==2 and combine_slime(m,acted) then
    if hits==0 and distance(m,px,py)<=4 and has_line(m.x,m.y,px,py) then
     response="slimes combine x"..m.mass
    end
   else
    local d=distance(m,px,py)
    if d==1 then
     local dmg
     dmg,response=take_hit(m)
     hits+=1
     damage+=dmg
    elseif d<7 and has_line(m.x,m.y,px,py) then
     m.wake=70
     hunt(m)
    elseif m.wake>0 or rnd()<.08 then
     wander(m)
    end
   end
   if m.wake>0 then m.wake-=1 end
  end
 end
 if hits>1 then response=hits.." foes hit -"..damage end
 if def<armor then response..=" / shield -"..(armor-def) end
 return response
end

function take_hit(m)
 local species=mon_db[m.t]
 local fx,fy=front(1)
 local exposed=m.x!=fx or m.y!=fy
 local dmg=max(1,m.atk-def+flr(rnd(3))-1)
 if exposed then dmg+=1 end
 hp-=dmg
 hurt_t,shake=10,5
 if def>0 and m.t!=2 and rnd()<min(.75,species.breakage+max(0,m.atk-species.a)*.05+(m.elite and .10 or 0)) then
  def-=1
 end
 sfx(1,1)
 return dmg,species.n..(exposed and " flanks -" or " hits -")..dmg
end

function combine_slime(m,acted)
 for other in all(mons) do
  if other.t==2 and other.hp>0 and (other.ice or 0)==0 and not acted[other] and distance(m,other.x,other.y)==1 then
   m.hp+=other.hp
   m.mhp+=other.mhp
   m.atk+=other.atk
   m.mass=(m.mass or 1)+(other.mass or 1)
   m.elite=m.elite or other.elite
   m.wake=max(m.wake,other.wake)
   other.hp=0
   acted[other]=true
   return true
  end
 end
end

function has_line(x,y,tx,ty)
 local dx,dy=tx-x,ty-y
 if dx!=0 and dy!=0 then return abs(dx)+abs(dy)<4 end
 for i=1,abs(dx)+abs(dy)-1 do
  x+=sgn(dx)
  y+=sgn(dy)
  if not open_cell(x,y) then return false end
 end
 return true
end

function hunt(m)
 local dx,dy=px-m.x,py-m.y
 local a,b=abs(dx),abs(dy)
 if a<b or (a==b and rnd()<.5) then dx=0 else dy=0 end
 move_mon(m,m.x+sgn(dx),m.y+sgn(dy))
end

function wander(m)
 local v=dirs[flr(rnd(4))+1]
 move_mon(m,m.x+v[1],m.y+v[2])
end

function move_mon(m,x,y)
 if open_cell(x,y) and not monster_at(x,y) and (x!=px or y!=py) then
  m.x,m.y=x,y
 end
end

function say(t,response)
 msg,reply,msg_t,view_dirty=t,response,90,true
end

function clip_view()
 clip(vx0,vy0,vx1-vx0+1,vy1-vy0+1)
end

-- Project a world offset onto the forward and right axes.
function view_offset(dx,dy)
 local f,r=dirs[dir],dirs[dir%4+1]
 return dx*f[1]+dy*f[2],dx*r[1]+dy*r[2]
end

function draw_view()
 local ox,oy=motion_x*motion_t/6,motion_y*motion_t/6
 if shake>0 then
  ox+=(turns+shake)%3-1
  oy+=(turns*2+shake)%3-1
 end

 if backdrop_theme!=theme then
  cache_ground()
  -- One 32x32 wall per theme. Bake sconce light and distant values
  -- once, keeping all three versions aligned at every wall intersection.
  local lit=split("14,14,4,3,4,13,6,7,8,9,10,11,5,15,2,15")
  local far=split("0,1,2,3,2,2,3,7,8,9,10,11,1,5,1,15")
  for v=0,31 do
   for u=0,31 do
    local c=sget((theme-1)*32+u,96+v)
    local glow=(u-16)^2+(v-7)^2
    sset(u,48+v,glow<72 and lit[c+1] or c)
    sset(64+u,48+v,far[c+1])
   end
  end
  backdrop_theme=theme
 end
 -- Crop the padded 144x90 backdrop at the nearest camera pixel.
 local dx,dy=flr(ox+.5),flr(oy+.5)
 local src=0xc000+dx%2*0x2000+(3-dy)*72+flr((8-dx)/2)
 for y=vy0,vy1 do
  memcpy(0x6000+y*64,src,64)
  src+=72
 end

 -- Floor marks and openings share the ground projection. Walls cover them.
 local actors={}
 clip_view()
 for d=4,1,-1 do
  for side=-4,4 do
   local x,y=front(d,side)
   if open_cell(x,y) then
    local feet=trail[id(x,y)]
    if cell(x,y)==tiles.grate then draw_opening(x,y,false,ox,oy)
    elseif feet and d<=3 then draw_tracks(d,side,feet,dx,dy) end
    local r=rect_for_depth(d+.5)
    local shift=38*side/view_z(d)+ox
    r={r[1]+shift,r[2]+oy,r[3]+shift,r[4]+oy}
    local it=item_at(x,y)
    if it then add(actors,{kind="item",d=d,r=r,obj=it}) end
    local m=monster_at(x,y)
    if m then add(actors,{kind="monster",d=d,r=r,obj=m}) end
   end
  end
 end
 if arrival then draw_opening(arrival.x,arrival.y,true,ox,oy) end

 wall_depth,wall_keys={},{}
 local objects,torches={},{}
 palt(0,false)
 -- A sprite's second fill colour is transparent during the detail blend.
 for c=0,15 do pal(c,c,2) end
 for sx=vx0,vx1 do
  local hit=cast_wall(sx-ox)
  local depth,key=hit.d,hit.key
  local z=view_z(depth)
  local top=view_cy-16.5/z+oy
  local bottom=view_cy+22/z+oy
  local height=bottom-top+1
  local decor=prisoner and key==prisoner.key and 6 or marks[key]
  -- Only the two side faces ahead carry sconces. Keep the near corners dark.
  local warm=hit.side and depth>=.5 and depth<2.5 and not decor
  local u=flr(hit.u*32)
  -- Sample unlit stone directly. The freed 32x32 block holds four poses.
  local tx,ty=(theme-1)*32,96
  if warm then tx,ty=0,48
  elseif depth>=3.5 then tx,ty=64,48 end
  if depth>1.5 and depth<3.5 then
   -- Reveal medium masonry gradually over two moves, using the same geometry.
   sspr(64+u,48,1,32,sx,top,1,height)
   local detail=flr((3.5-depth)*8)
   fillp(dark_patterns[detail+1]+.75)
  end
  sspr(tx+u,ty,1,32,sx,top,1,height)
  fillp()
  -- Sparse hanging iron links belong to the wall, never the floor or a door.
  if theme==1 and key%13==3 and abs(u%16-7)<=1 and not decor then
   local h=(bottom-top)/8
   for link=1,3 do
    local y=top+h*link
    line(sx,y,sx,y+h*.7,(u%16==7 and 1 or 5))
   end
  end
  if decor then
   poke(0x5f54,0x80)
   palt(0,true)
   sspr(decor%4*32+u,flr(decor/4)*32,1,32,sx,top,1,height)
   poke(0x5f54,0)
   palt(0,false)
  end
  darken(sx,top,sx,bottom,depth)
  wall_depth[sx]=depth
  wall_keys[sx]=key
  if warm and not torches[key] then
   torches[key]=true
   local d,side=view_offset(hit.tx-px-.5,hit.ty-py-.5)
   if d>.4 and d<3 then
    local tz=view_z(d)
    add(objects,{kind="torch",d=d,key=key,
     x=view_cx+38*side/tz+ox,
     y=view_cy-8/tz+oy,s=12/tz})
   end
  end
 end
 palt()
 pal(2)
 clip()

 for o in all(actors) do add(objects,o) end
 -- Small scene list: far-to-near insertion sort, then wall-depth clipping.
 for i=2,#objects do
  local o=objects[i]
  local j=i
  while j>1 and objects[j-1].d<o.d do
   objects[j]=objects[j-1]
   j-=1
  end
  objects[j]=o
 end
 for o in all(objects) do draw_visible_object(o) end
 clip_view()
 if hit_t>0 then
  local k=10-hit_t
  line(52+k,62-k,68+k,46-k,7)
  line(53+k,64-k,69+k,48-k,6)
 end
 if hurt_t>0 then rect(1,8,126,91,8) end
 clip()
 draw_view_frame()
end

function cast_wall(sx)
 local f,right=dirs[dir],dirs[dir%4+1]
 local slope=(sx-view_cx)/38
 -- Invert view_z(): lateral offset = slope*(.25+.5*forward distance).
 -- The ray starts inside the current tile and preserves the tuned projection.
 local ox=px+.5+right[1]*slope*.25
 local oy=py+.5+right[2]*slope*.25
 local dx=f[1]+right[1]*slope*.5
 local dy=f[2]+right[2]*slope*.5
 local mx,my=px,py
 local stepx,stepy=sgn(dx),sgn(dy)
 local delta_x=dx==0 and 1024 or abs(1/dx)
 local delta_y=dy==0 and 1024 or abs(1/dy)
 local next_x=(dx<0 and ox-mx or mx+1-ox)*delta_x
 local next_y=(dy<0 and oy-my or my+1-oy)*delta_y
 local distance,axis
 -- A ray crosses at most mw+mh boundaries before leaving this bounded map.
 for step=1,mw+mh do
  if next_x<next_y then
   distance=next_x next_x+=delta_x mx+=stepx axis=0
  else
   distance=next_y next_y+=delta_y my+=stepy axis=1
  end
  -- Rays step one cell at a time and stop at the solid outer wall.
  local tile=id(mx,my)
  if g[tile]==tiles.wall then
   local u=axis==0 and oy+distance*dy or ox+distance*dx
   local tx=axis==0 and mx+(dx<0 and 1 or 0) or mx+.5
   local ty=axis==1 and my+(dy<0 and 1 or 0) or my+.5
   return {d=max(.01,distance),x=mx,y=my,u=u%1,
    side=f[axis+1]==0,key=tile*2+axis,tx=tx,ty=ty}
  end
 end
end

function draw_visible_object(o)
 local start
 for x=vx0,vx1+1 do
  local visible=x<=vx1 and (o.key and wall_keys[x]==o.key or not o.key and wall_depth[x]>=o.d-.01)
  if visible and not start then start=x end
  if not visible and start then
   clip(start,vy0,x-start,vy1-vy0+1)
   if o.kind=="torch" then draw_torch(o.x,o.y,o.s)
   elseif o.kind=="monster" then draw_world_mon(o.obj,o.r,o.d)
   elseif o.kind=="item" then draw_world_item(o.obj,o.r,o.d) end
   start=nil
  end
 end
 clip()
end

function view_z(distance)
 -- Compress visible tile spacing; keep the adjacent boundary at z=.5.
 return .25+distance*.5
end

function rect_for_depth(d)
 if d==0 then return {vx0,vy0,vx1,vy1} end
 local z=view_z(d-.5)
 return {flr(view_cx-19/z),flr(view_cy-16.5/z),ceil(view_cx+19/z),ceil(view_cy+22/z)}
end

function cache_ground()
 -- Two 72px strips leave eight spare pixels at each edge. Keep the
 -- projection and the 4x4 fade aligned across the join at x=64.
 for x=-8,64,72 do
  cls(0)
  camera(x,0)
  draw_ground(true,x)
  draw_ground(false,x)
  camera()
  -- Each byte holds two pixels. Cache both alignments so even a
  -- one-pixel turn needs only one copy per scanline.
  for bank=0xc000,0xe000,0x2000 do
   if bank==0xe000 then
    poke(0x5f54,0x60)
    palt(0,false)
    sspr(1,5,72,90,0,5)
    palt()
    poke(0x5f54,0)
   end
   for y=5,94 do
    memcpy(bank+(y-5)*72+(x+8)/2,0x6000+y*64,36)
   end
  end
 end
 cls(0)
end

-- Project a 16x16 vault and a two-slab 32x16 floor from the same eye.
function draw_ground(ceiling,left)
 local ya=ceiling and vy0-3 or view_cy+2
 local yb=ceiling and view_cy-1 or vy1+3
 local width=ceiling and 16 or 32
 local tx=ceiling and theme*16 or (theme-1)*32
 for y=ya,yb do
  local dist=abs(y-view_cy)
  local z=(ceiling and 16.5 or 22)/max(1,dist)
  local world_z=(z-.25)*2
  local ty=(ceiling and 80 or 32)+flr(world_z*16)%16
  -- The odd alignment needs one extra source pixel on the right.
  for x=left,left+72 do
   local u=flr((x-view_cx)*z/38*16+8)%width
   pset(x,y,sget(tx+u,ty))
  end
  darken(left,y,left+72,y,world_z)
 end
end

function darken(x1,y1,x2,y2,d)
 -- Finish blending wall detail before fading the scene to black at eight.
 local level=mid(0,flr((d-4)*4),16)
 if level==0 then return end
 fillp(dark_patterns[level+1]+.5)
 rectfill(x1,y1,x2,y2,0)
 fillp()
end

function draw_view_frame()
 rect(vx0-1,vy0-1,vx1+1,vy1+1,5)
 rectfill(0,0,127,6,1)
 print("lv "..short_n(lvl),2,1,7)
 line(29,3,41,3,5)
 print("oubliette",46,1,9)
 line(86,3,98,3,5)
 print("f"..short_n(floor_n),102,1,7)
 print(dnames[dir],122,1,10)
end

function draw_torch(x,y,s)
 draw_sprite(sp_torch+torch_frame*2,x-s/2,y-s/2,s,s,false)
end

function draw_tracks(d,side,feet,dx,dy)
 -- Stagger the boots along the old heading. Project toes and heels separately.
 local f,r=view_offset(feet[1],feet[2])
 for foot=-1,1,2 do
  for part=-1,1,2 do
   local along=foot*.14+part*.093-.13
   local z=view_z(d+f*along-r*foot*.09)
   local x=view_cx+38*(side+r*along+f*foot*.09)/z+dx
   local y=view_cy+22/z+dy
   local w=1/z
   local h=.3*w*w
   if part>0 then
    ovalfill(x-2*w,y-2*h,x+2*w,y+2*h,d<3 and 13 or 5)
   else
    rectfill(x-w,y-h,x+w,y+h,d==1 and 13 or 5)
   end
  end
 end
end

function draw_opening(x,y,ceiling,ox,oy)
 local d,side=view_offset(x-px,y-py)
 -- The wider arrival shaft leaves its far rim visible directly overhead.
 local radius=ceiling and 1 or .45
 if d+radius<=0 or d-radius>=8 then return end
 local ya=ceiling and vy0 or view_cy+1+oy
 local yb=ceiling and view_cy-1+oy or vy1
 local id=ceiling and sp_shaft or sp_grate
 palt(0,false)
 for sy=ya,yb do
  local z=(ceiling and 16.5 or 22)/abs(sy-view_cy-oy)
  local forward=(z-.25)*2
  local v=(forward-d)/radius
  if abs(v)<1 then
   local half=sqrt(1-v*v)*radius
   local x0=max(vx0,ceil(view_cx+38*(side-half)/z+ox))
   local x1=min(vx1,flr(view_cx+38*(side+half)/z+ox))
   if x0<=x1 then
    local tv=mid(0,flr((v+1)*8),15)
    clip(x0,sy,x1-x0+1,1)
    sspr((id%16)*8,flr(id/16)*8+tv,16,1,
     view_cx+38*(side-radius)/z+ox,sy,76*radius/z,1)
    darken(x0,sy,x1,sy,forward)
   end
  end
 end
 palt()
 clip_view()
end

function draw_world_item(it,r,d)
 local cx,base=(r[1]+r[3])/2,r[4]
 local s=max(4,(it.t==7 and 18 or 11)/view_z(d))
 ovalfill(cx-s/2,base-5,cx+s/2,base-2,1)
 draw_sprite(item_spr[it.t],cx-s/2,base-s-4,s,s,false)
end

-- One two-second loop. Pose and rise are visual only, in sprite pixels.
function monster_pose(t,frame)
 local beat=frame%8
 local rise,alt=0,false
 if t==1 then alt=frame==6 or frame==8 or frame==9
 elseif t==2 then
  if beat%4==3 then return sp_ooze,0 end
  alt=beat>=4
 elseif t==3 then
  if beat%2==1 then return sp_glide,0 end
  alt=beat%4==2
 elseif t==4 then alt=frame>=10
 elseif t==5 then alt=frame>=5 and frame<=9
 else
  local lift=8-abs(8-frame)
  rise=lift/5
  if lift==4 or lift==5 then return sp_reach,rise end
  alt=lift>=6
 end
 return alt and mon_idle[t] or mon_spr[t],rise
end

function draw_world_mon(m,r,d)
 local cx,base=(r[1]+r[3])/2,r[4]
 local scale=m.t==2 and min(2,sqrt(m.mass or 1)) or 1
 local s=max(6,flr(mon_size[m.t]*scale/view_z(d)))
 local cy=base-s/2-3
 if m.t==3 or m.t==6 then cy-=max(2,7-d) end
 local frozen=(m.ice or 0)>0
 local id,rise=monster_pose(m.t,frozen and 0 or idle_frame)
 local top=cy-s/2-flr(rise*s/16)
 ovalfill(cx-s*.34,base-5,cx+s*.34,base-2,0)
 draw_sprite(id,cx-s/2,top,s,s,frozen and 12 or m.elite and 8 or 0)
 if m.elite then
  pset(cx-3,top-2,10)
  pset(cx,top-4,10)
  pset(cx+3,top-2,10)
 end
 if m.mass and m.mass>1 then
  local label="x"..short_n(m.mass)
  rectfill(cx-#label*2-1,base-12,cx+#label*2,base-6,0)
  print(label,cx-#label*2,base-11,11)
 end
 if m.hp<m.mhp or d==1 then
  local left,y=cx-s/2,cy+s/2+3
  rect(left,y-1,left+s,y+1,1)
  rectfill(left+1,y,left+flr((s-1)*m.hp/m.mhp),y,8)
 end
end

function draw_sprite(id,x,y,w,h,outline)
 palt(0,true)
 local sx,sy=(id%16)*8,flr(id/16)*8
 local sw=(id>=sp_potion and id<=sp_ration) and 8 or 16
 -- Zero is an opaque black outline. Items and UI pass false.
 if outline then
  for c=1,15 do pal(c,outline) end
  if outline==0 then
   sspr(sx,sy,sw,sw,x-1,y-1,w+2,h+2)
  else
   for offset=-1,1,2 do
    sspr(sx,sy,sw,sw,x+offset,y,w,h)
    sspr(sx,sy,sw,sw,x,y+offset,w,h)
   end
  end
  pal()
 end
 sspr(sx,sy,sw,sw,x,y,w,h)
 pal()
 palt()
end

function draw_hud()
 rectfill(0,93,127,127,0)
 print("hp",2,94,8)
 print(hp.."/"..maxhp,14,94,7)
 bar(2,100,58,3,hp/maxhp,8)
 print("xp",67,94,12)
 print(xp.."/"..lvl*10,79,94,7)
 bar(67,100,58,3,xp/(lvl*10),12)
 rectfill(0,104,127,113,1)
 local ids={sp_sword,sp_shield,sp_ration,sp_potion,sp_key,sp_coin}
 local ns={notches,def,food,pots,keys,gold}
 for i=1,6 do
  local x=1+(i-1)*21
  draw_sprite(ids[i],x,105,8,8,false)
  print(short_n(ns[i]),x+9,107,ns[i]>0 and 7 or 13)
 end
 if shield_t>0 then
  rectfill(36,83,91,91,0)
  draw_sprite(sp_shield,38,84,8,8,false)
  print("shield -"..shield_loss,48,85,10)
 end
 if msg_t<=0 and state=="play" then
  local act,target,hint,cost=z_action()
  print(hint,4,115,10)
  print("x menu",100,115,10)
  centered(cost or "1 turn / enemies act",122,6)
 end
end

function bar(x,y,w,h,v,c)
 v=mid(0,v,1)
 rectfill(x,y,x+w,y+h-1,5)
 rectfill(x+1,y,x+w-1,y+h-1,1)
 if v>0 then
  local right=x+max(1,flr((w-1)*v))
  rectfill(x+1,y,right,y+h-1,c)
  pset(right,y,7)
 end
end

function panel(x1,y1,x2,y2,fillc,edgec)
 rectfill(x1-1,y1-1,x2+1,y2+1,0)
 rectfill(x1+1,y1+1,x2-1,y2-1,fillc)
 rect(x1,y1,x2,y2,edgec)
 for x in all({x1,x2}) do
  for y in all({y1,y2}) do
   circfill(x,y,1,edgec)
   pset(x,y,10)
  end
 end
end

function short_n(n)
 if n>999 then return "+++" end
 return n
end

function centered(t,y,c)
 print(t,64-#t*2,y,c)
end

function draw_msg()
 if msg_t>0 then
  if reply then
   if msg!="" then
    print(">",2,115,9)
    print(msg,8,115,7)
   end
   print("!",2,122,8)
   print(reply,8,122,15)
   return
  end
  local text=""
  local y=115
  print(">",2,y,9)
  for word in all(split(msg," ",false)) do
   if #text+#word>29 then
    print(text,8,y,7)
    text=""
    y+=7
    if y>122 then return end
   end
   text=text..word.." "
  end
  print(text,8,y,7)
 end
end

function draw_actions()
 local lock=action_lock
 local a=action_list[action_index]
 local cost=a.free and "no turn spent" or "enemies get a turn"
 local controls="up/down  z act  x back"
 if not lock then
  -- Keep the sightline and the floor clear while choosing a turn.
  panel(3,9,124,39,0,5)
  local single=#action_list==1
  for i=1,#action_list do
   local y=single and 19 or #action_list==3 and 12+(i-1)*7 or 14+(i-1)*9
   if i==action_index then
    rectfill(6,y-1,38,y+5,9)
    print(">",7,y,0)
   end
   print(action_list[i].n,13,y,i==action_index and 0 or 6)
  end
  line(41,12,41,30,5)
  print(a.hint,44,15,7)
  print(cost,44,24,10)
  rectfill(5,32,122,38,1)
  centered(single and "z act  x back" or controls,33,6)
  return
 end
 local trade=lock.trader
 -- Keep row 83 clear for shield loss after a failed lock attempt.
 local footer=28+#action_list*10
 panel(10,11,117,footer+23,0,5)
 rectfill(12,13,115,22,1)
 print(trade and "prisoner" or lock.grate and "grate" or "chest",16,16,7)
 draw_sprite(trade and sp_coin or sp_key,70,14,8,8,false)
 print(trade and "gold "..short_n(gold) or "keys "..short_n(keys),81,16,10)
 for i=1,#action_list do
  local a=action_list[i]
  local y=27+(i-1)*10
  if i==action_index then
   rectfill(14,y-2,113,y+6,9)
   print(">",18,y,0)
  end
  print(a.n,27,y,i==action_index and 0 or 6)
 end
 line(15,footer-3,112,footer-3,5)
 centered(a.hint,footer,7)
 centered(cost,footer+7,a.free and 6 or 10)
 rectfill(12,footer+14,115,footer+21,1)
 centered(controls,footer+16,6)
end

function draw_title()
 -- The labyrinth lives in g, so map RAM holds a 128x64 title scene.
 memcpy(0x6700,0x2000,0x1000)
 sspr(0,24,48,8,16,8,96,16)
 for x in all({8,119}) do
  line(x-4,15,x+4,15,4)
  circfill(x,15,2,4)
  circfill(x,15,1,9)
  pset(x,15,10)
 end
 draw_torch(26,57,18)
 draw_torch(102,57,18)
 centered("first-person dungeon crawl",97,6)
 panel(29,108,98,122,1,5)
 centered("z/x  descend",113,10)
end

function draw_dead()
 local top=rest_death and 14 or 23
 local bottom=rest_death and 81 or 73
 panel(13,top,114,bottom,0,5)
 draw_sprite(mon_spr[6],22,top+5,18,18,false)
 print("lost below",52,top+7,8)
 centered("floor "..floor_n.."  gold "..gold,top+25,7)
 if rest_death then
  centered("achievement unlocked",47,6)
  centered("rest in pieces",54,10)
 end
 panel(34,bottom-18,93,bottom-5,1,5)
 centered("z/x  wake",bottom-13,10)
end

function sgn(v)
 if v<0 then return -1 end
 if v>0 then return 1 end
 return 0
end

__gfx__
000000000000000000000000000000000600000000000060000000666600000000000000000000000000000006600000000000dddd000000000000dddd000000
0000000000000000000000000000000006400000000004600000067777600000000000333300000000000006676000000000ddd50ddd00000000dddeeddd0000
0000000000000000000000bbb0000000d45200000000254d0000677766650000000003bbbb3000000000006766c6000000de00050005dd0000deee1111eedd00
00000000000000000000bb77bbb00000d44220000002244d00006116116500000b003bbbbbb300b00000066c111c600000d5000500050d0000de11000011ed00
0000000004400000000b77bbbbbb000024442d0000d24442000061171165000003bbb33bbb33bb30000006c11111c0000d565556555655d00de1000000001ed0
000000004ff40000000b7bbbbbb3b000244542d00d2454420000076167600000003b31133313b30000006c1811181c000d040005000500d00de1000000001ed0
000000d64544000000b7bbbbbbbbb30002422d6556d22420000001666610000000033aa3baa330000000cc1111111c00dd050005000500dddd100000000001dd
000006655555500000bb11bbbbb11b00024222655622242000d7661d616660000000733bb33700000006c1111111cc60d005000aa005000dde100000000001ed
0000d65555518d0000bb3aa111aa3b3002202181181202200566157775506d00005d4b7117b42000006c00c111cc10c65556555a155655555e100000000001e5
000d555ddd5546d00bbbb3111113bb3002002274472200200650011d1102452005d5423333244400067006cccc1110765505000aa00400555510000000000155
f0054554444446ff0bbbbbb33bbbb330000002f11f2000000600067776245d420b33444444433b0067606c11cc11c067050500050005005005e1000000001e50
f0044dd44444ee700bb3bb11113bb3b000000025520000006500011d1125d65203bb022a92203b300600c1111c11c006050500050005005005e1000000001e50
04444554404400003bb33b33333b33b3000000d00d0000006d00065660245542000344422443bb000006c11cc111c6000056555655565500005e11000011e500
0000ff00000ff0003b33333bbb333333000000000000000000006600500244200000330000330000006c01cc110cc600005e000500055500005eee1111ee5500
0000000000000000033bbb333333bb30000000000000000000006000660000000000bb0000bb000000006c0110c600c00000555505e500000000555ee5e50000
000000000000000000000000000000000000000000000000000765000676000000033300003330000006c00c06000000000000e555000000000000e555000000
0009900000aa900000aaa90000000067000660000000000000000000000000000000000006600000000000000000000000000000000000000000000000000000
006776000a00a9000a79999000000676067776600000000000000000000000000000000667600000000000000000000000000000000000000000000000000000
000660000a00a900a79aa9940000676d7655556d0077979000000000000000000000006766c60000000000000000000000000000000000000001111111111100
0061160000aa9000a99a4994090676d076cc556d0794994900000000bb0000000000066c111c60000000000000440000000000000bb000000019999999999510
06cccc60000a9000a99aa99409976d0066cc555d7949949900000bbbbbb00000000006c11111c0000000000004ff400000000000000000000199699999644551
67c7ccc6000aa900a999999400499000056c5650799999940000b77bbbbb000000006c1811181c0000000000d454400000000bbbbbb000001966999996644551
6ccccc56000a90000a9999400d4099000056650049999444000b7bbbbbb3b0000060cc1111111c06000000d655555000000bb77bbbbbb0001945444444544551
05cccc50000aaa900044440094000000000550000444400000b7bbbbbbbbb300067cc1111111cc670000066555518d0000b77bbbbbbb3b001155111111551511
07770077007077770077700777077770777770777770777700bb11bbbbb11b00676c00c111cc10c60000d655555546df00b7b11bbbbb11b0145444aaa4454511
7600707600707600707600007707607070707070707076070bbb3aa111aa3b30060006cccc111000000d555ddd444e700b7bb3aa111aa3b0145444a1a4454511
6d00606d00606d00606d00006606d0000660000660006d000bbbb3111113bb3000006c11cc11c000000545544444ee000bbb333111113bb3145444aaa4454511
6d00606d00606d66006d00006606d6000660000660006d600bb3bbb333bbb3b00000c1111cc1c00000044dd444044f00b3bbbbbb333bbb3b1454444444454511
d500d0d500d0d500d0d50000dd0d50000dd0000dd000d5003bb33b11111b33b30006c11c11c1c6000044455440000000bb33bb11111bb3bb1464444444465511
d500d0d500d0d500d0d50000dd0d50000dd0000dd000d5003b33333bbb333333006c01c1101c0600ff00ff00000000003b3333bb3bb333b31444444444441511
d400d0d400d0d400d0d40d00dd0d40d00dd0000dd000d40d033bbb333333bb3000006c0110c600c0000000000000000003bbb3333333bb301111111111111111
09990009990094990094990949094990099900099900949900000000000000000006c00c00600000000000000000000000000000000000000000000000000000
1111111111111111111111111111111111111111111111111111111111111111eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee00000000000000000000000000000000
555525555522222111555525222211153333111111111111111113333333331144444242222eeeeee222eee442222eee55122222222210001112222222512255
2222222222222221122222222222212233331112222111111135553333333331222222222222e22222222e22222222e211222222222220112222222222222111
2222222222222221222222222222212233311122222221111333333113311333222222222222ee22ee222e22222222e211122222222221001222222222221111
2222222222222221222222222222212233111112222211111111111111111133222222222222e22222222e22222222e211112222222222101222222222211111
222222e212222221222222222222212213111111111111111111111133331111222222222222e22222222e22222222e211112222222222201222222222111111
2222222222222221222222222222212211111111111111111113333333331111222222222222e22222222e22222222e211111122222222210222222221111111
222222222222222122222222222211221133311111111151113333333333331122222222222eee222222eee222222eee00011111112222211001111001111110
22222222222222212222222222221e2e33553122222211111333333133333333eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee11100000111111101111100000000001
22222e22222222212222222222222112333112222222221113331111111333332222eeeee2244222ee22442222222ee411111111000000011111111111111111
e222ee222222222122222e22222e2122111112222221111111111111111111112222e222222222222e22222222222e2211111222211101112221111111111111
222e222e222222212222222222222122111111111111111111111333333111112222e222222ee2222e22222222222e2211112222222101122222211111111111
22222222222222212222222222222122133333311111111113333355333331112222e222222222222e22222222ee2e2211122222222101222222211111111111
22222222222222212222222222222122333335333111113333333333333333332222e222222e22222e22222222222e2211222222221011222222221111111111
2222222222ee22212222222222222122333331133333333333333313333333332222e22222ee22222e22222222222e2212222222210112222222221111111111
2222222222222211122222222222111211111111133333111111111111111111222eee2222222222eee222222222eee211111111110111111111111111111111
00005555000000555500000055550000000000000000000000000666600000001155d666dd55dd666d55d666d55dd55100000000000000000000000000000000
0052111125005211112500521111250000000000000000000000677776000000001c666c1c6661c677761c6661c666c100000000000001111110000000000000
002066660200206666020020666602000000000000000000000677776650000001c66761c67776cc6761c6771c67676c00000000001115dddd51110000000000
0516777761551677776155167777615000000d0000d0000000061161165000000010c661c67676c0c6c1c66766c6c1c100000000115511555511551100000000
05677766655567776665556777666550000002d00d20000000061171165000000000c6c1c66cc6100cc0cc676ccc10c000000001552221555512225510000000
0d611dd115dd611dd115dd611dd115d00000026556200000000076167600000000000cc00c6c1c10000010c66c10000000000015222111222211122251000000
0d61166115dd61166115dd61166115d00006d265562d60000000011110000000000000000cc10c00000000c6c100000000000152211eeeeeeeeee11225100000
0026661662002666166200266616620000d4528118254d0000d7666666566000000000000c1000000000001cc0000000000015211eee242ee242eee112510000
00d16d6d1d00d16d6d1d00d16d6d1d000644227447224460056615777552452000000000010000000000000cc000000000001211e442444ee444244e11210000
00002ddd0000002ddd0000002ddd00000d4422f11f2244d00650011d11245d42000000000000000000000000c00000000001111e244e444ee444e442e1111000
001111111100111111110011111111000442222552222440060006777625d652000000000000000000000000000000000001551e5555555555555555e1551000
033bbb333333bb3033bbb333333bb300042020d00d0202406500011d11245542000000011100000000000055550000000001521ed51211111111215de1251000
333333333b33333333333333b333333002002000000200206d000656600244200000011dd510000000005552055500000001221e2221555555551222e1221000
0b333033333b33330333333333b0333002000000000000200000660050000000000052255125100000515555555515000001221e44415eeeeee51444e1221000
0333301111033b33033330331300330000000000000000000000600066000000000122122112500000511d111d11d5000001111e2441524ff4251442e1111000
03330011130333300333003333003300000000000000000000076500067600000012112212111500052215eee5e152500001551e244154ff5ff51442e1551000
03b3001110033300033300333000000000000000000000000000000006600000001112221222120005e495e115e25e500001521e44415f1f5f151444e1251000
033000110003330001100033000000000000000000000000000000066760000000515555555515100549a511151252500001221e424154ff5ff51424e1221000
0b000011000b3000011000330000000000000333330000000000006766c600000051111111111210559a751115125e550001221e4241544f54451424e1221000
0000000000033000010000300000000000003bbbbb3000000000066c111c6000002d11111111d210554aa511151252550001111e2441555555551442e1111000
000000111111111111111111111100000b03bbbbbbb300b0060006c11111c006001e41111114e110555dd51115125e550001551e2441111111111442e1551000
000011dddddddddddddddddddd22110003bbb33bbb33bb3067606c1811181c670051e411114e121050442511151252050001521e444e244ee442e1d1e1251000
0011dddd66dddddddddd665555222210003b31133313b3000760cc1111111c6000211e4114e1121022555555555555220001221e244e424ee444e5a5e1221000
01dd6666dddddddddd6666555522221000033aa3baa330000066c1111111cc60001111e44e111110222e4deeede2de220001221e244e444ee444e9e9e1221000
01dd5522555555dddd55225555222210005d733bb3374000000c00c111cc10c0005111144111151002ee25ddd5225e200001111e244e444ee444e191e1111000
0111222211111d6666d122221122111005d54b7117b44400000006cccc1110000021114ee411121002e2552225555e200001551e5555555555555555e1551000
015522555555d666ddd25522552211100bb3443333443b3000000c11cc11c000002114e11e41121000255555555552000001521ed52222222222225de1251000
015522555555d11d11d2552255221110033b022a9220bb0000006c111cc11c0000514e1111e4151000211511151152000001221e1111111111111111e1221000
015522555555d11611d25522552211100003444224433000000c011c11cc1c60005de111111ed21001555dddddd555100001221e242e442ee244e242e1221000
01552255555556d1d6d5552255221110000033000033000000c011c1100cc0c0002e11111111e21001111111111111100001111e242e422ee224e242e1111000
01555555555551dddd155555112211100000bb0000bb00000006cc0106c00c00005555555555551000000012220000000001521e222e222ee222e222e1251000
011111111111111111111111111111100003330000333000006c0006006c0000001111111111111000000000000000000001111eeeeeeeeeeeeeeeeee1111000
00000044400000000000000000000000000010000100000000000000000000000010000000000100000000000900000000000000000000000000000000000000
0000044444000000111111111111111101111000000111102ee222ee222222ee0110000000000110000000009900000000000040000000000000000000000000
000044ffff40000011111111111111113110111111001133eeeeeee0eeeeeee01110000000000011000000049900000000000094000000000000000000000000
00004f0ff040000011111111111111111111111111111111eeeeeee0eeeeeee0110000000000001100000009a940000000000099409000000000000000000000
000004ffff00006010011111111111003111110111111113eeeeeee0eeeeeee0100000000000000100000409aa9000000000009a9494000000000d0000d00000
000003444300006000111111111111103311110111111133000000000000000010000000000000010000099a7a904000000009aa99a40000006d02d00d20d600
000033333330066001111111111111101111110011111111eee0eeeeeee0eeee0000000000000000000049aa7aa94000000049a7a7a940000d445265562544d0
005553333333066001111111111111110111110011111110eee0eeeeeee0eeee0000000000000000000049a777a94000000049a777a94000d44522655622544d
05665533335f066001111111111111100011110000111000eee0eeeeeee0eeee00000000000000000000049aaa9400000000049aaa9400004442228118222444
0566553333506660001111111111110011111001111111110000000000000000000000000000000000001d49994d100000001d49994d10002402227447222042
005553444430090011111111111111113111111111111113eeeeeee0eeeeeee000000000000000000000155ddd5510000000155ddd551000200202f11f202002
000003433300090011111111111111113311111111111113eeeeeee0eeeeeee00000000000000000000001e555e10000000001e555e100000020002552000200
000003303300000021111111111111121331111110011331eeeeeee0eeeeeee0100000000000000100000014241000000000001424100000000000d00d000000
00000440440000002222111111112222011311001111331100000000000000001000000000000001000000154510000000000015451000000000000000000000
00004400444000000000000000000000001111000011110022222222ee222222110000000000001100000001e100000000000001e10000000000000000000000
00000000000000001111111111111111000010000001000000000000000000000110000000000110000000001000000000000000100000000000000000000000
00000000000000000000000000000000000001111000000000011100001110000000000000000000000000000000000000000000000000000000000000000000
1111111111111111111111111111111113011133113333111111101111333311eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee10001100111000001000110000000001
11222221111122222222222211111221333333333333331333333113333333332222222e2222222e2222222e2222222e11001101111100011101111110011001
22222222221222222222222222222122333331333133111333113333333331334244244e4444244e4244442e4444444e11101111111110111101111110111011
5555222222155555552552222255215533333301331011331113113333113333eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee11100111111110111100111110001111
11111111111111111111111111211111331131113310221122211133130113330222200002222000022220000222200011101111111110111110111111011111
2111555252122211155522221115522213113300330221122223121303113311e2442eeee2442eeee2442eeee2442eee11011111112211111110111111015111
2212222221222221222222222122222213011300300111111111111301003311e4442eeee4442eeee4442eeee4442eee11011211112211111110111111015111
221222221e2222212222222221222222111113103111111111111113101130112222222e222222222222222e2222222211012211112110111110111111012111
2212222122122221222222222122222252553312321115555255553311133555eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee10112211112110111110111111012111
2e1222222212222122222222212222e222221312122122222222222131213222444444444442444e444424444444244e10115211112110111210111111012211
22122222222222212222222221e22e2222222302121122222222222032212222e2222242e2222222e4222222e222222e11125111111110011210111111012211
211112222222221112222222111222222222332221e122222222222232212222eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee10122111111121001110131111012211
11111111111111111111111111111111222213221221222222222223322122224422e22e4442e2444442e2442442e25510c22111111121100110131111012211
52555552221115555255551152111555222223221e21222222222222122122224422e22e2222e4442442e4444444e444110c2211111112130110131110111221
22222222222122222222222122212222222221222121222222222222222122222222e222e22ee2222222e2222242e422110c2211111112130111131110111221
2222222222212222222222221221222222222222221112222222222222111222eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee1110c221111111130111131101111211
2222222222e1122222222221e221222211111111111111111111111111111311e244444ee2442442e2444442ee5544221110c221111111100111111011121111
2222222222212222222222212221222211132333333331113233331113313333e444244ee4444444e44424422e24442211101221111111001111111011521111
2222222222212222222222122221112221222222222222122222222122113312e2222222e2222242e2222222e4e2222211101221111110011111111015221111
2221e52222111222222222222211122221222222222222122222222122221322eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee11110122111110111111111012211111
11111111111111112111111111111111212222222222221222222221222213224442e2554422e2444442e2444e42e24411110122111110111111111012211111
11155525522111555255552211155522212233222222221222211221221223212442e4444422e2224222e4442e22e44411110122111110111111111012111111
21222222222212222222222221222222312223222222321222133221222322332222e4222222e222222ee222e222e22211110011111110111111011112111111
212222222222122222e22ee22122222233221222222332122333322122233333eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee11110111111111111111011011111111
21222222222212222222222221222222333133121333233111333311313331332222222222222222222222222222222211000111111110111111111001111111
212222e1122212222222222221222222133333333333133333311133333333314d4444424444224e444444242444444e11031111112210111111111001111111
1111111111111111111111111111111133311333111333331333333311333333eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee11031111001100110111110000110111
55525555222222125555555522225522111111111113311111111111111111112222222e2222222e2222222e2222222e10001100000000000001100000000001
22222222222222122222222222222222333111133333311111133311113333332242222e2222222e2224222e2222222e55522112212212255522122222222225
1111111111111111111111111111111111111111111111111111111111111111eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee22222222222221222222222222222222
00000000000000000000000000000000000011111111100001111110000000000000000000000000000000000000000000000000000000000000000000000000
__label__
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000077777700007777000077007777777700007777770000777777007777777700777777777700777777777700777777770000000000000000
00000000000000000077777700007777000077007777777700007777770000777777007777777700777777777700777777777700777777770000000000000000
00000000000000007766000077007766000077007766000077007766000000007777007766007700770077007700770077007700776600770000000000000000
00000000000000007766000077007766000077007766000077007766000000007777007766007700770077007700770077007700776600770000000000000000
000000000000000066mm0000660066mm0000660066mm0000660066mm0000000066660066mm00000000666600000000666600000066mm00000000000000000000
000000044400000066mm0000660066mm0000660066mm0000660066mm0000000066660066mm00000000666600000000666600000066mm00000000004440000000
000000449440000066mm0000660066mm0000660066mm6666000066mm0000000066660066mm66000000666600000000666600000066mm66000000044944000000
00004449a944400066mm0000660066mm0000660066mm6666000066mm0000000066660066mm66000000666600000000666600000066mm66000004449a94440000
0000004494400000mm550000mm00mm550000mm00mm550000mm00mm5500000000mmmm00mm5500000000mmmm00000000mmmm000000mm5500000000044944000000
0000000444000000mm550000mm00mm550000mm00mm550000mm00mm5500000000mmmm00mm5500000000mmmm00000000mmmm000000mm5500000000004440000000
0000000000000000mm550000mm00mm550000mm00mm550000mm00mm5500000000mmmm00mm5500000000mmmm00000000mmmm000000mm5500000000000000000000
0000000000000000mm550000mm00mm550000mm00mm550000mm00mm5500000000mmmm00mm5500000000mmmm00000000mmmm000000mm5500000000000000000000
0000000000000000mm440000mm00mm440000mm00mm440000mm00mm4400mm0000mmmm00mm4400mm0000mmmm00000000mmmm000000mm4400mm0000000000000000
0000000000000000mm440000mm00mm440000mm00mm440000mm00mm4400mm0000mmmm00mm4400mm0000mmmm00000000mmmm000000mm4400mm0000000000000000
00000000000000000099999900000099999900009944999900009944999900994499009944999900009999990000009999990000994499990000000000000000
00000000000000000099999900000099999900009944999900009944999900994499009944999900009999990000009999990000994499990000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000000000000005000h050000000000000000000000000000000000000000000000000000000000000000000000000000000000000050h000500000000000000
0000000llllllh0500050000000000000000000000000000000000000000000000000000000000000000000000000000000000000000500050hllllll0000000
000000000000hh05000l0000000000000000000000000000000000000000055mm5500000000000000000000000000000000000000000l00050hh000000000000
000000000000hh05000l00000000000000000000000000000000000lllll05666650lllll00000000000000000000000000000000000l00050hh000000000000
000000000000h050000500000000000000000000000000000000llll0000055mm5500000llll000000000000000000000000000000005000050h000000000000
000000000000h0lhhhh0500hhhhhhhhhhhh00hhhhhhhhh0000lll00000550l5555l05500000lll0000hhhhhhhhh00hhhhhhhhhhhh0050hhhhl0h000000000000
000000000000h0lhhhh050hhhhh0hhhhhhh0hhhhhhhhh000lll0005550lll0llll0lll0555000lll000hhhhhhhh00hhhhh0hhhhhhh050hhhhl0h000000000000
000000000000h050hhh050hhhhhhhhhh0hh0hhhhhhh000lll005505555lll05ll50lll555505500lll000hhhhhhh0hhhhhhhhhhhhh050hhh050h000000000000
00000hhhhhhhhh05hh0500hhhhhhhhhhhhh0hhhhhh000ll0005ll55555lll0l55l0lll55555ll5000ll000h0hhhh0hhhhhhhhhhhhh0050hh50hhhhhhhhh00000
00000hhhhhhhhh05hhhlh0hhhhhhhhhhhhh0hhhhh000ll0055llll05550ll50ll05ll05550llll5500ll000hhhhh0hhhhhhhhhhhhh0hlhhh50hhhhhhhhh00000
00000hhhhhhhhh05hhhlh0hhh0hhhhhhhhh00hhh00ll0055550lll555h0hhh0000hhh0h555lll0555500ll00hhhh0hhhhhhhhhhhhh0hlhhh50hhhhhhhhh00000
00000000000000500005000000000000000000000ll00505555lllhhhh000000000000hhhhlll55550500ll00000000000000000000050000500000000000000
00000hhlllllllllh5h055hhh5hh00555h555500ll005l505555hhh0000llllllllll0000hhh555505l500ll005h5555h500hh5555550h55lllllllllhh00000
00000hhhhhhhhhlhhhh05hhhhhhh0hhhhh0hh00ll005lll5555h0000lllhhhhhhhhhhlll0000h5555lll500ll00hhhhhhhh0hhhhhhh50hhhhlhhhhhhhhh00000
00000hhhhhhhl050hhh05hhgghhh0hhhhhhhh00l00m0llhlhhh00lllhhhhhhhhhhhhhhhhlll00hhmllll0h00l00hhhhhhhh0hhhhhhh50hhh050lhhhhhhh00000
00000hhhhhhhlh05hh050hllllll0llhhhhh00ll0m440lllh000l0hhhhhhhh0hh0hhhhhhhh0l000hlll044h0ll00hhhhhlg0llllllh050hh50hlhhhhhhh00000
00000hhhhhhhlh05hhhlllllllll0llllhh00ll0mh44l0lhh00lhhhhhhhhhh0hh0hhhhhhhhhhl00hhl0l444m0ll00hhllll0lllllllllhhh50hlhhhhhhh00000
00000hhhhhhhlh05hhhlllllllllglllllh00l0mm44lllh00llhhh0hh0hhhsssssshhh0hh0hhhll00hlll44mm0l00hlllllglllllllllhhh50hlhhhhhhh00000
00000hhhhhhhl05000000ggggggggggg0000l00m4m0llhh0lhhhhhhhhsss00000000ssshhhhhhhhl0hhll0m4m00l0000ggggggggggg00000050lhhhhhhh00000
00000hhhhhhhlhll444llgg4l444l444l00ll0m444l0hh0lhhhh0hhss00000000000000sshh0hhhhl0hh0l444m0ll0044444l4444gglg444llhlhhhhhhh00000
00000hhhhhhhlhllhllllglllll9lllll00400m44llhh0llhhhhh0s00000h5hhhh5h00000s0hhhhhll0hhll44m00400llllllll9llgllllhllhlhhhhhhh00000
00000hhhhhhhl050lllllgl4449944lll0440mmhlllh000hhhhhhs0050hhh5hhhh5hhhh500shhhhhh000hlll0mm0440lll4444994lglllll050lhhhhhhh00000
0000000000000h05gllllg444499444l00400m44h0hh05hhhhhhs00hhhhhhhhhhhhhhhhhh00shhhhhh50hh0m44m00400l444449944gllllg50h0000000000000
00000hhllllllh05lllllg4449a944440040mh4lllh05hhhhhhs000h5jj0h0000h000jh5h000shhhhhh50hlll44m0400444449a94gglllll50hllllllhh00000
00000hhhhhhhlh05glll4g4449a944440440044llhh05hhhhh000hhh5000h000000000h5hhhh00hhhhh50hhll4400440444449a944g4llll50hlhhhhhhh00000
00000hhhhhhhl050ggggggg4g9aa9gg0040m4mm0lh05hhh0hs000hhh00000000000000h0jhhh00sh0hhh50hl0mm4m0400gg4g9aa9ggggggg050lhhhhhhh00000
00000hhhhhhhlhllll4999999a7a9g94040m44llhh05hhhhhs05hhj000000000000000000jhh50shhhhh50hhll44m04004g99a7a99449444llhlhhhhhhh00000
00000hhhhhhhlhllllll4449aa7aa994440m44llh005hhhhs0hhhj00008800000088000000jhh00shhhh500hll44m0440449aa7aa994llllllhlhhhhhhh00000
00000hhhhhhhl050llll4449a777a994440044llh05hhhh0s00hjj0000090000h090000000jjh00s0hhhh50hll4400440449a777a994llll050lhhhhhhh00000
00000hhhhhhhlh05llll4g449aaa94404004hmm0005hhhhs00hhj0000h0000hh000h0000000jhh00shhhh5000mm4400400449aaa9444lllg50hlhhhhhhh00000
00000hhhhhhhlh05llll44hm49994mmh40m44llhh05hh0hs00hhjh0000h00000000h000000hjhh00sh0hh50hhll44m0400hm49994mmhllll50hlhhhhhhh00000
00000hhhhhhhlh05llll44h55mmm555h40m44llh005hhhhs00hjh00h00h0000h000h00h00000jh00shhhh500hll44m0400h55mmm555hglll50hlhhhhhhh00000
00000hhhhhhhl0500gggggghg555ghh040004llh05hhhhhs00hj00h0hh0000hh000000h00000jh00shhhhh50hll4000400ghg555ghhgggg0050lhhhhhhh00000
00000000000000l04l4glgghg555ghh0mmmmmmmmm5hhhhh000hjhh00000000hhhhhh000h00hhjh000hhhhh5mmmmmmmmm009hg555ghhll4l40l00000000000000
00000hhllllllllllllllg44h4l4h4055555555555hh00000hhjh0hhhh0000000hh0000h0000jhh00000hh55555555555044h4l4h4gllllllllllllllhh00000
00000hhhhhhhl050lllllgl4h545h40lllllllllllhhhhhs0hhj000hsjjssssssssssjjsh0hhjhh0shhhhhlllllllllll044h545hlglllll050lhhhhhhh00000
00000hhhhhhhlh05hllllglglhghll000000000000hh00000hhj0hhhs00000000000000shhh0jhh00000hh000000000000lllhghllgllllh50hlhhhhhhh00000
00000hhhhhhhlh05hllllgllglhlll0040m44llh05hhhhhs0hhjhhhsjjs00666m00sssjjshhhjhh0shhhhh50hll44m0400llllhlllgllllh50hlhhhhhhh00000
00000hhhhhhhlh05hhlllglgllllll00l0m44llh05hhhhhs0hhjhhshhh0mlhhhhl50hhhhhshhjhh0shhhhh50hll44m0l00llllllllglllgh50hlhhhhhhh00000
00000hhhhhhhl050000000gggggggg00l0m44llh05hhhhhs0hhjhs000005hhhhhhl0000000shjhh0shhhhh50hll44m0l00gggggggg000000050lhhhhhhh00000
00000hhhhhhhlhll5h544l4444ll0000l05llhlh0lhhhhhs0hhhsjjhss0lhh0000h0sssssjjshhh0shhhhhl0hllll50l0000ll444l44h5h5llhlhhhhhhh00000
00000hhhhhhhlhllhhhhhhllllll0l00l00h000000hh00000hhshhhhhh0l000000h0hhhhhhhhshh00000hh000000h00l00l0llllllhhhhhhllhlhhhhhhh00000
00000hhhhhhhh050hhhhhhhhhhhh0h00l055555h0lhh00000hshhhhhhh04hh0000h0hhhhhhhhhsh00000hhl0h555550l00h0hhhhhhhhhhhh050hhhhhhhh00000
00000hhhhhhhhh05hhhhhhhhhhhh0h00l055555h0lhhhhhshs00000000494l000h4l0000000000shshhhhhl0h555550l00h0hhhhhhhhhhhh50hhhhhhhhh00000
0000000000000h05hhhhhhhhhhhh0h00l055555h0lhhhhhhsjjsssss09444844444l00sssshssjjshhhhhhl0h555550l00h0hhhhhhhhhhhh50h0000000000000
00000hhlllllllllhhhhhhhhhhhh0h00l05555hh0lhhhhhs000000005448lllll4444l0000000000shhhhhl0h555550l00h0hhhhh0hhhhhhlllllllllhh00000
00000hhhhhhhhh0h0000000000000000l055555h0lhhhhs000000000h04lhhhhhll88444000000000shhhhl0h555550l0000000000000000h0hhhhhhhhh00000
00000hhhhhhhhh0hl5hhh0055h555500l0555h5h0lhhhs0000000000404lhhhlhhlll4844000000000shhhl0h555550l00555555500hh55lh0hhhhhhhhh00000
llllllllllllllllhhhhh0hhhhhhhh00l000000000hhs00000000000l04lhhhllhhllll444000000000shh000000000l00hhhhhhhh0hhhhhllllllllllllllll
000000000000hhhhhhhhh0hhhhhhhh055555555555lsjjhhhhhhhh05h04lhhlllhhllll444440hhhhhjjsl555555555550hhhhhhhh0hhhhhhhhh000000000000
000000000000hhhhhhhhh0hhhhhhhh0llllllllllll000000000000l004lhhlllhhhll444444l00000000llllllllllll0hhhhhhhh0hhhhhhhhh000000000000
000000000000hhhh000000000000000hhhhhhhhhhl0000000000000h044lhhllllhhll4llll44400000000lhhhhhhhhhh000000000000000hhhh000000000000
000000000000hhhh004400444444040hhhhhhhhhl00000000000000404llhhlllllll444llllll000000000lhhhhhhhhh040404444444404hhhh000000000000
000000000000hhhhhhhhhhhhhh0hhhhhh0hhhhhl000000000000000004llhllllll444l00000ll0000000000lhh0hhhhhhhhhhhhhhhhhhhhhhhh000000000000
0000000000000000hhhhhhh0hhhh0hhhhhhhhhl0000000000000000044lllll44444ll00000000000000000lllhhh0hhhh0000hhhhhhhhhh0000000000000000
0000000000000000000000000000000000000ljjjhhhh0hhhhhhhhh04ll4l444ll00ll0hhhhhhhhhhhhhhhhjjjl0000000000000000000000000000000000000
000000000000000040000444040400llll44l00000000000000000004l4400000h000h000000000000llll00000l4400444400004l4llll40000llll00000000
0000000hhhhhh00hhhhhhhhhh0hhhhhhhhhl000000000000000000004000hh00000hh00000000000000000000000lhhhhhhh0hhhhhhhh0hhhhhhhhhhh0000000
0000000hh000hhhhhhhhhhhhhh00h0000hl000000000000000000000000lhh00000hh000000000000000000000000000000hhh00hhhhhhhhhhhhhhhhh0000000
000000llllllhhhh0hhhhhhhhhhhhhhhhl000000000000000000000000lhhh00000hhl000000000000000000000000lhhhhhhh0000hhhhhllllhhhhh00000000
000000000hhhhhhhhhhhhhhhhhhhhhhhhh00hh00hhhhhhhhhhhhhhhh000000000000000000hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh000hhhhhhhhhhhhh0000000
ll000ll000000000000000000000ll000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ll
000000l000000hhhhhll00hhhhh0000hhhhh000hh00hhhhhhh0h0h0hhh0hh00000hhhhh0hh0000h0hhhhhhhhhhhlllhhhhhhh0hh0hhh0hhhhhhh00000000ll00
00000000000000000000000000000000000000000000000000000000000000000000000000000000000l000000000000000000000000000000000000lll00000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000066606660666006606660000066606660666006600660660000006600606066000660666006606600000006606660666060606000000000000000
00000000000060000600606060000600000060606000606060006060606000006060606060606000600060606060000060006060606060606000000000000000
00000000000066000600660066600600666066606600660066606060606000006060606060606000660060606060000060006600666060606000000000000000
00000000000060000600606000600600000060006000606000606060606000006060606060606060600060606060000060006060606066606000000000000000
00000000000060006660606066000600000060006660606066006600606000006660066060606660666066006060000006606060606066606660000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000500000000000000000000000000000000000000000000000000000000000000000000500000000000000000000000000000
00000000000000000000000000005a55555555555555555555555555555555555555555555555555555555555555555555a50000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhaaahhhahahahhhhhhhhhaahhaaahhaahhaahaaahaahhaahhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhahhahhahahhhhhhhhhahahahhhahhhahhhahhhahahahahhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhahhhahhhahhhhhhhhhhahahaahhaaahahhhaahhahahahahhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhahhhhahhahahhhhhhhhhahahahhhhhahahhhahhhahahahahhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhaaahahhhahahhhhhhhhhaaahaaahaahhhaahaaahahahaaahhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
000000000000000000000000000005hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh500000000000000000000000000000
00000000000000000000000000005a55555555555555555555555555555555555555555555555555555555555555555555a50000000000000000000000000000
00000000000000000000000000000500000000000000000000000000000000000000000000000000000000000000000000500000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
__map__
0000000000000005000105000000000000000000000000000000000000000000000000000000000000000000000000000000000000501000500000000000000000000020222212500050000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005000521222202000000
00000000000011500020000000000000000000000000000000000000000050d55d0500000000000000000000000000000000000000000200051100000000000000000000000011500020000000000000000000000000000000000020222250666605222202000000000000000000000000000000000002000511000000000000
00000000000001050050000000000000000000000000000000002222000050d55d0500002222000000000000000000000000000000000500501000000000000000000000000001121101051011111111110110111111110000220200005520555502550000202200001111111101101111111111015010112110000000000000
0000000000000112110105111101111111011111111101002202005505220222222022505500202200101111110110111110111111501011211000000000000000000000000001051101051111111111100111111101002202500555552202255220225555500520220010111111101111111111115010115010000000000000
0000101111111150115000111111111111011111110020020025525555220252252022555525520020020001111110111111111111000511051111111101000000001011111111501121011111111111110111110100220055222250552052200225025505222255002200101111101111111111111012110511111111010000
0000101111111150112101110111111111011011002200555520225515101100001101515522025555002200111110111111111111101211051111111101000000000000000000050050000000000000000000002002505055252211110000000000001111225255050520020000000000000000000005005000000000000000
0000102122222222510155115111005515555500220025055555110100202222222202001011555550520022001555555100115555551055222222221201000000001011111111121101151111111011111001200250225255150000221211111111212200005155252205200210111111011111115110112111111111010000
0000101111110205110115e11e11101111110120000d2221110120221111111111111111220210d12222100002101111110111111151101150201111110100000000101111111250115010222222201211110022d0442022010002111111111001111111112000102202440122001111210e2222220105110521111111010000
00001011111112501121222222222022120120021d44021201201111111111100111111111110210212044d4200210212202222222221211052111111101000000001011111112501121222222222e22220120d04d242201201211100111c1cccc1c111001112102102242d40d02102222e22222222212110521111111010000
00001011111102050000e0eeeeeeeeee000002d0d420120112111111c1cc00000000cc1c111111211021024d0d200000eeeeeeeeee0e0000502011111101000000001011111112224424e24e424442440220024d44021120111110c10c000000000000c01c01111102112044d420024044444244e42e4e442221111111010000
00001011111112222122e222222222220240004d241201221111010c0000511111150000c010111122102142d400042022222222222e2212222111111101000000001011111102052222e242444444220244d01d221200101111c1000511511111151151001c111101002122d00d442022444444242e22225020111111010000
00000000000010502e22e244444444240004d0440111501111110c10111111111111111101c01111110511d0440d40004244444e442e22e2050100000000000000001021222212502222e2444444444400041d242201151111c10010350301001000305101001c111151102242d4400044444444e42e22220521222212010000
00001011111112502e22e44444444444400440241201151111001011050001000000005111110011115110214204400444444444444e222205211111110100000000101111110205eeeeeeeeeeeeee0e40d0d40d12501101c100101100000000000000011311001c10110521d04d0d04e0eeeeeeeeeeeeee5020111111010000
0000101111111222229499999944ee0940d0442211501111c150110300000000000000003011051c1111051122440d0440ee449499944944222111111101000000001011111112222222444444444e0e44d04422015011110c1131000088000000880000001301c01111051022440d4440e4e444444422222221111111010000
00001011111102052222444444444e0444004422011511010c1033000090000001090000003301c0101151102244004440e4444e44442222502011111101000000001011111112502222e44444444e000440d10d001511c1001103001000001100100000003011001c115100d04d044000e44444444422e20521111111010000
0000101111111250222244444e4e4e00044d2412011501c1001113000001000000100000003111001c1051102142d44000e4444444442222052111111101000000001011111112502222444444444e00044d2412001511c1003101100001001000100001000013001c1151002142d44000e4444444442e220521111111010000
0000101111110205e0eeeeeeeeeeee0004002412501111c1003100011100001100000001000013001c1111052142004000eeeeeeeeeeee0e5020111111010000000000000000000224e4e24e94999900dddddddd5d11110100311100000000111111001000111300101111d5dddddddd00999999e92e42422000000000000000
00001021222222222222e24444444450555555555511000010310111110000001001001000001301000011555555555505444444442e2222222222221201000000001011111102052222e2424444442022222222221111c1103100103cc3cccccccc3cc3011113011c11112222222222024444e4242e22225020111111010000
00001011111112502122e2e2222222000000000000110000103110110c000000000000c011011301000011000000000000222222222e2212052111111101000000001011111112502122e2222e222200044d2412501111c1103111c1330c60660dc0cc331c1113011c1111052142d44000222222222e22120521111111010000
00001011111112501122e2e222222200024d2412501111c11031111c11d0121121051111c11113011c1111052142d42000222222222e221e05211111110100000000101111110205000000eeeeeeee00024d2412501111c11031c1000050111111020000001c13011c1111052142d42000eeeeeeee0000005020111111010000
0000101111111222154524444422000002251212201111c110113c13cc2011000001cccc3cc311011c111102212252200000224424445151222111111101000000001011111112221111112222222000021000000011000010c11111112000000001111111111c01000011000000012000022222221111112221111111010000
000010111111010511111111111110000255551520110000101c111111401100000111111111c1010000110251555520000111111111111150101111110100000000101111111150111111111111100002555515201111c1c100000000942400102400000000001c1c1111025155552000011111111111110511111111010000
0000000000001050111111111111100002555515201111113cc3cccc90448444442400ccccc13cc31111110251555520000111111111111105010000000000000000102122222222111111111111100002555511201111c1000000004584222242442400000000001c1111025155552000011111011111112222222212010000
00001011111111100000000000000000025555152011110c00000000012411112182484400000000c0111102515555200000000000000000011111111101000000001011111111105211015015555500025515152011c10000000000042411211122424804000000001c11025155552000555555051051250111111111010000
222222222222222211110111111111000200000000110c000000000002241121122122424400000000c011000000002000111111111011112222222222222222000000000000111111110111111111505555555555c233111111115001241122122122424444101111332c555555555505111111111011111111000000000000
0000000000001111111101111111112022222222220200000000002000241122121122444444020000002022222222220211111111101111111100000000000000000000000011110000000000000010111111112100000000000010402411222211222422424400000000121111111101000000000000001111000000000000
0000000000001111004400444444401011111111020000000000004040221122222242442222220000000020111111110104044444444440111100000000000000000000000011111111111111101111011111210000000000000000402221222242440200002200000000001201111111111111111111111111000000000000
0000000000000000111111011111101111111102000000000000000044222242444422000000000000000020221101111100001111111111000000000000000000000000000000000000000000000000000020331311011111111101244242442200221011111111111111313302000000000000000000000000000000000000
0000000000000000040040444040002222440200000000000000000024440000100010000000000000222200002044004444000024242242000022220000000000000010111101101111111101111111112100000000000000000000040011000010010000000000000000000000121111111011111101111111111101000000
0000001001001111111111111100010010020000000000000000000000201100001001000000000000000000000000000010110011111111111111110100000000000022222211111011111111111111210000000000000000000000001211000010210000000000000000000000001211111100001111212212111100000000
0000000010111111111111111111111111001100111111111111111100000000000000000011111111111111111111111111111101001111111111110100000022002002000000000000000000002200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000022
0000000200001011112200111101001011110010011011111110101011100100001111011100000111111111112122111111011110111011111100000000220000000000000000000000000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000022020000
__sfx__
000180000eb740eb7415f17204323eb450ef25337320353233f2515f17274343b441084401347207553118073b3420e1253c40128f1511b260c0622183716f1525b5700440210713ef470c02024f050eb740eb74
00020000072500525003250012500025000250001250032500525007250000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000180003fa342171003c0606b34243610d1751353318401230220dc673d730180623a4332a0510b050144612444226051088773bb172cb67144511506034b2506b253772115c3714f143fe1411b2624f0503f73
0001800003b44277600dc3608b0406b261a0340615124b3400b342131002c0606b0406f552ef662db761bf642173020032260020e4201d0530410435052270422843226032234510fc7732b67144122302135f25
0001800033e3224a422ce422ce74060322f0630151328012184700a0400b0011942228071154512003110421174010d0600a43005430150121e461230610d4200086738f57050403eb3731f060ab5420b2612f04
00018000247003af161cf660545037f6513f6528b46337011a4203f321200310e42117001080200542000c4737f573bb3734b273a3300e46007c773bb770e452045640e50511505101622db5404b432be2225a53
0001800001b540eb640af6416b46397000201002010014000705008430090400501002430110511f4222d4032e4522a442254021c0311805113460130511e0322b04223402224121c00013f132aa622ea622ca23
0001800001b5333e2225a4224e031c3301342038b4703031294031e000387001405315144274700a01117461340342f0400103129432174500501002450184310c4103ef4730b462f3100682725b5631b6622f15
000100001ac400dc500ac5109c4108c3108c3107c2107c2107c1106c1106c1106c150000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0001000016d4009d5006d5105d4104d3104d3103d2103d2103d1102d1102d1102d150000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0001000020e4013e5010e510fe410ee310ee310de210de210de110ce110ce110ce150000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0001000018f400bf5008f5107f4106f3106f3105f2105f2105f1104f1104f1104f150000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00010000226202a63134641228500c851078410983005821048150000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00010000238102b8213083131831318202f8212c821278211d81134630128500d8310c82500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0001000035b3027b203ab302bb2032b252a640246501b6601e650156601265017650126400c640136300d630096300f6200a620076200d6100661000000000000000000000000000000000000000000000000000
000100000000000000000000000000000000000000000000000000000034a403163027a4027a3027a2027a150000000000000002da302da202ca212ca102ca150000000000000000000000000000000000000000
000500000000000000000000000000000182701a2701c2701f2702227025270282702a2702c27000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
