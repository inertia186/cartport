"""Play every Feynjong deal through the native PICO-8 input loop."""
import os
from pathlib import Path
import subprocess
import tempfile

from feynjong_deals import cart, packed_cart

source = cart.read_text()
if source != packed_cart(source):
    raise SystemExit("Stale deals. Run python3 -B scripts/feynjong_deals.py")
code, assets = source.split("__gfx__", 1)
helpers = r'''
local keys,prior=0,0
function btn() return keys end
function btnp(i) return keys&~prior&(1<<i)!=0 end
function step(k,n)
 for i=1,n or 1 do
  prior,keys=keys,k
  _update()
 end
end
function tap(k)
 step(k) step(0)
end
local draw_text=center
local labels={}
function center(s,y,c)
 assert(print(s,0,-8)<=112,"cue too wide: "..s)
 labels[s]=y
 draw_text(s,y,c)
end
function show(...)
 labels={}
 _draw() flip()
 for s in all({...}) do assert(labels[s],"missing "..s) end
end
function go(p)
 if pos\10!=p\10 then tap(p<10 and 4 or 8) end
 for i=1,abs(p%10-pos%10) do tap(p<pos and 1 or 2) end
 assert(pos==p,"cursor "..p)
end
local arrows=chr(139,145)
local turn_cue=arrows.." turn first tile"
local turn_keys_cue="x+left/right \f7turn first tile"
local flip_cue="x+up/down \f7flip first tile"
local horizontal="x+up         \f7flip left-right"
local vertical="x+down       \f7flip top-bottom"
local left,right,up,down=1,2,4,8
function ready()
 show("pair ready")
 for k in all({pick,top(board,pos)}) do
  local x,y=xy(k)
  assert(pget(x-11,y)==11 and pget(x+10,y)==11,"green outlines")
  assert(pget(x+8,y-8)==7,"visible tile face")
 end
end
function take(a,b,turns)
 local n=#history
 go(a) tap(16) go(b)
 if turns then
  step(32,8)
  if type(turns)=="number" then
   local n=turns
   turns={}
   for i=1,n do add(turns,right) end
  end
  for dir in all(turns) do
   assert(outcome(top(board,b))!=0,"early match")
   step(32+dir) step(32)
  end
  show("pair ready",mirrors and flip_cue or turn_cue)
  step(0)
 end
 tap(16)
 assert(#history==n+1 and not pick,"pair "..a.." "..b)
 show()
end
function cleared()
 assert(won and not stuck,"clear "..level)
 if level==#deals then
  step(0,7) tap(16)
  show("deal "..level.." complete","z title")
 else
  step(0,10)
  show("z next")
 end
 tap(16)
end
'''
navigation = r'''
-- Keep the native menu registrations and drive the same callbacks here.
local register=menuitem
local menu={}
function menuitem(i,name,action)
 menu[i]=name and {name,action}
 if name then register(i,name,action) else register(i) end
end
_init()
show("opposite flow","z play")
assert(selected==1 and not menu[1] and not menu[2],"fresh title")
for i=1,#deals do
 show(split(deals[i])[1],chr(139).." deal "..i.."/"..#deals.." "..chr(145))
 tap(16)
 assert(level==i and not pick and #history==0,"start "..i)
 assert(menu[1][1]=="restart deal" and menu[2][1]=="deal select","pause choices")
 menu[2][2]()
 step(16) step(0)
 assert(level==0 and selected==i and not menu[1] and not menu[2],"return "..i)
 tap(right)
end
assert(selected==1,"wrap right")
tap(left) show("double emission")
tap(left) tap(left) tap(left) show("crossed wires")
tap(left) tap(left) show("line exchange")
tap(16) show("line exchange")
assert(level==21 and pget(14,11)==13 and pget(94,11)==10,"skipped deals stay gray")
take(1,11,{16})
go(2) tap(16) go(13) step(48) ready()
menu[1][2]()
step(16) step(0)
assert(level==21 and pos==1 and not pick and not compare and not swapped,"restart from preview")
assert(#history==0 and board[1] and board[11] and burst==0,"fresh board")
menu[2][2]()
tap(left) tap(left) tap(16)
take(1,11) show("no pairs")
menu[1][2]()
assert(not stuck and pos==2 and links[22]==23 and moves_left(),"restart dead end")
menu[2][2]()
tap(left) tap(16)
take(1,11,1) take(2,13) take(3,12)
cleared()
show("out of step")
assert(level==19 and solved_count==1 and pget(82,11)==11,"next after jump")
menu[2][2]() tap(left) tap(16)
take(1,11,1) take(2,13) take(3,12)
assert(solved_count==1,"replay counts once")
-- Finish the session with one deal left, even when played out of order.
for i=1,#deals do solved[i]=i!=21 end
solved_count=#deals-1
menu[2][2]() tap(right) tap(right) tap(right) tap(16)
take(1,11,{16}) take(2,13,{16}) take(3,12)
step(0,7) tap(16) show("all deals complete","z title")
step(16,10)
assert(level==0 and selected==1 and solved_count==0,"new campaign waits for release")

-- take() includes one release frame. The last three animation frames accept Z NEXT.
for delay=6,10 do
 deal(1)
 step(0)
 take(1,11) take(2,14) take(4,12) take(3,13)
 step(0,delay-2)
 step(16)
 if delay<10 then
  assert(level==1 and burst==10-delay,"finish the animation")
  step(delay==9 and 16 or 0,10-delay)
 end
 if delay==6 then
  show("z next")
  tap(16)
 end
 assert(level==2 and not pick,"next on frame "..delay)
 if delay==9 then
  step(16,3)
  assert(not pick,"held next cannot pick")
 end
end
'''
basics = r'''
_init()
-- The mirror axes stay fixed to the screen even after a turn.
for f=1,4 do
 for r=0,f==4 and 7 or 3 do
  for dir in all({up,down}) do
   local m=transform(f,r,dir)
   assert(transform(f,m,dir)==r,"double reflection")
   for i=0,7 do
    assert(ray(f,m,i)==ray(f,r,(dir==up and 0 or 4)-i),"mirrored lines")
   end
  end
 end
end
-- The diamond and mirror face have dots. Only the square fills both inner edges.
for r=0,3 do
 for flow=-1,1,2 do
  for face=1,4 do
   slab(32,32,1,true)
   graph(32,32,1,flow*face,r)
   assert((pget(32,32)==1)==(face>=3),"center dot")
   local square=pget(29,32)!=7 and pget(35,32)!=7
   assert(square==(face==2),"square edges")
  end
 end
end
show()
step(16,20)
assert(level==1 and pos==1 and not pick,"fresh z")
show("nothing on top","left or right edge open","z pick")
step(0)
tap(32)
tap(16) go(4) tap(16) show()
assert(pick==1 and flash>0 and #history==0,"same flow")
step(32,8) show()
assert(compare and not fits(4),"compare mismatch")
assert(pget(76,17)==1 and pget(64,29)==1,"round loop")
step(0) go(2) show("blocked","both sides closed","x drop")
assert(labels.blocked==31 and labels["both sides closed"]==39,"blocked header")
local bx,by=xy(2)
local function check_blocked(dx)
 show("blocked","both sides closed","x drop")
 assert(pget(bx+dx-10,by)==8 and pget(bx+dx+9,by)==8,"closed edges")
 assert(pget(bx-22,by-11)==7 and pget(bx+22,by-10)==6,"neighbors unmarked")
end
tap(16) check_blocked(1)
step(0,2) check_blocked(-1)
step(0,9) check_blocked(0)
assert(pos==2 and pick==1 and #history==0 and not free(board,2),"blocked")
step(0,12) show("blocked","both sides closed")
assert(pget(bx-10,by)!=8 and pget(bx+9,by)!=8,"bars clear")
step(32,8) show("blocked - both sides closed")
step(0)
go(14) tap(16)
assert(flash>0 and pick==1,"different lines")
show()
assert(pget(70,22)==10 and pget(77,16)==12,"yellow circle and blue square")
tap(32) tap(16) go(1) step(32,8) show()
assert(pget(70,22)==12 and pget(77,16)==10,"reversed outline colors")
step(0) tap(32) tap(16)
go(11) step(32,7)
assert(not compare,"hold threshold")
step(32) ready()
assert(compare and fits(11),"compare pair")
step(32,14) ready()
step(32) show("preview")
assert(pget(bx-10,by)==11,"preview lights newly free edge")
step(34) step(32)
assert(facing==0 and pos==11,"no turning in tutorial")
step(2)
assert(pos==12 and pick==1 and not compare,"move on x release")
step(0) go(11) step(32,8) ready()
step(16,2)
assert(#history==1 and not pick,"fresh z on x release")
step(0)
assert(free(board,2) and free(board,12),"new column")
show("empty","x undo")
go(2) tap(16) go(1) show("empty","x drop")
tap(16)
assert(pick==2 and #history==1,"empty space keeps selection")
tap(32)
take(2,14)
tap(32) tap(32)
assert(#history==0 and board[1] and board[14],"undo twice")
take(1,11) take(2,14) take(4,12) take(3,13)
cleared()

assert(level==2 and pos==13,"second deal")
show("nothing on top","left or right edge open")
tap(16) go(3) step(32,23) show("preview")
local b=project(23)
assert(pick==33 and fits(23) and not free(board,13),"upper layer")
assert(top(b,3)==3 and top(b,13)==13 and not free(b,3) and not free(b,13),"wedged")
assert(not stuck and #history==0 and board[33],"preview is temporary")
step(0) go(15) step(32,23) show("preview")
assert(fits(15) and free(project(15),14) and not free(board,14),"preview opens b4")
step(0) go(3) tap(16) show()
assert(stuck and not won,"no pairs")
tap(32)
assert(not stuck and board[23] and board[33] and #history==0,"undo trap")
take(13,15) take(1,14) take(5,13) take(2,4) take(3,12) take(3,11)
cleared()

assert(level==3 and moves_left(),"rotation counts as a move")
show("hold x and tap "..arrows,"to turn the first tile")
tap(16) go(11) show("hold x and tap "..arrows,"to turn the first tile")
tap(16) show("hold x+"..turn_cue)
assert(not fits(11) and pick==1,"turn required")
step(34) ready()
assert(compare and facing==1 and pos==11 and fits(11),"quick chord and freeze")
for key in all({36,40,48}) do
 step(key)
 assert(compare and facing==1 and pos==11 and #history==0,"ignore up, down and z in compare")
end
step(16,18)
assert(pick==1 and #history==0,"release x while holding z")
step(0) tap(32)
assert(not pick and not facing,"discard rotation")
take_start=board
tap(16) step(4) step(0)
step(32,8)
show(turn_cue)
for i=1,4 do
 step(34) step(32)
 assert(facing==(1+i)%4 and (fits(1) or false)==(i==3),"reverse order")
end
step(33,24) show("preview",turn_cue)
assert(facing==0 and pos==1 and fits(1),"one counterclockwise turn")
step(16)
assert(#history==1 and not pick,"fresh z after turning")
step(0) tap(32)
assert(board==take_start and angle(11)==1 and angle(1)==0,"restore angles")
go(1) tap(16) go(11) step(32,8) show(turn_cue)
assert(pget(64,5)==10 and pget(88,29)==12,"distinct enlarged line tips")
step(34,24) show("preview",turn_cue)
assert(pget(88,29)==7,"aligned line tips")
assert(facing==1 and fits(11),"one turn per press")
step(33) show("compare")
step(34) ready()
step(32,14) ready()
step(32) show("preview")
step(0) tap(16)
take(2,13)
go(3) tap(16) go(12) step(32,68) ready()
assert(compare and fits(12) and not won,"keep last pair visible")
assert(pget(64,29)==7 and pget(71,22)==7,"dotted diamond")
step(32,4) show()
assert(pget(57,36)==10 and pget(71,36)==12,"flow follows diamond")
step(0) step(16,30)
assert(level==3 and won,"hold through victory")
step(0) cleared()

assert(level==4,"continue past tutorial")
show("half a turn","try turning twice")
tap(16) go(12) step(32,8) show("blocked - both sides closed")
assert(pget(77,16)==10 and pget(64,29)==12,"blue diamond dot inside yellow square")
step(0) tap(32) go(1)
tap(16) go(4) step(32,8) show()
assert(pget(77,16)==7,"square corners before turning")
step(34) step(32) step(34) ready()
assert(pget(77,16)==7,"square corners after turning")
step(32) show()
assert(pget(51,41)==10 and pget(77,41)==12,"flow follows square")
step(0) tap(32)
take(1,4,2) take(2,11) take(3,12) take(13,14)
cleared()

show("the bridge")
assert(free(board,22) and not free(board,23),"span")
go(2) tap(16) go(4) tap(16)
assert(pick==22 and flash>0 and #history==0,"no early reduction")
tap(32)
take(5,1)
assert(stuck,"bridge trap")
tap(32)
take(5,2)
assert(free(board,23) and not free(board,2),"open upper middle")
take(1,3) take(2,11) take(12,15) take(3,4,1) take(14,13) take(4,13)
cleared()

show("pinwheel","try turning either way")
take(1,4,1) take(14,11,1)
for i=4,2,-1 do take(i,i+10,1) end
go(11) tap(16) go(1) step(32,21)
step(33) ready()
step(32) step(34) show("compare")
step(32) step(33) step(32,60) ready()
step(0) show("z try   x drop")
assert(#history==5 and not won,"release keeps final pair")
tap(16)
cleared()

show("switchback")
take(3,1)
assert(stuck,"wrong exit")
tap(32)
take(3,15,1) take(5,14) take(4,1,2) take(2,3,1)
take(2,11,1) take(12,13,2) take(13,1,1) take(14,15,1)
cleared()

show("the vault")
take(1,15,2)
assert(free(board,1) and free(board,15),"uncover both corners")
tap(32)
assert(not free(board,1) and angle(35)==2,"restore turned corner")
take(1,15,2) take(5,11) take(5,14) take(15,4) take(14,12)
take(13,11,1) take(1,13) take(4,3) take(12,2) take(2,3)
assert(#history==10,"both layers")
cleared()
assert(level==9 and mirrors and moves_left(),"continue to reflection")
'''
advanced = r'''
_init()
deal(9)
show("looking glass",turn_keys_cue,horizontal,vertical)
assert(labels[turn_keys_cue]==25 and labels[horizontal]==32 and labels[vertical]==39,"control rows")
tap(16) go(11) step(32,8) show("compare",turn_keys_cue,flip_cue)
assert(labels.compare==105 and labels[turn_keys_cue]==111 and labels[flip_cue]==117,"compare rows")
assert(pget(88,29)==10 and pget(40,29)==12,"mirror mismatch")
for i=1,4 do
 step(34) step(32)
 assert(not fits(11),"rotation cannot reflect")
end
step(36) ready()
assert(facing==4 and pos==11 and board[pick]==4 and pget(40,29)==7,"horizontal flip")
step(36,14) ready()
step(36) show("preview")
step(32) step(36) show("compare")
assert(facing==0,"flip twice")
step(32) step(40) step(32) step(40)
assert(facing==0,"flip twice vertically")
step(32) step(36) step(0) tap(32)
assert(not pick and angle(1)==0,"drop reflection")
take(11,1,{up}) tap(32)
assert(angle(11)==4 and angle(1)==0 and board[11]==-4,"undo reflection")
take(1,11,{up}) take(2,12,{down}) take(3,14) take(4,13)
cleared()

show("kaleidoscope","flip then turn")
tap(16) show(turn_keys_cue,horizontal,vertical)
go(15) step(34) step(36)
assert(facing==7 and not fits(15),"flip uses screen axes")
step(0) tap(32)
take(1,15,{up,right}) take(2,11,1) take(5,14,{left})
take(4,13) take(3,12,{up,right})
cleared()

show("through the glass","which layer opens the row?")
take(2,4)
assert(stuck,"raised pair trap")
tap(32)
assert(board[22] and board[24] and not stuck,"restore raised tiles")
take(2,1,{up,right})
assert(free(board,2) and free(board,23),"open both layers")
take(2,12) take(3,13,{up}) take(3,11,1) take(12,4,{up,right})
take(4,14,{left}) take(13,15,2) take(5,14)
assert(#history==8 and level==11,"through the glass")
cleared()

show("reduction","opposite flow to reduce")
tap(16) go(11) show("circle on second tile","z reduce   hold x preview")
step(32,8) show("reduce - circle on second")
assert(pget(100,38)==8 and pget(100,26)==1,"upright red recipe result")
step(32,14) show("reduce - circle on second")
step(32) show("preview - circle on second")
local rx,ry=xy(11)
assert(pget(rx,ry+4)==8 and pget(rx,ry-8)==1,"preview result at second")
assert(board==initial and board[11]==-2 and #history==0,"no preview mutation")
step(34) show("reduce - circle on second")
step(0) tap(16)
assert(not board[1] and board[11]==1 and free(board,2),"open first space")
take(11,2)
tap(32) assert(board[11]==1 and board[2]==-1,"restore result")
tap(32) assert(board==initial and #history==0,"undo whole reduction")
take(1,11) take(11,2) take(3,12)
cleared()

show("leave a gap")
assert(moves_left(),"only reduction available")
take(11,1) show("no pairs","x undo")
assert(stuck and board[1]==1 and not board[11],"reverse placement")
tap(32)
assert(board==initial and angle(11)==1 and not stuck,"undo rotated square")
tap(16) go(11) step(32,23) show("preview - circle on second")
rx,ry=xy(11)
assert(angle(11)==1 and pget(rx,ry+4)==8 and pget(rx,ry-8)==1,"upright preview on rotated square")
step(0) tap(16)
assert(board[11]==1 and angle(11)==0,"replace rotated square")
take(11,2) take(3,5,{up}) take(4,14,{up}) take(12,13,1)
cleared()

show("cascade")
tap(16) go(14) tap(16) show("same flow")
assert(pick==24 and #history==0,"same flow cannot reduce")
tap(32) go(1) tap(16) go(13) tap(16) show("blocked")
assert(pick==21 and not fits(33) and #history==0,"blocked tile cannot reduce")
tap(32)
take(4,1)
assert(board[21]==1 and not board[24] and top(board,4)==4 and not free(board,1),"upper result")
tap(32)
assert(board==initial and angle(21)==1,"restore stack")
take(4,1) take(4,14,1) take(3,11,{up}) take(3,1,1)
take(1,14,{up}) take(11,13,1) take(2,13)
assert(board[13]==1 and angle(13)==0 and not board[22],"opposite recipe signs")
take(2,12,{down}) take(12,13)
assert(#history==9 and level==14,"cascade")
cleared()

show("interference","shared lines cancel","keep second flow and space")
-- Every nonempty set of attachments is a possible mixed loop.
for mask=1,255 do
 local loop=256+mask
 for r=0,7 do
  local lr=transform(loop,r,4)
  local tb=transform(loop,r,8)
  local cw=transform(loop,r,2)
  for i=0,7 do
   assert(ray(loop,lr,i)==ray(loop,r,-i),"mixed left-right")
   assert(ray(loop,tb,i)==ray(loop,r,4-i),"mixed top-bottom")
   assert(ray(loop,cw,i)==ray(loop,r,i-2),"mixed turn")
  end
  assert(remaining(loop,r,-loop,r)==0,"clear mixed twins")
 end
 for face=1,4 do
  assert(remaining(loop,0,-face,0)==(mask^^rays[face]),"surviving lines")
 end
end
go(11) tap(16) go(1) step(32,23) show("preview - keep second flow")
assert(outcome(1)==324 and board==initial,"reverse keeps red")
step(0) tap(16) show("no pairs","x undo")
assert(stuck and board[1]==324 and not board[11],"reverse dead end")
tap(32) tap(16) go(2) tap(16) show("same flow")
assert(pick==1 and board==initial,"same flow rejects mix")
go(11) show("z mix   hold x preview")
step(32,8) show("mix - keep second flow")
assert(outcome(11)==-324 and pget(105,36)==12 and pget(97,32)==1,"blue horizontal result")
step(32,15) show("preview - keep second flow")
rx,ry=xy(11)
assert(pget(rx,ry+4)==12 and pget(rx-8,ry)==1 and pget(rx,ry-8)==7,"preview horizontal")
step(34) show("mix - keep second flow")
assert(outcome(11)!=-324 and preview_wait==15 and board==initial,"turn changes preview")
step(33) step(0) tap(16)
assert(board[11]==-324 and not board[1] and moves_left(),"first space opens")
tap(16) go(2) step(34) show("mix - keep second flow")
assert(outcome(2)==341,"four surviving lines")
step(32) step(34,30) ready()
assert(outcome(2)==0 and #history==1,"half turn clears symmetric loop")
step(0) tap(16)
cleared()

show("one last line")
go(11) tap(16) go(2) tap(16) show("blocked")
assert(pick==11 and not fits(2),"blocked input")
tap(32) go(1) tap(16)
go(11) tap(16)
assert(board[11]==-352,"left and lower left")
tap(16) go(2) step(36) step(0) tap(16)
assert(board[2]==257 and not board[11],"mirror mixed loop and reuse")
tap(32) tap(32)
assert(board==initial and #history==0,"undo both mixes")
go(1) tap(16) go(11) step(36) step(0) tap(16)
assert(board[11]==-268,"right and lower right")
take(2,11)
assert(board[11]==-257 and angle(11)==0,"single top line")
take(3,13) take(11,12,1)
cleared()

show("cross currents")
take(1,3)
assert(board[23]==-316 and angle(23)==0 and top(board,3)==23,"mix onto turned upper square")
tap(32)
assert(board==initial and angle(23)==1,"undo upper mix")
take(2,3)
assert(board[23]==1 and angle(23)==0 and not board[22],"recipe before interference")
take(1,11,1)
take(3,2)
assert(board[2]==-324 and not board[23] and top(board,3)==3,"mix across layers")
tap(32)
assert(board[23]==1 and board[2]==-3 and top(board,3)==23,"restore covered tile")
take(3,2) take(14,12,{left}) take(13,2) take(4,3,{up})
assert(#history==6 and level==17,"cross currents")
cleared()
assert(level==18,"continue to entanglement")
'''
linked = r'''
_init()
deal(18)
local both="x+left/right \f7turn both stars"
show("entanglement","pink stars turn together",both,flip_cue)
assert(links[1]==2 and links[2]==1 and not free(board,2),"blocked twin")
local sx,sy=xy(2)
assert(pget(sx-8,sy-8)==7 and pget(sx-7,sy-8)==14,"star on blocked tile")
tap(16) go(11) step(34,8) show("pair ready",both)
assert(angle(1)==1 and angle(2)==1 and angles[2]==0,"one shared turn")
assert(pget(sx-4,sy)==8,"blocked arrow turns immediately")
step(32,8) show("preview",both)
assert(pget(sx-7,sy-8)!=14 and pget(sx-4,sy)==8,"preview keeps turn without star")
step(33) show("compare",both)
assert(angle(1)==0 and angle(2)==0 and board==initial,"back out of preview")
step(32) step(33) step(0)
assert(angle(1)==3 and angle(2)==3,"left turn persists on release")
tap(16)
assert(pick==1 and flash>0 and angle(2)==3,"failed pair keeps pending turn")
tap(32)
assert(not pick and angle(1)==0 and angle(2)==0 and #history==0,"drop both")
take(1,11,1)
assert(not links[2] and angle(2)==1 and free(board,2),"survivor keeps turn")
take(2,13) tap(32)
assert(angle(2)==1 and not links[2],"undo later pair")
tap(32)
assert(links[1]==2 and angle(2)==0 and board==initial,"undo relinks")
take(11,1,{left})
assert(not links[2] and angle(2)==0,"unmarked first leaves twin alone")
tap(32)
take(1,11,1) take(2,13) take(3,12)
cleared()

show("out of step",both)
tap(16) go(3) step(34) show("stars stay a turn apart")
assert(angle(22)==1 and angle(23)==2 and not fits(23),"linked target also turns")
step(0) tap(32)
take(1,11) show("no pairs","x undo")
assert(stuck and links[22]==23 and not moves_left(),"linked gap blocks last opening")
tap(32)
assert(moves_left() and links[23]==22,"undo restores alternative")
take(2,11,1) take(1,3,1) take(2,12) take(3,4) take(13,14)
cleared()

show("unified field")
take(4,3)
assert(links[1]==14 and board[23]==1,"unrelated reduction keeps link")
go(1) tap(16) go(14) step(34) step(0) tap(16)
assert(not links[1] and not links[14] and board[14]<-256,"mixed result has no link")
tap(32)
assert(links[14]==1 and angle(14)==3,"undo mixed partners")
go(1) tap(16) go(4) step(36) show("mix - keep second flow",both)
assert(angle(1)==4 and angle(14)==3,"flip first only")
step(34) ready()
assert(angle(1)==5 and angle(14)==0,"turn both after flip")
step(0) tap(16)
assert(angle(14)==0 and not links[14],"turn sets up mix")
take(3,14)
assert(board[14]==-324,"turned diamond makes horizontal loop")
take(2,11) take(3,12) take(13,14)
assert(#history==6 and level==20,"unified field")
cleared()
assert(level==21 and tips,"continue to line exchange")
'''
exchange = r'''
_init()
deal(18)
tap(16) go(11) step(48,8)
assert(compare and not swapped and not fits(11),"no exchange on earlier deals")
step(0)
for n=21,23 do
 deal(n)
 for k,v in pairs(board) do
  for r=0,7 do
   local a,b=tip_pair(k,r)
   assert(a!=b and ray(v,r,a) and ray(v,r,b),"both tips on lines")
   for dir in all({up,down}) do
    local c,d=tip_pair(k,transform(abs(v),r,dir))
    local axis=dir==up and 0 or 4
    assert(c==(axis-a)%8 and d==(axis-b)%8,"tips follow reflection")
   end
  end
 end
end
deal(21)
local swap=16
local cue="x+z \f7swap first tile tips"
show("line exchange","solid to solid","hollow to hollow",cue)
tap(16) show("solid to solid","hollow to hollow",cue)
go(11) tap(16)
show("swap tips",cue)
assert(pick==1 and not fits(11) and board==initial,"wrong tips reject")
step(48,8) ready()
assert(swapped and preview_wait==8,"one swap per press")
assert(pget(34,16)==7 and pget(94,16)==7,"hollow tops")
assert(pget(45,43)==2 and pget(105,43)==2,"solid lower tips")
step(32,8) show("preview")
step(48) show("swap tips")
assert(not swapped and pget(34,16)==2 and pget(94,16)==7,"swap only first")
step(32) step(48) ready()
assert(preview_wait==15,"swap delays preview again")
step(16) step(0)
assert(pick==1 and swapped and fits(11),"holding z on release does not commit")
tap(32)
assert(not pick and not swapped and board==initial,"drop restores tips")
take(11,1,{swap}) tap(32)
assert(board==initial and not swapped and #history==0,"undo exchange")
take(1,11,{swap}) take(2,13,{swap})
go(3) tap(16) go(12) step(32,30) ready()
step(0) tap(16)
cleared()

function exchange_hints(name)
 local start=pos
 show(name,"solid to solid","hollow to hollow",cue)
 tap(16) show(turn_keys_cue,flip_cue,cue)
 assert(labels[turn_keys_cue]==25 and labels[flip_cue]==32 and labels[cue]==39,"exchange control rows")
 go(12) show("blocked","both sides closed")
 go(start) tap(32) show("solid to solid","hollow to hollow",cue)
end
exchange_hints("mirror trade")
take(1,11,{up,right,swap})
go(2) tap(16) go(14) step(32,8) show("check tip positions")
step(48) show("check tip positions")
step(0) tap(32)
take(2,14,{up}) take(3,12,{swap,right}) take(4,13,2)
cleared()

exchange_hints("crossed wires")
take(2,15,{swap}) show("no pairs","x undo")
assert(board[5]==-board[11] and not moves_left(),"incompatible tips block cancellation")
tap(32)
assert(board==initial and moves_left() and top(board,2)==22,"undo restores upper tile")
take(2,5,{swap}) take(3,4,{up,right,swap}) take(3,11)
take(1,2,{right,right,swap}) take(12,15) take(13,14,{right,swap})
assert(#history==6 and level==23,"crossed wires")
cleared()
assert(level==24 and photon and not tips,"continue to photon exchange")
'''
photons = r'''
_init()
deal(24)
local first="x+left/right \f7first tile line"
local second="x+up/down \f7second tile line"
local before="first   \fabefore\f7   second"
local after="first   \fbafter \f7   second"
show("photon exchange","free neighbors trade","same layer  no diagonals")
assert(moves_left() and not angles and not mirrors,"trade is the only opening")
tap(16) go(2) tap(16) show("blocked","both sides closed")
go(3) tap(16) show("trade with a neighbor")
assert(pick==1 and not fits(3) and board==initial,"no distant trade")
go(11) show(first,second,"trade orange lines","z trade   hold x preview")
step(32,8) show(before,first,second)
assert(pget(34,16)==9 and pget(83,43)==9,"outgoing lines")
step(32,15) show(after,"release x then z to trade")
assert(pget(23,43)==9 and pget(94,16)==9,"incoming lines")
assert(board==initial and #history==0,"temporary trade")
step(34,5) show(before)
assert(first_line==1 and second_line==0 and preview_wait==11,"one line per press")
step(32) step(36) step(32) step(33) step(32) step(40)
assert(first_line==0 and second_line==0 and facing==0,"cycle both directions")
step(0) tap(32)
assert(not pick and board==initial and #history==0,"discard trade")
take(11,1)
assert(board[1]==292 and board[11]==321 and not stuck and burst==0,"reverse trade")
tap(32)
assert(board==initial and #history==0,"undo restores both")
take(1,11) take(1,3) take(11,13) take(2,12)
cleared()

show("split decision")
tap(16) go(11)
assert(offered(board[1],board[11],0)==4,"shared top stays put")
tap(16)
assert(board[1]==289 and board[11]==-261,"keep opposite flows")
tap(32)
go(1) tap(16) go(2) step(36) step(32,15) show(after)
step(0) go(4)
assert(second_line==0 and not fits(4),"moving resets choice")
go(2) step(40) step(0) show(first,second)
tap(16)
assert(board[1]==324 and board[2]==289,"release keeps chosen second line")
take(2,11) take(4,5) take(4,12) take(1,13) take(5,14)
cleared()

show("double emission")
assert(not neighbors(11,21) and not neighbors(1,12),"no cross-layer or diagonal trades")
take(2,1) show("no pairs","x undo")
assert(stuck and not moves_left(),"same lines cannot trade")
tap(32)
assert(board==initial and top(board,2)==22 and moves_left(),"undo raised trap")
take(1,11) take(11,14)
go(2) tap(16) go(12) step(36) step(0) tap(16)
assert(board[22]==292 and board[32]==-265 and board[2]==-292 and board[12]==321,"upper trade only")
tap(32)
assert(board[22]==261 and board[32]==-296,"undo upper trade")
go(2) tap(16) go(12) step(36) step(0) tap(16)
take(1,2) take(13,12) take(4,12) take(2,3)
assert(level==#deals and #history==7,"last deal")
cleared()
assert(level==0 and selected==26 and solved_count==3,"partial run returns to deal 26")
'''
finish = r'''
printh("FEYNJONG PASS")
_init=nil _update=nil _draw=nil
'''

# Keep each instrumented cartridge below PICO-8's 8192-token limit.
def run(cart, checks):
    cart.write_text(code + helpers + checks + finish + "__gfx__" + assets)
    result = subprocess.run(
        [os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8"), "-x", cart],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, errors="backslashreplace", timeout=20,
    )
    print(result.stdout, end="")
    if result.returncode or "FEYNJONG PASS" not in result.stdout:
        raise SystemExit("Feynjong checks failed")

with tempfile.TemporaryDirectory(prefix="feynjong-") as tmp:
    run(Path(tmp) / "navigation.p8", navigation)
    run(Path(tmp) / "basics.p8", basics)
    run(Path(tmp) / "advanced.p8", advanced)
    run(Path(tmp) / "linked.p8", linked)
    run(Path(tmp) / "exchange.p8", exchange)
    run(Path(tmp) / "photons.p8", photons)
