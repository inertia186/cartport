"""Render repeatable Oubliette art proofs using PICO-8's own framebuffer."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
from pico8_check_cart import check_cart

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cart", type=Path, default=root / "pico8/oubliette/oubliette.p8")
parser.add_argument("--output", type=Path, default=root / "game-specs/oubliette/visual-proof/pass-2")
parser.add_argument("--layouts", action="store_true", help="Render generated top-down layouts instead of fixed encounter scenes")
parser.add_argument("--scenes", nargs="+", help="Render only these named scenes")
parser.add_argument("--idle-frames", nargs="+", type=int, choices=range(16),
                    help="Capture selected poses from the two-second idle loop at 8 Hz")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
source = args.cart.read_text()
setup = '''
_init()
srand(7)
new_run()
fill_map()
px=5 py=10 dir=1
for y=4,10 do set_cell(5,y,tiles.floor) end
mons={} items={}
msg="you step into the damp hall."
msg_t=999
'''
scenes = {name: f"theme={i}" for i, name in enumerate(("crypt", "moss", "brick", "pit"), 1)}
for i, name in enumerate(("rat", "slime", "bat", "skeleton", "goblin", "wraith"), 1):
    scenes[name] = f'mons={{{{x=5,y=9,t={i},hp=8,mhp=8,elite=false}}}}\nmsg="{name} blocks the way."'
scenes["junction"] = "set_cell(4,9,tiles.floor) set_cell(6,8,tiles.floor)"
scenes["walk-feedback"] = "walk(1)"
scenes["turn-feedback"] = "turn_right()"
scenes["hit-feedback"] = 'mons={{x=5,y=9,t=1,hp=100,mhp=100,atk=2,wake=0}} hit_monster(mons[1],1)'
bat_flank = '''
set_cell(4,10,tiles.floor)
hp=16
mons={{x=4,y=10,t=3,hp=6,mhp=6,atk=2,wake=0}}
local original_rnd=rnd
rnd=function(n) return n and 1 or .99 end
'''
scenes["eat-flanked"] = bat_flank + 'eat_food() rnd=original_rnd'
scenes["level-flanked"] = bat_flank + '''
xp=6
add(mons,{x=5,y=9,t=2,hp=1,mhp=7,atk=2,wake=0})
walk(1)
rnd=original_rnd
'''
scenes["gold-flanked"] = bat_flank + '''
floor_n=5 lvl=5 maxhp=46 xp=38 gold=15
add(mons,{x=5,y=9,t=5,hp=1,mhp=15,atk=5,wake=0})
walk(1)
rnd=original_rnd
'''
scenes["shield-feedback"] = 'shield_t=45 shield_loss=2 msg="slime flanks -4"'
scenes["controls"] = 'msg_t=0'
scenes["hint-melee"] = scenes["rat"] + ' msg_t=0'
scenes["hint-throw"] = scenes["hint-melee"] + ' notches=2'
blade = 'floor_n=8 theme=4 lvl=14 atk=17 hp=91 maxhp=91 notches=2 keys=1 msg_t=0 '
scenes["blade-throw"] = blade + 'mons={{x=5,y=9,t=5,hp=18,mhp=18,elite=false}}'
scenes["hint-grate"] = 'set_cell(5,9,tiles.grate) msg_t=0'
scenes["hint-potion"] = 'hp=16 msg_t=0 open_actions() action_index=3'
for name, roll in (("fire", 0), ("frost", 6), ("healing", 10), ("glass", 14)):
    scenes[f"potion-{name}"] = f'''
rooms={{{{x=4,y=8,w=3,h=4}}}}
for y=8,11 do for x=4,6 do set_cell(x,y,tiles.floor) end end
hp=12
mons={{{{x=5,y=9,t=4,hp=9,mhp=9,atk=3,wake=0}},
       {{x=5,y=11,t=1,hp=5,mhp=5,atk=1,wake=0}}}}
local original_rnd=rnd
rnd=function(n) if n==16 then return {roll} end return original_rnd(n) end
throw_potion()
rnd=original_rnd
'''
for name, roll in (("long", 14), ("short", 15)):
    scenes[f"potion-{name}"] = f'''
floor_n=8 keys=1
local original_rnd=rnd
rnd=function() return {roll} end
throw_potion()
rnd=original_rnd
inspect_grate() state="play" use_lock_key()
'''
scenes["hint-eat"] = bat_flank + 'rnd=original_rnd msg_t=0 open_actions() action_index=2'
scenes["adjacent-wall"] = "set_cell(5,9,tiles.wall)"
scenes["wall-one-step-away"] = "set_cell(5,8,tiles.wall)"
scenes["passage-beside-player"] = "set_cell(4,10,tiles.floor)"
scenes["passage-one-step-ahead"] = "set_cell(4,9,tiles.floor)"
for depth, name in ((1,"near"),(2,"middle"),(3,"far")):
    scenes[f"grate-{name}"] = f'set_cell(5,{10-depth},tiles.grate) msg="locked grate"'
scenes["grate-menu"] = 'keys=2 set_cell(5,9,tiles.grate) use_z()'
scenes["grate-menu-break"] = 'set_cell(5,9,tiles.grate) use_z() action_index=2'
scenes["arrival-first"] = 'srand(7) new_run()'
scenes["arrival-second"] = 'floor_n=2 srand(9) new_floor()'
for distance in (0,1,2):
    scenes[f"shaft-{distance}"] = f'for x=3,7 do for y=7,11 do set_cell(x,y,tiles.floor) end end arrival={{x=5,y=9}} py={9+distance} msg="open shaft overhead"'
for depth, name in ((1, "near"), (2, "middle"), (3, "far")):
    scenes[f"chest-{name}"] = f'items={{{{x=5,y={10-depth},t=7}}}} msg="locked chest"'
for name, keys, choice in (("key", 2, 1), ("no-key", 0, 1), ("break", 0, 2), ("leave", 2, 3)):
    scenes[f"chest-menu-{name}"] = f'keys={keys} items={{{{x=5,y=9,t=7}}}} open_actions(items[1]) action_index={choice}'
attacked = '''
items={{x=5,y=10,t=7}}
open_actions(items[1]) action_index=2
local original_rnd=rnd
rnd=function(n) return (n or 1)*.5 end
state="play" break_lock()
rnd=original_rnd
'''
scenes["chest-menu-attacked"] = 'mons={{x=5,y=9,t=1,hp=8,mhp=8,atk=4,wake=0}}' + attacked
scenes["lock-shield-loss"] = 'def=1 mons={{x=5,y=9,t=6,hp=14,mhp=14,atk=8,wake=0}}' + attacked
scenes["lock-notches"] = 'notches=2 items={{x=5,y=9,t=7}} open_actions(items[1]) action_index=2'
scenes["blade-lock"] = blade + 'items={{x=5,y=9,t=7}} open_actions(items[1]) action_index=2'
scenes["lock-notch-lost"] = scenes["lock-notches"] + '''
local original_rnd=rnd
rnd=function() return .2 end
state="play" break_lock()
rnd=original_rnd
'''
for depth, name in ((1, "near"), (2, "middle"), (3, "far")):
    scenes[f"prisoner-{name}"] = f'''
set_cell(5,{10-depth},tiles.wall)
prisoner={{x=5,y={10-depth},key=id(5,{10-depth})*2+1,trader=true,t=4,name="blade notch",price=30}}
msg="a face behind the bars."
'''
scenes["prisoner-offer"] = scenes["prisoner-near"] + 'gold=42 use_z()'
scenes["prisoner-poor"] = scenes["prisoner-near"] + 'gold=0 use_z() state="play" buy_prisoner_item()'
scenes["prisoner-sold"] = scenes["prisoner-near"] + 'gold=42 use_z() state="play" buy_prisoner_item() use_z()'
scenes["shield-purchase"] = '''
fill_map() px=9 py=9 dir=1 gold=30 def=0 hp=26
for x=8,10 do for y=9,10 do set_cell(x,y,tiles.floor) end end
prisoner={x=9,y=8,key=id(9,8)*2+1,trader=true,t=5,name="shield",price=30}
mons={{x=8,y=9,t=1,hp=5,mhp=5,atk=1,wake=0},
 {x=10,y=9,t=2,hp=7,mhp=7,atk=2,wake=0}}
open_actions(prisoner)
srand(7) state="play" buy_prisoner_item()
'''
scenes["prisoner-side"] = '''
set_cell(4,9,tiles.wall)
prisoner={x=4,y=9,key=id(4,9)*2,trader=true,t=4,name="blade notch",price=30}
msg="a door in the side wall."
'''
scenes["prisoner-generated"] = '''
srand(1) new_run()
while not prisoner do new_run() end
for i=1,4 do
 local v=dirs[i]
 if open_cell(prisoner.x+v[1],prisoner.y+v[2]) then
  px=prisoner.x+v[1] py=prisoner.y+v[2] dir=(i+1)%4+1
  break
 end
end
msg="a door off the beaten path."
'''
scenes["elite"] = 'mons={{x=5,y=8,t=4,hp=4,mhp=8,elite=true}}'
for mass in (2, 3, 4):
    scenes[f"slime-x{mass}"] = f'mons={{{{x=5,y=9,t=2,hp={7*mass},mhp={7*mass},atk={2*mass},mass={mass},wake=0}}}} msg="slimes combine x{mass}"'
scenes["slime-merge"] = '''
set_cell(6,9,tiles.floor)
mons={{x=5,y=9,t=2,hp=4,mhp=7,atk=2,wake=0},
 {x=6,y=9,t=2,hp=7,mhp=7,atk=2,wake=0}}
listen_turn()
'''
scenes["rest-in-pieces"] = 'hp=1 mons={{x=5,y=9,t=1,hp=8,mhp=8,atk=4,wake=0}} listen_turn()'
scenes["death"] = 'hp=1 mons={{x=5,y=9,t=1,hp=8,mhp=8,atk=4,wake=0}} turn_right()'
scenes["actions-food"] = 'hp=10 open_actions() action_index=2'
scenes["actions-listen"] = 'hp=10 open_actions()'
scenes["actions-rat"] = scenes["rat"] + ' open_actions()'
scenes["listen-right"] = '''
for x=6,8 do set_cell(x,10,tiles.floor) end
mons={{x=8,y=10,t=1,hp=5,mhp=5,atk=1,wake=0}}
listen_turn()
'''
scenes["listen-quiet"] = 'listen_turn()'
scenes["actions-no-food"] = 'food=0 open_actions()'
scenes["actions-full-health"] = 'open_actions() action_index=2'
scenes["actions-idle"] = 'msg_t=0 open_actions()'
scenes["title"] = ""
scenes["title-flame"] = "torch_frame=1"
scenes["hud-counts"] = 'hp=126 maxhp=131 xp=999 lvl=100 floor_n=100 notches=12 def=9 food=10 pots=8 keys=99 gold=123 msg="chest opens. blade notches +1 and 12 gold."'
for kind, name in enumerate(("potion", "key", "coin", "notch", "shield", "ration"), 1):
    scenes[f"item-{name}"] = f'items={{{{x=5,y=9,t={kind}}}}}'
scenes["wide-room"] = 'for y=7,10 do for x=3,7 do set_cell(x,y,tiles.floor) end end'
for index, name in enumerate(("skulls", "ice", "moss", "sarcophagus", "cell", "window")):
    scenes[f"landmark-{name}"] = f"""
for y=9,11 do for x=4,6 do set_cell(x,y,tiles.floor) end end
set_cell(5,8,tiles.wall)
marks[id(5,8)*2+1]={index}
msg_t=0
"""
scenes["landmark-skulls-near"] = scenes["landmark-skulls"] + "py=9"
scenes["landmark-side"] = scenes["landmark-window"] + "py=9 px=4 dir=2"
scenes["landmark-window-near"] = scenes["landmark-window"] + "py=9"
scenes["landmark-window-far"] = scenes["landmark-window"] + "py=11"
scenes["landmark-entry"] = """
srand(1) new_run()
local r=rooms[2]
px=r.x py=r.y+1 dir=2
mons={} items={} msg_t=0
"""
scenes["trail-hall"] = '''
for i=1,4 do walk(1) end
turn_right() turn_right()
motion_t=0 msg_t=0
'''
scenes["trail-fork"] = '''
for x=2,8 do set_cell(x,9,tiles.floor) end
px=2 py=9 dir=2
for i=1,3 do walk(1) end
turn_right() walk(1) turn_right() turn_right()
motion_t=0 msg_t=0
'''
scenes["trail-retreat"] = 'for i=1,4 do walk(1) end walk(-1) motion_t=0 msg_t=0'
scenes["trail-room"] = scenes["wide-room"] + '''
px=3 py=9 dir=2
for i=1,4 do walk(1) end
turn_left() walk(1) turn_left() walk(1) walk(1)
turn_left() walk(1) walk(1) turn_left() turn_left()
motion_t=0 msg_t=0
'''
for material in ("moss", "brick", "pit"):
    scenes[f"trail-{material}"] = scenes[material] + "\n" + scenes["trail-hall"]
scenes["long-hall"] = 'for y=1,10 do set_cell(5,y,tiles.floor) end'
for depth, name in ((4, "far"), (3, "transition"), (2, "medium")):
    scenes[f"detail-{name}"] = f'''
for y=6,10 do for x=3,7 do set_cell(x,y,tiles.floor) end end
py={5+depth} dir=1
msg="stone ahead."
'''
scenes["room-corner"] = '''
for y=5,10 do
 for x=4,8 do set_cell(x,y,tiles.floor) end
end
for y=5,8 do
 for x=6,8 do set_cell(x,y,tiles.wall) end
end
msg="stone has depth."
'''
# Keep the same camera and interaction fixtures when checking material contrast.
for material, scene in (("moss", "grate-near"), ("moss", "slime"), ("brick", "prisoner-middle"),
                        ("brick", "chest-near"), ("pit", "wraith"), ("pit", "junction"),
                        ("pit", "bat"), ("brick", "goblin"), ("moss", "slime-x3")):
    scenes[f"{material}-{scene}"] = scenes[material] + "\n" + scenes[scene]
scenes["bestiary"] = '''
_draw=function()
 cls(0)
 print("oubliette / bestiary",25,4,13)
 for i=1,6 do
  local x=2+(i-1)%3*42
  local y=16+flr((i-1)/3)*53
  panel(x,y,x+39,y+49,0,5)
  local id=monster_pose and monster_pose(i,idle_frame) or mon_spr[i]
  draw_sprite(id,x+4,y+3,32,32,false)
  print(mon_db[i].n,x+7,y+39,6)
 end
 pal(1,129,1) pal(2,133,1) pal(3,131,1)
end
'''
if args.layouts:
    scenes = {}
    for seed in (1, 7, 19, 42):
        scenes[f"layout-{seed}"] = f'srand({seed}) new_run()\n' + '''
_draw=function()
 cls(0)
 print("oubliette / architecture",17,4,13)
 for y=0,mh-1 do
  for x=0,mw-1 do
   local c=cell(x,y)==tiles.wall and 5 or 1
   if cell(x,y)==tiles.grate then c=10 end
   if x==1 and y==1 then c=11 end
   rectfill(16+x*5,15+y*5,20+x*5,19+y*5,c)
  end
 end
 print("green: shaft  gold: grate",13,116,6)
end
'''
    scenes["entrance-7"] = "srand(7) new_run()"
if args.scenes:
    unknown = set(args.scenes) - scenes.keys()
    if unknown:
        parser.error("Unknown scenes: " + ", ".join(sorted(unknown)))
    scenes = {name: scenes[name] for name in args.scenes}
if args.idle_frames:
    scenes = {f"{name}-{frame:02}": f"{scene}\nidle_frame={frame}"
              for name, scene in scenes.items() for frame in args.idle_frames}
with tempfile.TemporaryDirectory(prefix="oubliette-art-") as tmp:
    for name, scene in scenes.items():
        fixture = ("_init()\n" if name.startswith("title") else setup) + scene + '''
view_dirty=true
_draw()
flip()
view_dirty=true
_draw()
printh("warm draw cpu "..stat(1))
flip()
extcmd("screen",4)
_init=nil _draw=nil _update60=nil
'''
        cart = Path(tmp) / f"{name}.p8"
        cart.write_text(check_cart(source, fixture))
        result = subprocess.run(
            ["/Applications/PICO-8.app/Contents/MacOS/pico8", "-desktop", tmp, "-x", str(cart)],
            capture_output=True, text=True, timeout=15,
        )
        image = Path(tmp) / f"{name}_0.png"
        if result.returncode or not image.exists():
            raise RuntimeError(result.stdout + result.stderr)
        shutil.copyfile(image, args.output / f"{name}.png")
        print(name + ": " + result.stdout.strip().splitlines()[-1])
