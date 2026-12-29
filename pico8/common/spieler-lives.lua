-- Monkey Lives. Only appended to a temporary test cart.
-- The host supplies seed and tape. Each pair of hex digits is one tick.
local held,previous,now=0,0,0
btn=function(i)
 if i==nil then return held end
 return held&(1<<i)!=0
end
btnp=function(i)
 if i==nil then return held&~previous end
 return btn(i) and previous&(1<<i)==0
end
time=function() return now/30 end
t=time

-- Flag declarations disappear during compilation. Observe every flag the
-- program reads or writes, including false before the first assignment.
local flags={}
for ins in all(story.code) do
 local op,a=ins[1],ins[2]
 if op=="set" or op=="clear" then
  flags[a]=true
 elseif (op=="if" or op=="unless") and a[1]=="flag" then
  flags[a[2]]=true
 end
end

local function snapshot()
 local row="life "..now.." "..held
 local function field(k,v)
  if v!=nil then row..=" "..k.."="..tostr(v) end
 end
 local function task(prefix,q)
  if not q then return end
  field(prefix.."pc",q.pc)
  if q.event then field(prefix.."event",q.event.pc) end
  if q.pages then
   field(prefix.."speaker",q.speaker)
   field(prefix.."page",q.page)
  elseif q.options then
   assert(q.options[q.cursor],"invalid choice")
   field(prefix.."choice",q.cursor)
  elseif q.move then
   field(prefix.."move",q.move.age)
  elseif q.waiting then
   field(prefix.."wait",q.waiting.index)
  end
 end
 assert(s.scene==story.rooms[s.room],"room mismatch")
 assert(not s.saved or s.task and s.task.event,"orphaned task")
 field("room",s.room)
 field("target",s.target)
 field("item",s.item)
 if not s.task then
  assert(not s.item or s.bag[s.item],"missing selected item")
  if s.target then
   assert(visible(s.target) and s.actions[s.verb],"invalid target or verb")
   field("verb",s.actions[s.verb][1])
  end
 end
 task("",s.task)
 task("saved_",s.saved)
 for name in pairs(flags) do field("flag."..name,s.flags[name] or false) end
 for name in all(story.items) do
  field("has."..name,s.bag[name] or false)
  field("taken."..name,s.taken[name] or false)
 end
 for name,frame in pairs(s.frame) do field("frame."..name,frame) end
 for name,p in pairs(s.stage) do
  field("visible."..name,visible(name))
  field("at."..name,tostr(p.x,true)..","..tostr(p.y,true))
  if p.anim then
   field("anim."..name,p.anim[2][p.index]..","..p.index..","..p.age)
  end
 end
 for i,clock in ipairs(s.timers) do
  assert(clock.left>0 and clock.left<=clock.period,"invalid timer")
  field("timer."..i,clock.left..","..tostr(clock.due or false))
 end
 printh(row)
end

srand(seed)
_init()
for i=1,#tape/2 do
 now=i
 previous=held
 held=tonum("0x"..sub(tape,2*i-1,2*i))
 _update()
 _draw()
 snapshot()
 if i%8==0 then flip() end
end
printh("spieler lives complete")
_init=nil _update=nil _draw=nil
