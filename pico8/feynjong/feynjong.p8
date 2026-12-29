pico-8 cartridge // http://www.pico-8.com
version 43
__lua__
-- feynjong
-- opposite flow V0.1.0

-- Generated from deals.json by scripts/feynjong_deals.py
-- name,hint,start,width,turn,flip,reduce,mix (2 for photon), then four rows of five.
-- Sign sets flow. Low 3 magnitude bits give orientation, bit 12 marks a link.
-- Bit 13 marks exchange tiles with solid and hollow rays in bits 6-8 and 9-11.
deals={
 "opposite flow,-,1,4,0,0,0,0,8,16,-16,8,0,-8,-8,16,-16",
 "the double take,-,13,5,0,0,0,0,24,16,-16,-16,24,16,-8,-24,-24,8,0,0,8,0,0,0,0,-8",
 "a quarter turn,-,1,3,1,0,0,0,8,-16,24,0,0,-9,-24,16",
 "half a turn,try turning twice,1,4,1,0,0,0,16,-8,25,-18,0,8,-25,-10,10",
 "the bridge,which end frees the middle?,5,5,1,0,0,0,-8,-16,-24,-8,8,16,-18,8,-24,18,0,-8,8,25,0,0,0,24",
 "pinwheel,try turning either way,1,4,1,0,0,0,-16,-9,-26,-11,0,17,10,27,8,0,24,0,0,-25,0,-19,0,0,18",
 "switchback,look across the rows,3,5,1,0,0,0,8,25,-8,18,8,-26,16,-11,24,-25,-16,11,16,0,0,0,0,-18,-8,-17",
 "the vault,two full layers,1,5,1,0,0,0,-26,16,-16,-9,-27,-9,18,26,17,8,24,-18,9,-8,11,-11,-17,8,27,-26",
 "looking glass,-,1,4,1,1,0,0,32,32,8,16,0,-36,-38,-16,-8",
 "kaleidoscope,flip then turn,1,5,1,1,0,0,32,16,-39,8,24,-17,34,-8,-27,-37",
 "through the glass,which layer opens the row?,2,5,1,1,0,0,-37,-8,25,-11,-18,-26,37,25,18,-27,0,32,-39,-32,0,0,8,33,10",
 "reduction,-,1,3,1,1,1,0,24,-8,32,0,0,-16,-32",
 "leave a gap,-,1,5,1,1,1,0,24,-8,32,32,-36,-17,-27,24,-36",
 "cascade,-,4,4,1,1,1,0,-36,-37,-11,-19,0,-25,-8,-26,32,0,-17,16,-36,24,0,32,33,26,16",
 "interference,-,1,2,1,1,0,1,8,2592,0,0,0,-24",
 "one last line,-,1,3,1,1,0,1,32,32,-8,0,0,-24,2080,8",
 "cross currents,-,2,4,1,1,1,1,8,-24,32,-36,0,-9,-19,2592,16,0,0,24,-17",
 "entanglement,-,1,3,1,1,0,0,4104,4112,24,0,0,-9,-24,-17",
 "out of step,-,2,4,1,1,0,0,9,-24,-16,16,0,-9,24,-16,16,0,0,4104,-4105",
 "unified field,-,4,4,1,1,1,1,4128,-8,16,-37,0,8,-16,2592,-4123,0,0,0,-16,24",
 "line exchange,-,1,3,1,1,0,0,9736,9232,10776,0,0,-8392,-10776,-8336",
 "mirror trade,-,1,4,1,1,0,0,9248,9736,9232,10776,0,-8357,-8337,-10778,-10760",
 "crossed wires,-,2,5,1,1,0,0,9232,-8338,10952,-8357,9736,-10952,-9736,10776,-8537,9736,0,-8392,9248",
 "photon exchange,-,1,3,0,0,0,2,2088,2120,-2336,0,0,2816,-2120,-2568",
 "split decision,-,1,5,0,0,0,2,2088,2816,0,2120,3584,-2312,-2624,-2592,-3080",
 "double emission,-,2,4,0,0,0,2,-2088,-2336,2336,-2568,0,2816,2568,2120,-2568,0,0,2088,0,0,0,0,-2368"
}
-- end deals

function drop()
 pick=nil
 facing=nil
 first_line,second_line=0,0
 swapped=false
 twin=nil
 twin_facing=nil
 held=0
 compare=false
end

function deal_select(n)
 selected=n
 level=0
 drop()
 menuitem(1)
 menuitem(2)
 -- Don't carry the pause menu's confirm press into the game.
 prev=48
end

function _init()
 tick=0
 solved={}
 solved_count=0
 deal_select(1)
 prev=btn()
end

function deal(n)
 level=n
 local d=split(deals[n])
 deal_name,deal_hint=d[1],d[2]
 pos,cols=d[3],d[4]
 angles=d[5]==1 and {}
 mirrors=d[6]==1
 reduce=d[7]==1
 interference=d[8]==1
 photon=d[8]==2
 board={}
 links={}
 tips=nil
 local star
 -- Slots 1..5 and 11..15. Add 20 for the upper layer.
 for i=0,#d-9 do
  local v=d[i+9]
  if v!=0 then
   local k=1+i%5+i\5*10
   if abs(v)&8192!=0 then
    tips=tips or {}
    tips[k]=(abs(v)\64)&63
    v=sgn(v)*(abs(v)&63)
   elseif abs(v)&4096!=0 then
    if star then links[star]=k links[k]=star end
    star=k
   end
   board[k]=sgn(v)*((abs(v)&4095)\8)
   if angles then angles[k]=abs(v)%8 end
  end
 end
 initial=board
 history={}
 stuck=false
 won=false
 next_queued=false
 flash=0
 burst=0
 drop()
 menuitem(1,"restart deal",function()
  deal(level)
  prev=48
 end)
 menuitem(2,"deal select",function() deal_select(level) end)
end

function top(b,p)
 return b[p+20] and p+20 or p
end

function free(b,k)
 return b[k] and not b[k+20]
  and not (b[k-1] and b[k+1])
end

function angle(k,b)
 if k==pick then return facing end
 -- Replacements already encode their lines in screen coordinates.
 if (b or board)[k]!=initial[k] then return 0 end
 if k==twin then return twin_facing end
 return angles and angles[k] or 0
end

function transform(f,r,dir)
 if dir<4 then return (r&4)+(r+(dir==1 and -1 or 1))%4 end
 -- Marked tips break the symmetry of the plain loops.
 local mirror=(tips or f>=4) and 4-(r&4) or 0
 return mirror+((dir==4 and 0 or 2)-r)%4
end

-- Local ray numbers run clockwise from north, before reflection and turn.
function tip_pair(k,r,swap)
 local n=tips[k]
 local a,b=n%8,n\8
 if r>=4 then a,b=-a,-b end
 a,b=(a+r*2)%8,(b+r*2)%8
 if swap then return b,a end
 return a,b
end

function lines_match(f,r,t)
 return r==t or (tips and abs(f)<4 and r%4==t%4)
end

function tips_match(i,r,j,t,swap)
 local a,b=tip_pair(i,r,swap)
 local c,d=tip_pair(j,t)
 return a==c and b==d
end

-- Either order and either opposite-flow combination make an upright A+.
local partner={[3]=-2,[-2]=3,[-3]=2,[2]=-3}
function remaining(u,r,v,t)
 local mask=0
 for i=0,7 do
  if ray(u,r,i)!=ray(v,t,i) then mask=mask | (1<<i) end
 end
 return mask
end

-- Both slots must be free. A vertical step of 10 can also cross layers.
function neighbors(i,j)
 return i\20==j\20 and (abs(i-j)==1 or abs(i-j)==10)
end

function can_trade(i,j)
 local a,b=abs(board[i]),abs(board[j])
 return neighbors(i,j) and a&~b!=0 and b&~a!=0
end

-- Shared rays stay put. Count the other rays clockwise from north.
function offered(a,b,n)
 local bits={}
 for i=0,7 do
  local bit=1<<i
  if abs(a)&~abs(b)&bit!=0 then add(bits,bit) end
 end
 return bits[n%#bits+1]
end

function trade_lines(k)
 local a,b=board[pick],board[k]
 return offered(a,b,first_line),offered(b,a,second_line)
end

-- nil rejects, 0 clears, 2 trades, other values replace the second.
local trade=2
function outcome(k)
 if not pick or not free(board,k) then return nil end
 local u,v=board[pick],board[k]
 if photon and can_trade(pick,k) then return trade end
 if sgn(u)==sgn(v) then return nil end
 if reduce and v==partner[u] then return 1 end
 if interference then
  local mask=remaining(u,facing,v,angle(k))
  return mask==0 and 0 or sgn(v)*(256+mask)
 end
 if u==-v and lines_match(u,facing,angle(k)) and
  (not tips or tips_match(pick,facing,k,angle(k),swapped)) then return 0 end
 return nil
end

function fits(k)
 return outcome(k)!=nil
end

function moves_left()
 for k,v in pairs(board) do
  if free(board,k) then
   for j,w in pairs(board) do
    if j<k and free(board,j) then
     if photon and can_trade(j,k) then return true end
     if interference and sgn(v)!=sgn(w) or reduce and w==partner[v] then return true end
     if w==-v and tips then
      local t=angle(j)
      for r=0,7 do
       if lines_match(v,r,t) and (tips_match(k,r,j,t) or tips_match(k,r,j,t,true)) then
        return true
       end
      end
     elseif w==-v then
      -- Linked turns preserve the gap. Flips can change it by half a turn.
      if links[k]!=j or angle(k)==angle(j) or
       (mirrors and angle(k)%2==angle(j)%2) then return true end
     end
    end
   end
  end
 end
 return false
end

-- use the same projection for preview and commit
function project(k,result)
 if result==nil then result=outcome(k) end
 local b={}
 for i,v in pairs(board) do
  if i!=pick and i!=k then b[i]=v end
 end
 if result==trade then
  local a,c=trade_lines(k)
  local mask=a|c
  b[pick]=sgn(board[pick])*(abs(board[pick])^^mask)
  b[k]=sgn(board[k])*(abs(board[k])^^mask)
 elseif result!=0 then b[k]=result end
 return b
end

function undo()
 local m=deli(history)
 if not m then return end
 board=m.board
 links=m.links
 if m.twin then angles[m.twin]=m.angle end
 pos=m.second%20
 stuck=false
 burst=0
 flash=0
 sfx(3)
end

function choose(k)
 if k==pick then
  drop()
 elseif not board[k] then
  return
 elseif not free(board,k) or (pick and not fits(k)) then
  flash=24
  sfx(2)
 elseif not pick then
  facing=angle(k)
  pick=k
  twin=links[k]
  if twin then twin_facing=angles[twin] end
  sfx(0)
 else
  add(history,{board=board,first=pick,second=k,links=links,
   twin=twin,angle=twin and angles[twin]})
  board=project(k)
  if twin and twin!=k then angles[twin]=twin_facing end
  if twin or links[k] then links={} end
  local traded=board[pick]!=nil
  drop()
  burst=traded and 0 or 10
  won=next(board)==nil
  if won and not solved[level] then
   solved[level]=true
   solved_count+=1
  end
  stuck=not won and not moves_left()
  sfx(traded and 4 or 1)
 end
end

function _update()
 tick=(tick+1)%240
 local keys=btn()
 local pressed=keys & ~prev
 prev=keys
 local z=pressed&16!=0
 local x=keys&32!=0
 if level==0 then
  if btnp(0) then selected=(selected-2)%#deals+1 end
  if btnp(1) then selected=selected%#deals+1 end
  if z then deal(selected) sfx(0) end
  return
 end
 burst=max(0,burst-1)
 flash=max(0,flash-1)
 if won then
  -- Buffer only Z NEXT. Leave the campaign result on screen for Z TITLE.
  if z and burst<=3 and level<#deals and solved_count<#deals then
   next_queued=true
  end
  if burst==0 and (z or next_queued) then
   if solved_count==#deals then _init()
   elseif level==#deals then deal_select(level)
   else deal(level+1) end
  end
  return
 end
 if stuck then
  if pressed&32!=0 then undo() end
  return
 end

 if pick and x then
  held=min(held+1,8)
  local dir=pressed&((mirrors or photon) and 15 or 3)
  local swap=tips and z
  if held==8 or compare or dir!=0 or swap then
   local change=(dir==1 or dir==2 or dir==4 or dir==8)
    and (angles or photon and outcome(top(board,pos))==trade)
   -- Keep the pair in view for half a second after each edit.
   preview_wait=(not compare or change or swap) and 15 or max(0,preview_wait-1)
   if not compare then phase=-1 end
   compare=true
   phase=(phase+1)%30
   flash=0
   if change and photon then
    if dir<4 then first_line+=dir==1 and -1 or 1
    else second_line+=dir==4 and -1 or 1 end
   elseif change then
    facing=transform(abs(board[pick]),facing,dir)
    if twin and dir<4 then
     twin_facing=transform(abs(board[twin]),twin_facing,dir)
    end
   end
   if swap then swapped=not swapped end
   if change or swap then sfx(4) end
  end
  return
 elseif held>0 then
  if not compare then drop() end
  compare=false
  held=0
  -- A fresh move or z can land on the frame x is released.
 elseif pressed&32!=0 then
  undo()
  return
 end

 local col,row=pos%10,pos\10
 if btnp(0) then col-=1 end
 if btnp(1) then col+=1 end
 if btnp(2) then row=0 end
 if btnp(3) then row=1 end
 local p=mid(1,col,cols)+10*row
 if p!=pos then first_line,second_line=0,0 end
 if p!=pos or z then flash=0 end
 pos=p
 if z then choose(top(board,pos)) end
end

-- ink
local turn_keys=chr(139,145)
local turn_caption=turn_keys.." turn first tile"
local mirror_turn="x+left/right \f7turn first tile"
local linked_turn="x+left/right \f7turn both stars"
local flip_first="x+up/down \f7flip first tile"
local swap_cue="x+z \f7swap first tile tips"
local first_cue="x+left/right \f7first tile line"
local second_cue="x+up/down \f7second tile line"
function center(s,y,c)
 -- Measure offscreen because the arrow glyphs are double width.
 print(s,64-print(s,0,-8,c)/2,y,c)
end

function diamond(x,y,r,c)
 for i=-r,r do
  local w=r-abs(i)
  line(x-w,y+i,x+w,y+i,c)
 end
end

function sparkle(x,y,r,c)
 line(x-r,y,x+r,y,c)
 line(x,y-r,x,y+r,c)
 pset(x,y,7)
end

-- Fixed eraser streaks so the slate stays still behind the lettering.
function slate(b)
 rectfill(5,5,122,b,0)
 for i=1,10 do
  local x=8+(i*47)%88
  local y=7+(i*13)%(b-8)
  line(x,y,x+4+i,y-1,1)
  if i%3==0 then line(x+4,y+1,x+13,y,1) end
 end
end

function felt()
 pal(0,131,1)
 cls(0)
 fillp(0x7fdf.8)
 rectfill(0,0,127,127,1)
 fillp()
 local playing=level>0 and not won
 slate(playing and 48 or level==0 and 42 or 90)
 rectfill(5,playing and 104 or 90,122,122,1)
 rect(0,0,127,127,1)
 rect(2,2,125,125,4)
 rect(3,3,124,124,9)
 for i=0,3 do
  local a,b=1-2*(i%2),1-2*(i\2)
  local x,y=63.5-60.5*a,63.5-60.5*b
  for j=0,7 do
   line(x,y+j*b,x+(7-j)*a,y+j*b,1)
  end
  line(x,y+8*b,x+8*a,y,9)
  diamond(x+2*a,y+2*b,1,10)
 end
end

function rule(y,wood)
 line(13,y,114,y,1)
 if wood then
  line(18,y,109,y,4)
 else
  line(18,y,109,y,13)
  line(19,y,46,y,6)
  line(49,y,78,y,6)
  line(82,y,97,y,6)
  line(22,y-1,36,y-1,13)
  line(65,y+1,73,y+1,13)
  pset(28,y,1)
  pset(61,y,1)
 end
 for x=12,115,103 do
  diamond(x,y,2,1)
  diamond(x,y,1,9)
 end
end

function chalk(y)
 line(96,y,111,y,1)
 rectfill(99,y-2,110,y-1,6)
 line(100,y-3,110,y-3,7)
 line(110,y-2,110,y-1,13)
 pset(97,y-1,7)
 pset(94,y-2,6)
end

-- clockwise from north, one bit per possible photon
rays={41,69,109,13}
function shape(v)
 return abs(v)>=256 and 1 or abs(v)
end

function ray(v,r,i)
 local j=i-r*2
 if r>=4 then j=-j end
 return (rays[abs(v)] or abs(v)) & (1<<(j%8))!=0
end

-- Leave room for both outlines when one loop sits inside another.
function loop_radius(f,other)
 if f==2 then return 13 end
 if f==3 then return other==3 and 14 or 9 end
 return (other==2 or (f==4 and other==1)) and 9 or 12
end

function loop_distance(f,other,x,y)
 local d=loop_radius(f,other)
 if f==2 then return d/max(abs(x),abs(y)) end
 if f==3 then return d/(abs(x)+abs(y)) end
 return d
end

function waves(x,y,s,v,r,c,w,t,k,mark)
 local solid,hollow
 if tips and k then solid,hollow=tip_pair(k,r,k==pick and swapped) end
 for i=0,7 do
  local a=ray(v,r,i)
  local b=w and ray(w,t,i)
  if a or b then
   local ink=c
   local marked=mark==1<<i
   if marked then ink=9 end
   if w and a!=b then ink=a and 10 or 12 end
   local dx,dy=sin(-i/8),-cos(i/8)
   local ax=abs(dy)>.5 and 1 or 0
   local px,py
   for j=0,4 do
    local u=j%2==0 and 0 or j==1 and 1 or -1
    -- leave a pixel around the pulsing tips
    local length=s*(4+j)-(w and j==4 and 1 or 0)
    if w and j==0 then
     -- Shared lines reach the inner loop.
     length=min(a and loop_distance(shape(v),shape(w),dx,dy) or 24,
                b and loop_distance(shape(w),shape(v),dx,dy) or 24)
    end
    local xx=x+flr(0.5+dx*length-s*dy*u)
    local yy=y+flr(0.5+dy*length+s*dx*u)
    if px then
     line(px,py,xx,yy,ink)
     if w or marked then line(px+ax,py+1-ax,xx+ax,yy+1-ax,ink) end
    end
    px,py=xx,yy
   end
   if i==solid or i==hollow then
    rectfill(px-s,py-s,px+s,py+s,2)
    if i==hollow then rectfill(px-s+1,py-s+1,px+s-1,py+s-1,7) end
   elseif not solid then
    local pulse=w and a!=b and tick%24<12
    circfill(px,py,(pulse or marked and s==2) and 2 or 1,ink)
   end
  end
 end
end

function graph(x,y,s,v,r,k,mark)
 waves(x,y,s,v,r,1,nil,nil,k,mark)
 -- The loop identifies the family even when the lines turn.
 if shape(v)==1 or abs(v)==4 then
  circ(x,y,4*s,1)
  if s==2 then circ(x,y,7,1) end
  if abs(v)==4 then circfill(x,y,1,1) end
 elseif abs(v)==2 then
  for d=4*s-1,4*s do rect(x-d,y-d,x+d,y+d,1) end
 else
  local face=pget(x,y)
  diamond(x,y,5*s,1)
  diamond(x,y,5*s-2,face)
  circfill(x,y,1,1)
 end
 -- tangent at the bottom points left for clockwise flow
 local a,b=cos(r/4),-sin(r/4)
 local dx,dy=-a*sgn(v),-b*sgn(v)
 local ax,ay=x-4*s*b,y+4*s*a
 for i=0,2*s do
  local px,py=ax+(s-i)*dx,ay+(s-i)*dy
  line(px-i*b,py+i*a,px+i*b,py-i*a,v>0 and 8 or 12)
 end
end

function slab(x,y,s,open)
 local l,t=x-10*s,y-10*s
 local r,b=x+10*s-1,y+10*s-1
 rectfill(l+1,t+2,r+1,b+3,1)
 rectfill(l,t+1,r,b+2,4)
 rectfill(l+1,b,r-1,b+1,open and 9 or 5)
 rectfill(l,t+1,r,b-1,open and 15 or 13)
 rectfill(l+1,t,r-1,b,open and 7 or 6)
 line(l+1,b,r-1,b,open and 15 or 13)
end

function corners(x,y,c,dots)
 for a=-1,1,2 do
  for b=-1,1,2 do
   local l,t=x+(a==1 and 10 or -11),y+(b==1 and 10 or -11)
   if not dots then
    line(l-a,t-b,l-4*a,t-b,1)
    line(l-a,t-b,l-a,t-4*b,1)
   end
   for i=0,4,dots and 2 or 1 do
    pset(l-i*a,t,c)
    pset(l,t-i*b,c)
   end
  end
 end
end

function xy(k)
 return 64+(2*(k%10)-cols-1)*11-2*(k\20),
  68+22*(k%20\10)-2*(k\20)
end

function tile(b,k,shake,marked,mark)
 local x,y=xy(k)
 if shake and flash>16 then x+=(24-flash)%4<2 and 1 or -1 end
 if k==pick then y-=1 end
 local open=free(b,k)
 slab(x,y,1,open)
 if b[k+20] then
  line(x+8,y-8,x+8,y+7,4)
  line(x-9,y+9,x+8,y+9,4)
  return
 end
 graph(x,y,1,b[k],angle(k,b),k,mark)
 if marked then
  diamond(x-8,y-8,2,2)
  sparkle(x-8,y-8,1,14)
 end
 if open then
  for i=-1,1,2 do
   if not b[k+i] then
    local edge=x+(i<0 and -10 or 9)
    line(edge,y-6,edge,y+5,free(board,k) and 10 or 11)
   end
  end
 end
 if k==pick then rect(x-11,y-11,x+10,y+10,11) end
 if shake and (24-flash)%12<7 then
  line(x-10,y-6,x-10,y+5,8)
  line(x+9,y-6,x+9,y+5,8)
 end
end

function compare_loops(a,b)
 -- Draw outside in, with shared outlines in white.
 for f in all({2,1,4,3}) do
  if f==a or f==b then
   local c=a==b and 7 or f==a and 10 or 12
   local r=loop_radius(f,f==a and b or a)
   if f==2 then
    for d=r-1,r+1 do rect(64-d,29-d,64+d,29+d,c) end
   elseif f==1 or f==4 then
    circfill(64,29,r+1,c)
    circfill(64,29,r-1,1)
    if f==4 then circfill(64,29,2,c) end
   else
    diamond(64,29,r+1,c)
    diamond(64,29,r-2,1)
    circfill(64,29,2,(a==4 or b==4) and 7 or c)
   end
  end
 end
end

function tip_hint(k)
 if sgn(board[pick])==sgn(board[k]) then return "same flow" end
 if board[pick]!=-board[k] or not lines_match(board[k],facing,angle(k)) then return "check lines" end
 if tips_match(pick,facing,k,angle(k),swapped) then return "tips aligned" end
 if tips_match(pick,facing,k,angle(k),not swapped) then return "swap tips" end
 return "check tip positions"
end

function overlay(k,frame,mix,b,left,right)
 if tips or left then
  center(tips and "first   \fax+z swap\f7   second" or
   b==board and "first   \fabefore\f7   second" or "first   \fbafter \f7   second",6,7)
  for i,j in ipairs({pick,k}) do
   local x=34+(i-1)*60
   slab(x,32,2,true)
   graph(x,32,2,b[j] or board[j],angle(j),j,i==1 and left or right)
  end
  return
 end
 local u,v=board[pick],board[k]
 local r,t=facing,angle(k)
 local shared=shape(u)==shape(v)
 local match=shared and r==t
 if interference or photon then match=remaining(u,r,v,t)==0 end
 local same=sgn(u)==sgn(v)
 circfill(64,29,24,1)
 compare_loops(shape(u),shape(v))
 waves(64,29,3,u,r,7,v,t)
 for i=1,2 do
  local face=i==1 and u or v
  local a=0.75-sgn(face)*frame/30
  local x,y=cos(a),sin(a)
  -- Scale the same angle to the edge of each shape.
  local d=loop_distance(shape(face),shape(i==1 and v or u),x,y)
  x,y=64.5+d*x,29.5+d*y
  if not shared then circfill(x,y,5-i,1) end
  circfill(x,y,4-i,i==1 and 10 or 12)
 end
 if mix then
  print("white",12,16,7)
  print("lines",12,25,7)
  print("cancel",12,34,11)
  print("result",93,12,11)
  slab(105,32,1,true)
  graph(105,32,1,mix,0)
  return
 end
 print(match and "same" or "check",12,20,match and 7 or 9)
 print("lines",12,33,6)
 print(same and "same" or "opposite",89,20,same and 9 or 7)
 print("flow",89,33,6)
end

function recipe(k,result)
 local u=pick and board[pick] or 3
 local v=result and board[k] or partner[u]
 local function face(x,value,r)
  slab(x,34,1,true)
  graph(x,34,1,value,r)
 end
 face(28,u,facing or 0)
 face(64,v,result and angle(k) or 0)
 face(100,result or 1,0)
 print("+",44,32,10)
 print("=",80,32,11)
end

function scatter()
 local m=history[#history]
 for i=1,board[m.second] and 1 or 2 do
  local k=i==1 and m.first or m.second
  local x,y=xy(k)
  for j=1,10 do
   local a=j/10+sgn(m.board[k])*burst/40
   local r=(11-burst)*(j%3+2)/2
   sparkle(x+cos(a)*r,y+sin(a)*r,burst\5,j%2==0 and 10 or 11)
  end
 end
end

function caption(k,pair_hint,blocked,result)
 local hint,action="same lines  opposite flow","z pick"
 if tips then hint="match tips  opposite flow" end
 if interference then hint="mix opposite flows" end
 if reduce and partner[board[k]] then hint="opposite flow to reduce" end
 local unavailable=blocked and "blocked - both sides closed" or not board[k] and "empty"
 if stuck then
  hint,action="no pairs","x undo"
 elseif result==trade then
  if compare then
   center(pair_hint,105,11)
   center(first_cue,111,10)
   center(second_cue,117,10)
   return
  end
  hint,action="trade orange lines","z trade   hold x preview"
 elseif result==1 then
  hint,action="circle on second tile","z reduce   hold x preview"
  if compare then
   hint,action=pair_hint.." - circle on second","release x then z to reduce"
  end
 elseif result and result!=0 and not compare then
  hint,action="keep second flow and space","z mix   hold x preview"
 elseif photon and pick and k!=pick and not unavailable and not result then
  hint=neighbors(pick,k) and "no unique lines to trade" or "trade with a neighbor"
  if board[pick]==board[k] then hint="same flow" end
  action=compare and "release x to return" or "hold x compare   x drop"
 elseif compare then
  hint=unavailable or pair_hint or "compare"
  if k==pick then hint="choose a second tile" end
  if k==twin and not unavailable and not interference and board[k]==-board[pick]
   and facing%2!=twin_facing%2 then hint="stars stay a turn apart" end
  if tips and not pair_hint and not unavailable and k!=pick then hint=tip_hint(k) end
  if mirrors then
   center(hint,105,pair_hint and 11 or 7)
   center(twin and linked_turn or mirror_turn,111,10)
   center(flip_first,117,10)
   return
  end
  action=twin and linked_turn or angles and turn_caption or "release x to return"
 elseif unavailable then
  action=pick and "x drop" or #history>0 and "x undo" or "move to a free tile"
  if blocked and not pick then
   center(action,112,10)
   return
  end
  hint=blocked and "hold x compare" or unavailable
 elseif (interference or photon) and result==0 then
  hint,action="same lines cancel","z take   x drop"
 elseif pick then
  hint,action="hold x compare","z try   x drop"
  if k==pick then
   hint,action="choose a second tile","x drop"
  elseif flash>0 and tips then
   hint=tip_hint(k)
   action=hint=="swap tips" and swap_cue or "hold x compare"
  elseif flash>0 then
   hint=sgn(board[pick])==sgn(board[k]) and "same flow" or "check lines"
   if angles and board[pick]==-board[k] then
    hint=k==twin and "stars turn together" or
     mirrors and "hold x to flip or turn" or "hold x+"..turn_caption
   end
  end
 elseif #history>0 then
  action="z pick   x undo"
 end
 center(hint,107,pair_hint and 11 or 7)
 center(action,116,10)
end

function table_view()
 local k=top(board,pos)
 local result=outcome(k)
 local ready=result==1
 local mix=result and abs(result)>=256 and result
 local aligned=compare and result!=nil
 local b=board
 if aligned and preview_wait==0 then
  local after=project(k,result)
  if next(after) then b=after end
 end
 local preview=b!=board
 local left,right
 if result==trade then
  left,right=trade_lines(k)
  if preview then left,right=right,left end
 end
 local inspect=compare or flash>0
 local blocked=board[k] and not free(board,k)
 local showing=inspect and pick and board[k] and k!=pick and (compare or not blocked)
 if ready and compare then
  center("first    second   result",12,7)
  recipe(k,result)
 elseif showing then
  overlay(k,compare and phase or 24-flash,mix,b,left,right)
 else
  for i=1,#deals do
   local x=64+(2*i-#deals-1)*2
   diamond(x,11,i==level and 2 or 1,i==level and 10 or solved[i] and 11 or 13)
  end
  center(deal_name,(reduce or mix) and 16 or (mirrors or photon) and 18 or 21,7)
  if blocked then
   center("blocked",31,9)
   center("both sides closed",39,7)
  elseif mix or ready then
   recipe(k,result)
  elseif photon then
   if result==trade then
    center("one line each",25,7)
    center(first_cue,32,10)
    center(second_cue,39,10)
   else
    center("free neighbors trade",25,7)
    center("one line each",32,7)
    center("same layer  no diagonals",39,10)
   end
  elseif tips then
   if pick and (level==22 or level==23) then
    center(mirror_turn,25,10)
    center(flip_first,32,10)
   else
    center("solid to solid",25,7)
    center("hollow to hollow",32,7)
   end
   center(swap_cue,39,10)
  elseif twin or (not pick and links[k]) then
   center("pink stars turn together",25,14)
   center(linked_turn,32,10)
   if mirrors then center(flip_first,39,10) end
  elseif reduce and (not pick or partner[board[pick]]) and (not interference or result==nil) then
   recipe(k)
  elseif interference and not pick then
   center("shared lines cancel",30,7)
   center("keep second flow and space",39,10)
  elseif not angles and not pick then
   center("nothing on top",31,6)
   center("left or right edge open",39,6)
  elseif deal_hint!="-" and not pick then
   center(deal_hint,35,6)
  elseif mirrors then
   center(mirror_turn,25,10)
   center("x+up         \f7flip left-right",32,10)
   center("x+down       \f7flip top-bottom",39,10)
  elseif angles then
   center("hold x and tap "..turn_keys,31,10)
   center("to turn the first tile",39,7)
  else
   center("same lines  opposite flow",35,6)
  end
  rule(47)
  if not reduce and not mix then chalk(48) end
 end
 local show_link=not preview or not (twin or links[k])
 for i=1,35 do
  if b[i] then tile(b,i,i==k and blocked and flash>0,show_link and links[i],
   i==pick and left or i==k and right or nil) end
 end
 rule(103,true)
 local x,y=xy(k)
 if preview and not left then
  local px,py=xy(pick)
  corners(px,py,11,true)
 end
 if aligned and (not preview or ready or mix or left) then
  rect(x-11,y-11,x+10,y+10,11)
 elseif not preview and (not showing or pos>=10) then
  local cy=pos<10 and 51 or 103
  diamond(x,cy,2,1)
  diamond(x,cy,1,10)
 end
 corners(x,y,10,preview and result==0)
 if burst>0 then scatter() end
 local hint=preview and "preview" or aligned and (ready and "reduce" or "pair ready")
 if left and compare then hint=preview and "release x then z to trade" or "trade orange lines" end
 if mix and compare then hint=(preview and "preview" or "mix").." - keep second flow" end
 caption(k,hint,blocked,result)
end

-- five by seven lettering
glyphs={
 f={31,16,16,30,16,16,16},
 e={31,16,16,30,16,16,31},
 y={17,17,10,4,4,4,4},
 n={17,25,25,21,19,19,17},
 j={31,2,2,2,2,18,12},
 o={14,17,17,17,17,17,14},
 g={15,16,16,23,17,17,15},
 q={14,17,17,17,21,18,13},
 d={30,17,17,17,17,17,30},
 ["."]={0,0,0,0,0,6,6}
}
function logo(s,y)
 for i=1,#s do
  local x=65-#s*6+(i-1)*12
  for j,row in ipairs(glyphs[sub(s,i,i)]) do
   local t=y+(j-1)*2
   for a=0,4 do
    if row&(16>>a)!=0 then
     local l=x+2*a
     rectfill(l,t,l+2,t+4,1)
     rectfill(l,t,l+1,t+3,13)
     rectfill(l,t,l+1,t+1,7)
     if (i+j+a)%2==0 then pset(l,t+1,6) end
    end
   end
  end
 end
end

function title()
 rule(12)
 logo("feynjong",19)
 center("a feynman diagram solitaire",37,6)
 for i=-1,1,2 do
  local x=64+27*i
  slab(x,67,2,true)
  graph(x,67,2,-i,0)
  local a=0.75+i*tick/60
  circfill(x+8*cos(a),67+8*sin(a),1,10)
 end
 sparkle(64,67,2+flr(1+sin(tick/60)),10)
 rule(93)
 chalk(93)
 center(chr(139).." deal "..selected.."/"..#deals.." "..chr(145),98,10)
 center(split(deals[selected])[1],106,solved[selected] and 11 or 7)
 center("z play",115,10)
end

function _draw()
 felt()
 if level==0 then
  title()
 elseif won then
  if burst>0 then
   scatter()
  else
   local complete=solved_count==#deals
   center(complete and "all deals complete" or "deal "..level.." complete",19,11)
   rule(34)
   logo("q.e.d.",48)
   pal(1,6)
   graph(34,77,1,1,0)
   graph(64,77,1,-1,0)
   pal(1,1)
   print("+",48,75,7)
   print("=",78,75,7)
   oval(89,73,95,81,7)
   rule(90)
   chalk(90)
   center((complete or level==#deals) and "z title" or "z next",104,10)
  end
 else
  table_view()
 end
end
__gfx__
__label__
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001
10444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444411
10411111111999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999911111111401
10411a11119010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000191111a11401
1041aaa119000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000911aaa1401
10411a11900000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000911a11411
10411119000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000091111401
10411190000000000000000000000000000000111111100000000000000000000000000000000000000000000000000000000000000000000000000009111401
10411900000000000000000000000000111111000000000000000000000000000000000000000000000000000000000000000000000000000000000000911401
10419000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000091411
1049000000019100000000ddddddddddddddd0000000000000000000000000000111100000000000000000000000000000000000000000000019100000009401
104910000019991111d6666666661666666666666666666dd666666666666166666666666666666ddd6666666666666666dddddddddddd111199910000009401
10490000000191000000000000000000000000000000000000000000000000000ddddddddd000000000000000000000000000000000000000019100000009401
10490000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000009411
10490000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10491000000000000000000000000001111110000000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10490000000000000000000000111110000111110000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10490000000000000000000000000011111000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009411
10490000000000000777777777710777777777710771000007710771001117710777777777710007777771000771000007710007777777710000000000009401
10491000000000000677767776710776777677710671000006710771110007710677767776710006777671000671000006710006777677710000000000009401
10490000000000000771ddddddd10771ddddddd10771000007710777710007710dddddd771d10771ddddd7711777710007710771ddddddd10000000000009401
10490000000000000771ddddddd10671ddddddd10771000007710677710006710dddddd671d10671ddddd6711776710007710671ddddddd10000000000009411
10490000000000000771111111110771111111110dd7710771d10777710007710111111771110771111117710777710007710771111111110000000000009401
10491000000000000671000001111771000000000dd7710771d10776710007710000000771000771000007710677710006710771000000000000000000009401
1049000000000000077777777100077777777100011dd771d1110771d77107710000000771000771000007710771d77107710771077777710000000000009401
1049000000000000077677767100067776777100000dd771d1000671d67106710000000671000671000006710771d77107710671067776710000000000009411
10490000000000000771ddddd1000771ddddd10000011771110007711dd7777100000007710007710000077107711dd7777107710dddd7710000000000009401
10491000000000000671ddddd1000771ddddd10000000671000007710dd6777100000007710007710000077106710dd7767107710dddd7710000000000009401
10490000000000000771111111000771111111000000077100000771011777710771000771000771111117710771011777710771011117710000000000009401
10490000000000000771000000000671000000000000077100000671000776710771000671111671000006710771000677710671000006710000000000009411
10490000000000000771000000000777777777710000077100000771000dd7710dd77771d1000dd7777771d10771000dd7710dd7777777710000000000009401
10491000000000000671100000000776777677710000067100000771000dd7710dd77671d1000dd6777671d10671000dd6710dd6777677710000000000009401
10490000000000111dd1000000000dddddddddd100000dd100000dd100011dd1011dddd11100011dddddd1110dd100011dd1011dddddddd10000000000009401
10490000000000000dd1000000000dddddddddd100000dd111111dd100000dd1000dddd10000000dddddd1000dd100000dd1000dddddddd10000000000009411
10490000000000000111000000000111111111111111111100000111000001110001111100000001111111000111000001110001111111110000000000009401
10491000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10490000006660000066606660606066006660666066000000660066606660066066606661666000000660066060006660666066606660666066600000009401
10490000006060000060006000606060606660606060600000606006006060600061616160666000006000606060000600060060600600606060000000009411
10490000006660000066006600666060606060666060600000606006006660600066006660606000006660606060000600060066600600660066000000009401
10491000006060000060006000006060606060606060600000606006006060606060606060606000000060606060000600060060600600606060000000009401
10490000006060000060006660666060606060606060600000666066606060666060606060606000006600660066606660060060606660606066600000009401
10490000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009411
10490000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10491000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010009401
10490000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000009401
10490010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000109411
10490000000000000077777777777777777777777777777777777777000000000000000077777777777777777777777777777777777777000000000000009401
10491000100010001f77777777777777777777777777777777777777f00010001000100f77777777777777777777777777777777777777f01000100010009401
10490000000000000f77777777777777777777777777777777777777f10000000000000f77777777777777777777777777777777777777f10000000000009401
10490010001000100f77777777777777777771777777777777777777f11000100010001f77777777777777777771777777777777777777f10010001000109411
10490000000000000f77777777777777777711177777777777777777f10000000000000f77777777777777777711177777777777777777f10000000000009401
10491000100010001f77777777777777777711777777777777777777f10010001000100f77777777777777777711777777777777777777f11000100010009401
10490000000000000f77777777777777777177777777777777777777f10000000000000f77777777777777777177777777777777777777f10000000000009401
10490010001000100f77777777777777777717777777777777777777f11000100010001f77777777777777777717777777777777777777f10010001000109411
10490000000000000f77777777777777777771777777777777777777f10000000000000f77777777777777777771777777777777777777f10000000000009401
10491000100010001f77777777777777777777177777777777777777f10010001000100f77777777777777777777177777777777777777f11000100010009401
10490000000000000f77777777777777777777717777777777777777f10000000000000f77777777777777777777717777777777777777f10000000000009401
10490010001000100f77777777777777777777177777777777777777f11000100010001f77777777777777777777177777777777777777f10010001000109411
10490000000000000f77777777777777777111117777777777777777f10000000000000f77777777777777777111117777777777777777f10000000000009401
10491000100010001f77777777777777711111111177777777777777f10010001000100f77777777777777711111111177777777777777f11000100010009401
10490000000000000f77777777777777111777771117777777777777f10000000000000f77777777777777111777771117777777777777f10000000000009401
10490010001000100f77777777777771177777777711777777777777f11000100010001f77777777777771177777777711777777777777f10010001000109411
10490000000000000f77777777777711777777777771177777777777f10000000000000f77777777777711777777777771177777777777f10000000000009401
10491000100010001f77777777777711777777777771177777777777f10010001000100f77777777777711777777777771177777777777f11000100010009401
10490000000000000f77777777777117777777777777117777777777f1000000a000000f77777777777117777777777777117777777777f10000000000009401
10490010001000100f77777777777117777777777777117777777777f1100010a010001f77777777777117777777777777117777777777f10010001000109411
10490000000000000f77777777777117777777777777117777777777f10000aa7aa0000f77777777777117777777777777117777777777f10000000000009401
10491000100010001f77777777777117777777777777117777777777f1001000a000100f77777777777117777777777777117777777777f11000100010009401
10490000000000000f77777777777117777777777777117777777777f1000000a000000f77777777777117777777777777117777777777f10000000000009401
10490010001000100f77777777777711777777777771177777777777f11000100010001f77777777777711777777777771177777777777f10010001000109411
10490000000000000f77777777777711777777787771177777777777f10000000000000f77777777777711777c77777771177777777777f10000000000009401
10491000100010001f777777777777711a7777887711777777777777f10010001000100f77777777777771177cc777a711777777777777f11000100010009401
10490000000000000f77777777777111aaa778881111777777777777f10000000000000f77777777777111111ccc7aaa11777777777777f10000000000009401
10490010001000100f777777777771777a1188881171777777777777f11000100010001f77777777777177711cccc1a171777777777777f10010001000109411
10490000000000000f77777777777177777888887771111117777777f10000000000000f77777777777177777ccccc7771111117777777f10000000000009401
10491000100010001f77777777777177777788887777777717777777f10010001000100f77777777777177777cccc77777777717777777f11000100010009401
10490000000000000f77777777177177777778887777777717777777f10000000000000f77777777177177777ccc777777777717777777f10000000000009401
10490010001000100f77777771111177777777887777777111777777f11000100010001f77777771111177777cc7777777777111777777f10010001000109411
10490000000000000f77777777177777777777787777777717777777f10000000000000f77777777177777777c77777777777717777777f10000000000009401
10491000100010001f77777777777777777777777777777777777777f10010001000100f77777777777777777777777777777777777777f11000100010009401
10490000000000000f77777777777777777777777777777777777777f10000000000000f77777777777777777777777777777777777777f10000000000009401
10490010001000100f77777777777777777777777777777777777777f11000100010001f77777777777777777777777777777777777777f10010001000109411
10490000000000000f77777777777777777777777777777777777777f10000000000000f77777777777777777777777777777777777777f10000000000009401
10491000100010001f77777777777777777777777777777777777777f10010001000100f77777777777777777777777777777777777777f11000100010009401
10490000000000000f77777777777777777777777777777777777777f10000000000000f77777777777777777777777777777777777777f10000000000009401
104900100010001004ffffffffffffffffffffffffffffffffffffff4110001000100014ffffffffffffffffffffffffffffffffffffff410010001000109411
10490000000000000499999999999999999999999999999999999999410000000000000499999999999999999999999999999999999999410000000000009401
10491000100010001444444444444444444444444444444444444444410010001000100444444444444444444444444444444444444444411000100010009401
10490000000000000011111111111111111111111111111111111111110000000000000011111111111111111111111111111111111111110000000000009401
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111117777777777711111111111109411
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111116111166666666666d11111111111109401
1049111111119111111111ddddddddddddddd1111111111111111111111111111111111111111111111111111111111117166666666666d11119111111109401
104901111119991111d6666666661666666666666666666dd666666666666166666666666666666ddd6666666666666611111111111111111199911111109401
10490111111191111111111111111111111111111111111111111111111111111ddddddddd111111111111111111111111111111111111111119111111109411
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10491111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111aaaaa111111aa11aaa1aaa1a1111111aa1111a1aaa1a11111111aaaaa111111111111111111111111111111109411
1049011111111111111111111111111111aaa11aa11111a1a1a111a1a1a11111111a111a1111a1a1111111aa11aaa11111111111111111111111111111109401
1049111111111111111111111111111111aa111aa11111a1a1aa11aaa1a11111111a111a11aaa1aaa11111aa111aa11111111111111111111111111111109401
1049011111111111111111111111111111aaa11aa11111a1a1a111a1a1a11111111a111a11a111a1a11111aa11aaa11111111111111111111111111111109401
10490111111111111111111111111111111aaaaa111111aaa1aaa1a1a1aaa11111aaa1a111aaa1aaa111111aaaaa111111111111111111111111111111109411
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10491111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111111177177717771177117717771777177711111777171111771717111111111111111111111111111111111109411
10490111111111111111111111111111111111717171717171717171111711171171111111711171117171717111111111111111111111111111111111109401
10491111111111111111111111111111111111717177717771717177711711171177111111771171117171717111111111111111111111111111111111109401
10490111111111111111111111111111111111717171117111717111711711171171111111711171117171777111111111111111111111111111111111109401
10490111111111111111111111111111111111771171117111771177117771171177711111711177717711777111111111111111111111111111111111109411
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10491111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109401
10490111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111109411
1049011111111111111111111111111111111111111111111111aaa11111aaa1a111aaa1a1a11111111111111111111111111111111111111111111111109401
104911111111111111111111111111111111111111111111111111a11111a1a1a111a1a1a1a11111111111111111111111111111111111111111111111109401
10419111111111111111111111111111111111111111111111111a111111aaa1a111aaa1aaa11111111111111111111111111111111111111111111111191401
1041191111111111111111111111111111111111111111111111a1111111a111a111a1a111a11111111111111111111111111111111111111111111111911411
1041119111111111111111111111111111111111111111111111aaa11111a111aaa1a1a1aaa11111111111111111111111111111111111111111111119111401
10411119111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111191111401
10411a11911111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111911a11401
1041aaa119111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111911aaa1411
10411a11119000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000091111a11401
10411111111999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999911111111401
10444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444444401
10100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100010001000100011
11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
__sfx__
00010000286501e050120320e01200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
00020000206302f052365223951200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000200000d3300a322000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000100000c02218040206220000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
000100001963021620296120000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
