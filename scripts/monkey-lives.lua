-- Test fixture appended by monkey-lives.py. No changes to the shipping cart.
-- A tape byte holds a six-button mask and two bits for extra held frames.
local left,right,up,down,z,xmenu=1,2,4,8,16,32
local held,pressed=0,0
btn=function(n) return held&(1<<n)!=0 end
btnp=function(n) return pressed&(1<<n)!=0 end

-- Keep a relative map from the entrance. The outer rays show openings
-- and doors beside us. Look straight ahead only as far as the first foe or wall.
local delta={-32,1,32,-1}
local shopping=policy=="shopper" or policy=="veteran"
local known,visited,here,level,shop,exitpos
local function observe()
 if level!=floor_n then
  level,known,visited,here,shop,exitpos=floor_n,{},{},0,nil,nil
 end
 visited[here]=true
 local door
 local looking=shopping and not shop
 for side=-1,1 do
  local x,y=front(side==0 and 1 or 0,side)
  known[here+delta[(dir-1+side)%4+1]]=open_cell(x,y)
  if looking and side!=0 and prisoner_at(x,y) then
   door=side<0 and left or right
  end
 end
 local enemy
 for d=1,4 do
  local x,y=front(d)
  if not open_cell(x,y) then
   if looking and prisoner_at(x,y) then door=up end
   break
  end
  if monster_at(x,y) then enemy=d break end
 end
 if enemy==1 then return enemy end
 local x,y=front(1)
 local grate=cell(x,y)==tiles.grate
 if grate and policy=="veteran" and floor_n<=3 then
  exitpos=here+delta[dir]
  grate=false
 end
 local item=item_at(x,y)
 local pickup=item and (item.t!=7 or not visited[here+delta[dir]])
 return enemy,grate,pickup,door
end

-- Use visited paths to return to a shop. Otherwise seek the nearest unvisited
-- square. A turn changes the view, so plan again before stepping.
local function explore(target)
 local queue,first={here},{[here]=0}
 local fallback=right
 local i=1
 while queue[i] do
  local pos=queue[i]
  i+=1
  for offset in all({0,1,3,2}) do
   local next=pos+delta[(dir-1+offset)%4+1]
   if known[next] and not first[next] and (not target or visited[next]) then
    local turn=pos==here and offset or first[pos]
    first[next]=turn
    if next==target or not visited[next] then
     local step=turn==0 and up or turn==3 and left or right
     if next!=exitpos then return step end
     -- Save the shortest route to the grate until no other opening remains.
     fallback=step
    else
     add(queue,next)
    end
   end
  end
 end
 return fallback
end

local throwing=false
local function menu()
 local entry=action_list[action_index].n
 if shopping and action_lock and action_lock.trader then
  -- Learn the offer only after opening the menu. This policy never throws potions.
  shop={pos=here,facing=dir}
  if entry=="leave" or entry=="buy potion" then return xmenu end
  if gold>=action_lock.price then return z end
  shop.price=action_lock.price
  return xmenu
 end
 if entry=="listen" then return throwing and up or down end
 if entry=="eat" or entry=="potion" or entry=="break the lock" then return z end
 if entry=="use a key" then
  if action_lock.grate then return keys>0 and z or down end
  local spend_last=policy=="greedy" or shopping
  return (keys>1 or keys==1 and spend_last) and z or xmenu
 end
 return xmenu
end

local hurt=false
local function choose()
 if state=="actions" then return menu() end
 local enemy,grate,pickup,door=observe()
 -- Decide before opening the menu. Navigation itself clears the hit cue.
 throwing=policy=="early" and hurt and hp<=maxhp*.7 and pots>0
 if throwing then return xmenu end
 -- Bump to attack in melee. Z can waste a blade notch here.
 if enemy==1 then return up end
 if door then return door end
 if shop and shop.price and gold>=shop.price then
  if here!=shop.pos then return explore(shop.pos) end
  if dir==shop.facing then return up end
  return (shop.facing-dir)%4==3 and left or right
 end
 if grate or pickup then return up end
 if policy!="curious" then
  if food>0 and hp<=maxhp*.7 and not hurt and not enemy then return xmenu end
  if hurt and not enemy then return right end
 end
 return explore()
end

-- Count actual lock actions, including attempts that end in death.
local unlock,force=use_lock_key,break_lock
use_lock_key=function()
 if keys>0 then
  printh(action_lock.grate and "lock grate_key" or "lock chest_key")
  if not action_lock.grate and keys==1 then printh("lock last_key_chest") end
 end
 unlock()
end
break_lock=function()
 printh(action_lock.grate and "lock grate_break" or "lock chest_break")
 force()
end

-- Record the lethal attacker and wear before the HUD groups multiple hits.
local original_say,hit=say,take_hit
local killer,wear,broken="-",0,0
say=function(t,response)
 -- A chest can replace a notch on the very turn the lock breaks it.
 if sub(t,-8)=="notch -1" then broken+=1 end
 original_say(t,response)
end
take_hit=function(m)
 local before=def
 local damage,text=hit(m)
 if hp<=0 and killer=="-" then killer=mon_db[m.t].n end
 wear+=before-def
 return damage,text
end

-- Observe real menu visits even during tape replay. Each new floor creates a new trader.
local seen
local function play(code,index)
 local old_turns,old_hp,wallet=turns,hp,gold
 printh("input "..code)
 held=code&63
 pressed=held
 _update60()
 local after_press=turns
 -- Track successful steps by the visible movement cue.
 if here and motion_y==2 and motion_t==6 then
  here+=delta[dir]
 end
 pressed=0
 for i=1,flr(code/64) do _update60() end
 held=0
 _update60()
 if action_lock and action_lock.trader then
  local trade
  if state=="actions" and action_lock!=seen then
   seen=action_lock
   trade="offer"
  elseif gold<wallet then
   assert(action_lock.sold and wallet-gold==action_lock.price and turns==old_turns+1,"trade cost")
   trade="buy"
  end
  if trade then
   printh("trade "..trade.." "..index.." "..floor_n.." "..wallet.." "..action_lock.price.." "..action_lock.name)
  end
 end
 hurt=hp<old_hp
 assert(turns==after_press and turns>=old_turns and turns<=old_turns+1,"extra turn")
 assert(open_cell(px,py),"closed tile")
 assert(hp>=0 and hp<=maxhp and (state=="dead")==(hp==0),"health")
 assert(pots>=0 and food>=0 and gold>=0 and keys>=0 and notches>=0 and def>=0,"inventory")
 assert(state!="actions" or action_list[action_index],"menu cursor")
 local cursor=state=="actions" and action_index or 0
 printh("event "..state.." "..floor_n.." "..turns.." "..px.." "..py.." "..dir..
  " "..hp.." "..lvl.." "..xp.." "..pots.." "..keys.." "..gold.." "..food..
  " "..def.." "..notches.." "..#mons.." "..#items.." "..cursor.." "..wear..
  " "..broken.." "..killer.." "..msg.."|"..(reply or ""))
end

_init()
srand(game_seed)
-- Start from the title via the same button path as all later decisions.
play(z,0)
for i=1,limit do
 local code
 if tape then code=tonum("0x"..sub(tape,i*2-1,i*2))
 else code=choose() end
 play(code,i)
 if state=="dead" then break end
end
printh("MONKEY COMPLETE")
_init=nil _draw=nil _update60=nil
