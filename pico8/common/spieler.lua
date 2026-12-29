-- spieler / story is compiled data
-- the cart supplies backdrop() and its sprite sheet

function enter_room(name)
 s.room=name
 s.scene=story.rooms[name]
 s.stage={}
 s.timers={}
 s.target=nil
 s.verb=1
 s.item=nil
 for p in all(s.scene.places) do
  s.stage[p[1]]={x=p[2],y=p[3],hidden=p[4]==1}
 end
 for t in all(s.scene.timers) do
  add(s.timers,{period=t[1],left=t[1],pc=t[2]})
 end
 s.task=s.scene.enter and {pc=s.scene.enter,entering=true}
end

function visible(name)
 return not s.stage[name].hidden and not s.taken[name]
end

function condition(test)
 local k,n=test[1],test[2]
 if k=="flag" then return s.flags[n] end
 if k=="has" then return s.bag[n] end
 return s.frame[n]==test[3]
end

-- at most one suspended handler, events cannot interrupt other events
function dispatch()
 local t=s.task
 if t and (t.event or t.entering or t.dest or t.pages or t.move or t.waiting) then return end
 for timer in all(s.timers) do
  if timer.due then
   timer.due=false
   s.saved=t
   s.task={pc=timer.pc,event=timer}
   return
  end
 end
end

function execute()
 while s.task do
  local t=s.task
  if t.options or t.pages or t.waiting or t.move then return end
  local ins=story.code[t.pc]
  local op,a,b,c,d=ins[1],ins[2],ins[3],ins[4],ins[5]
  local p=s.stage[a]
  t.pc+=1
  if op=="stop" then
   if t.dest then
    enter_room(t.dest)
   else
    s.task=s.saved
    s.saved=nil
    dispatch()
   end
  elseif op=="go" then
   if s.scene.leave then
    t.dest=a
    t.pc=s.scene.leave
   else
    enter_room(a)
   end
  elseif op=="jump" then
   t.pc=a
  elseif op=="if" or op=="unless" then
   if (not condition(a))==(op=="if") then t.pc=b end
  elseif op=="set" or op=="clear" then
   s.flags[a]=op=="set"
  elseif op=="give" then
   s.bag[a]=true
   s.taken[a]=true
  elseif op=="remove" then
   s.bag[a]=nil
  elseif op=="show" then
   s.frame[a]=b
   p.hidden=false
   p.anim=nil
   if c then p.x=c p.y=d end
  elseif op=="hide" then
   p.hidden=true
   p.anim=nil
  elseif op=="play" then
   p.anim=story.entities[a].animations[b]
   p.age=0
   p.index=1
  elseif op=="wait" then
   if p.anim then t.waiting=p end
  elseif op=="move" then
   t.move={p=p,x=p.x,y=p.y,tx=b,ty=c,total=d,age=0}
  elseif op=="say" then
   t.speaker=a
   t.pages=b
   t.page=1
  elseif op=="choose" then
   t.options=a
   t.cursor=1
  end
 end
end

function tick_world()
 local t=s.task
 for _,obj in pairs(s.stage) do
  if obj.anim then
   obj.age+=1
   if obj.age>=obj.anim[1] then
    obj.age=0
    obj.index+=1
    if obj.index>#obj.anim[2] then obj.anim=nil end
   end
  end
 end
 if t and t.entering then return end
 for timer in all(s.timers) do
  timer.left-=1
  if timer.left==0 then
   timer.left=timer.period
   if not t or t.event!=timer then timer.due=true end
  end
 end
end

function cycle(i,delta,n)
 return (i-1+delta)%n+1
end

function axis(a,b)
 return (btnp(b) and 1 or 0)-(btnp(a) and 1 or 0)
end

function resume_task(t)
 if t.pages then
  if not btnp(4) then return end
  t.page+=1
  if t.page<=#t.pages then return end
  t.pages=nil
  if not t.pc then s.task=nil return end
 elseif t.options then
  t.cursor=cycle(t.cursor,axis(2,3),#t.options)
  if not btnp(4) then return end
  t.pc=t.options[t.cursor][2]
  t.options=nil
 elseif t.move then
  local m=t.move
  m.age+=1
  local f=m.age/m.total
  m.p.x=m.x+(m.tx-m.x)*f
  m.p.y=m.y+(m.ty-m.y)*f
  if m.age<m.total then return end
  t.move=nil
 elseif t.waiting then
  if t.waiting.anim then return end
  t.waiting=nil
 end
 dispatch()
 execute()
end

-- derive the menu from the visible placements, in source order
function menu_actions(name)
 if s.item then
  return {{"use",s.scene.uses[s.item..":"..name] or story.fallbacks.use}}
 end
 local actions,seen={},{}
 for a in all(s.scene.actions) do
  if a[1]==name then
   add(actions,{a[2],a[3]})
   seen[a[2]]=true
  end
 end
 for v in all(story.verbs) do
  if not seen[v] then add(actions,{v,story.fallbacks[v]}) end
 end
 return actions
end

function menu_refresh(dx,dy)
 s.inventory={}
 for name in all(story.items) do
  if s.bag[name] then add(s.inventory,name) end
 end
 if not s.bag[s.item] then s.item=nil end
 local targets,index={},1
 for p in all(s.scene.places) do
  local name=p[1]
  if visible(name) and #menu_actions(name)>0 then
   add(targets,name)
   if name==s.target then index=#targets end
  end
 end
 if #targets==0 then s.target=nil return end
 local name=targets[cycle(index,dx,#targets)]
 if name!=s.target then s.verb=1 end
 s.target=name
 s.targets=#targets
 s.actions=menu_actions(name)
 s.verb=cycle(s.verb,dy,#s.actions)
end

function input_action()
 if btnp(5) then
  local i=1
  if s.item then
   while i<=#s.inventory and s.inventory[i]!=s.item do i+=1 end
   i+=1
  end
  s.item=s.inventory[i]
  s.verb=1
 end
 menu_refresh(axis(0,1),axis(2,3))
 if s.target and btnp(4) then
  local pc=s.actions[s.verb][2]
  s.item=nil
  if pc then
   s.task={pc=pc}
  else
   s.task={pages={{"that won't work."}},page=1,speaker="player"}
  end
  execute()
 end
end

function _init()
 s={flags={},bag={},taken={},frame={}}
 for name in pairs(story.entities) do s.frame[name]="idle" end
 enter_room(story.start)
 execute()
 menu_refresh(0,0)
end

function _update()
 tick_world()
 local before=s.task
 dispatch()
 if s.task!=before then
  execute()
 elseif before then
  resume_task(before)
 else
  input_action()
 end
 if not s.task then menu_refresh(0,0) end
end

function label(name)
 local text=""
 for i=1,#name do
  local c=sub(name,i,i)
  text..=c=="_" and " " or c
 end
 return text
end

function panel(y)
 rectfill(0,y,127,127,1)
 line(0,y,127,y,13)
end

function draw_controls()
 local t=s.task
 if t and t.pages then
  panel(92)
  print(label(t.speaker),4,96,10)
  print("z >",113,96,6)
  local y=104
  for row in all(t.pages[t.page]) do
   print(row,4,y,7)
   y+=8
  end
 elseif t and t.options then
  panel(92)
  print("choose",4,96,10)
  print("z >",113,96,6)
  local first=max(1,t.cursor-2)
  for i=first,min(first+2,#t.options) do
   local y=104+(i-first)*8
   if i==t.cursor then print(">",3,y,10) end
   print(t.options[i][1],10,y,i==t.cursor and 7 or 6)
  end
 elseif not t then
  panel(112)
  if s.target then
   local p=s.stage[s.target]
   local x,y=p.x+3,max(5,p.y-3+flr(sin(time())*1.5))
   for i=0,2 do line(x-i,y-i,x+i,y-i,10) end
   local verb=label(s.actions[s.verb][1])
   print((s.targets>1 and "< " or "")..label(s.target)..(s.targets>1 and " >" or ""),2,114,7)
   print(verb,112-#verb*4,114,10)
   print("z",120,114,11)
   if #s.actions>1 then print("up/down: action",2,122,6) end
  end
  if #s.inventory>0 then
   local item=s.item or s.inventory[1]
   spr(story.entities[item].frames.idle,64,120)
   print("x "..label(item),72,122,s.item and 10 or 12)
  end
 end
end

function _draw()
 cls(1)
 backdrop()
 for placement in all(s.scene.places) do
  local name=placement[1]
  if visible(name) then
   local p=s.stage[name]
   local sprite=story.entities[name].frames[s.frame[name]]
   if p.anim then sprite=p.anim[2][p.index] end
   spr(sprite,p.x,p.y)
  end
 end
 draw_controls()
end
