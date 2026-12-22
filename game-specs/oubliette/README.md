# Oubliette

Oubliette is Cartport slot 03: a PICO-8-first, turn-by-turn first-person dungeon crawler.

## Design target

- Small top strip: title, level, floor, and heading.
- Center: full-width first-person dungeon view with its own palette, rows 8–91.
- Bottom: HP/XP, six inventory icons, and two message lines. Control hints appear when the message expires.
- Loop: explore a generated labyrinth, fight monsters, collect supplies, unlock an oubliette grate, descend, repeat.

## Controls

- Left/right: turn 90 degrees in place, spending one turn. Enemies may approach or attack after each rotation; turning around costs two turns.
- Up: move forward or bump/attack a monster.
- Down: step backward. An enemy behind you blocks retreat without taking damage; the attempt still spends a turn and enemies act.
- Z: inspect the grate underfoot, otherwise throw one blade notch at the first enemy straight ahead within four tiles. Walls stop targeting. Without notches, attack an adjacent enemy. When no attack occurs, inspect a grate in front or a chest underfoot/in front, or pick up another item in front.
- **X then Z** listens. **X, Down, Z** eats if you have food. X always opens the menu with Listen selected. Up/down changes the selection, Z confirms, and X cancels. Only confirming costs a turn. Movement and attacks pause while the menu is open.
- **X, Up, Z** throws an [unlabeled potion](#unlabeled-potions) at your feet if you have one. Check the selection before confirming. Empty supplies disappear from the menu.
- Eat appears when you have food. It consumes one ration and heals up to `2 + level` HP when safe. At full health, it keeps the ration. An adjacent living enemy prevents eating; the turn is spent and enemies act, but no ration is consumed.
- Listen is always available. It costs one turn and leaves your food intact. Before enemies act, you hear the nearest living creature up to six tiles away along a straight, open passage. Walls and corners block the clue. Equal distances favor right, behind, left, then ahead. If nothing is in earshot, the message reads "silence." The clue stays visible above the enemy response.
- Listen uses text. Rats scratch, slimes make wet slaps, bats beat their wings, skeletons rattle, goblins scuff their boots, and wraiths whisper. Directions are relative to your current heading.
- Reaching a chest opens a prompt with **Use a key**, **Break the lock**, and **Leave**, using the same up/down, Z, and X controls. Arrival costs the normal movement turn; inspecting with Z, navigating, leaving, and canceling are free. Leaving keeps the chest available to inspect again.
- Use a key consumes one key and opens the chest, spending one turn. With no keys, the option explains that and spends nothing. Break the lock has a 10% base success chance plus 5 percentage points per held blade notch, capped at 75%, and never consumes a key. Each attempt independently has a 25% chance to break one held notch, whether the lock opens or holds; success uses the notch count before that loss. With zero notches, attempts retain the 10% chance and cannot lose a notch. The menu shows the current odds, and losses add `notch -1` to the result message. Every attempt, successful or failed, gives enemies one turn. Failure keeps the prompt open for another choice if the player survives; success gives the usual chest loot and closes it.
- Grates use the same key, lock-breaking, and leave choices. Stepping onto one costs a movement turn and opens the prompt; Z inspection is free. A successful unlock gives enemies on the current floor their turn before descent. Surviving players drop to the next floor and recover up to four HP. Fatal attempts cannot escape or recover by descending. Grates grant no chest loot.
- Each floor with a suitable hiding place has an 80% chance of one fellow prisoner. His wooden door has a barred viewing slot and occupies a solid wall beside a secluded corner, away from the entrance. The game never tells you whether you missed a door or there was nobody to find.
- Face the door and press Z or walk forward to talk for free. The prisoner offers one randomly chosen item per floor. A ration costs 10 gold, a potion 18, an iron key 25, and a blade notch or shield 30. Buying gives enemies a turn and leaves the prisoner sold out. Browsing, leaving, and an unaffordable purchase are free. Keys and lock-breaking do not apply to his door.
- Dying on an Eat or Listen turn unlocks the joke death-screen achievement **Rest in Pieces**. Surviving that action and dying on a later turn does not count.
- An adjacent enemy outside the cell you face deals +1 damage after defense, including side and rear attacks. The message says "flanks" when this bonus applies. Turning toward an enemy protects you from that enemy's bonus on the ensuing enemy turn.
- Each enemy hit can break one shield point after defense protects against that hit: rat 5%, bat 10%, skeleton 20%, goblin 30%, wraith 40%. Each attack-strength point above the species base adds 5 percentage points; elites add 10, capped at 75%. Slimes always have 0% chance, including merged and elite slimes. Breakage applies to the displayed defense total, including level-up bonuses, and the hit message adds `shield -1`. Each attacker rolls separately; defense cannot fall below zero.

## Unlabeled potions

Open the X menu and press Up to wrap from Listen to
[Potion](visual-proof/hints/hint-potion.png). Confirm with Z to smash a
bottle, even at full health or surrounded. It costs one turn. Each bottle
rolls its effect when it breaks. You can count on a ration when it's safe
to eat. You can't count on a potion to heal you.

<details>
<summary>Playtest spoilers and effect odds</summary>

| Chance | Effect |
| --- | --- |
| 37.5% | [Fire](visual-proof/potions/potion-fire.png) deals 5 plus the floor number in damage to each foe. Kills give the usual rewards before survivors act. |
| 25% | [Frost](visual-proof/potions/potion-frost.png) stops affected enemies for the throw and the next turn. A blue outline marks frozen creatures. |
| 25% | [Healing](visual-proof/potions/potion-healing.png) restores up to 11 HP before enemies act. |
| 12.5% | [Nothing happens](visual-proof/potions/potion-glass.png) until the next successful descent. |

Fire and frost reach every living enemy in the room, including those
behind you. In a passage they reach only the four adjacent squares.

Each hidden effect shifts the next grate's destination two floors deeper
or two floors shallower with equal odds. A single shift takes you
[three floors down](visual-proof/potions/potion-long.png) or
[one floor up](visual-proof/potions/potion-short.png). On F1 each shift
goes deeper.

Shifts stack until you land. From F8, two deeper shifts take you to F13,
two shallower shifts take you to F5, and one of each gives you an ordinary
fall to F9. Other potions and failed lock attempts leave the total alone.
The game applies the F1 limit only when you drop through the grate. There
is no limit on how far down you can fall. Landing generates a fresh floor
and clears the effect. Starting a new run also clears it.

Regenerate the captures from the Cartport root with

```sh
python3 -B scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/potions \
  --scenes potion-fire potion-frost potion-healing potion-glass potion-long potion-short
```

</details>

## Blade notches and keys

Each blade notch adds one point of melee damage. At **player level 7**,
the first notch also unlocks that level's attack point. At **level 10**,
the second notch does the same. These bonuses follow the blade you hold
now. You can gain them back even if you leveled up with an empty blade.

At level 14, for example, a melee hit against a regular goblin deals
14–17 damage with no notches, 16–19 with one and 18–21 with two.
That goblin has 18 HP on floor 8. Keeping both notches guarantees a kill
before it can hit back.

Watch for `-2 atk` when you [throw a shard](visual-proof/hints/blade-throw.png)
or [try to break a lock](visual-proof/hints/blade-lock.png). That's the
melee damage you'll lose if you spend or break a notch. A key opens the
lock without risking the blade. You can always try to break a lock with
no notches left.

## Gold rewards

On the first two floors, look for loose coins (5–16 gold) and locked
chests (14–35 gold plus a potion, blade notch or shield point). Opening a
chest could pay for a prisoner's offer, but spending your last key means
risking the grate.

The chest message shows the item you found and any notch you broke on
the lock. If you see `chest 35g +1 notch / notch -1`, the chest replaced
the broken notch. If the blade held, you keep the extra notch.

Deeper down, goblins carry 2–5 gold. Half of skeletons carry 1–2 gold.
Rats, slimes, bats and wraiths carry none. Every kill still earns XP.
Only goblins can drop a potion, with a 14% chance. When you find coins on
an enemy, the kill message shows how much you collected.

## Enemy pursuit

**A visible enemy can stay out of reach.** Movement, turning and Listen
give enemies time to act. Seeing a monster on screen adds no reason for
it to approach. For example, a rat three squares ahead and one to the
right can remain there while you turn or listen. Step closer and it
can start hunting.

On each enemy turn, slimes first get their usual chance to combine.
Otherwise each living monster responds to the player's current position.

- An adjacent monster attacks.
- In the same row or column, a monster can hunt up to six squares away
  along a passage clear of walls.
- Off that line, it hunts only within three steps, counting horizontal
  and vertical distance together. This proximity check ignores corners.
- A hunting monster tries one step along the larger gap, choosing randomly
  on a tie. A wall or another monster can block the step.
- Outside those conditions, an alert monster tries a random step. An
  idle monster has an 8% chance to try one. Either can wander into your path.

A shard throw costs one turn and one blade notch, deals one damage and
alerts a surviving target. The throw already requires a clear shot within
four squares, so the target can usually close in on that same turn. A
monster in that passage could also advance while you listen. The hit
gives it no extra move and sends no alarm to the rest of the room.

## Breadcrumbs

Look for dusty bootprints when you [turn back](visual-proof/breadcrumbs/trail-hall.png)
or reach a [junction](visual-proof/breadcrumbs/trail-fork.png). They show
where you've walked on this floor. The toes point in the direction you
last traveled into that square. Turning in place leaves the prints alone.
Walking over them again updates their direction, even when backing up.

Only successful steps leave tracks. The first step also marks the starting
square. Prints fade with distance, disappear beyond three tiles, and leave
grates clear. Descending or starting a new run clears the trail.

Regenerate the native captures from the Cartport root with

```sh
python3 -B scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/breadcrumbs \
  --scenes trail-hall trail-fork trail-retreat trail-room trail-moss trail-brick trail-pit
```

## Room landmarks

Three rooms on each floor have distinct landmarks. The first floor has
[three skulls](visual-proof/landmarks/landmark-skulls.png),
[hanging ice](visual-proof/landmarks/landmark-ice.png) and
[moss](visual-proof/landmarks/landmark-moss.png). Each floor rotates one
out and one in. Look for a [stone sarcophagus](visual-proof/landmarks/landmark-sarcophagus.png),
a [boarded cell](visual-proof/landmarks/landmark-cell.png) and a
[barred window](visual-proof/landmarks/landmark-window-near.png) on later floors.
The window looks into an unreachable passage deeper in the prison. Its
torch and steps are part of the wall art. All six landmarks behave like
solid stone. A prisoner's door still shows a face and a brass latch.

Each landmark [faces the passage](visual-proof/landmarks/landmark-entry.png)
that first connected its room to the maze. The generator uses the second,
fourth and sixth rooms in construction order. It leaves the passage mouth
clear and moves the landmark to the other end of the wall if a prisoner
already occupies that spot. Turning or returning from another entrance
leaves the landmark in place. Placement uses no random draws.

After editing the source sprites, run `python3 -B scripts/oubliette-landmarks.py`.
The [generator](../../scripts/oubliette-landmarks.py) packs the artwork into
the two lighting buffers. Startup copies the six decorations and the
prisoner door to a separate sprite sheet at `0x8000` before lighting reuses
the buffers. To reproduce the native views, run

```sh
python3 -B scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/landmarks \
  --scenes landmark-skulls landmark-ice landmark-moss landmark-sarcophagus landmark-cell \
  landmark-window landmark-window-near landmark-window-far landmark-skulls-near landmark-side landmark-entry
```

## Contextual hints

After the turn results fade, the bottom two lines show the controls and
their turn cost. In an [empty passage](visual-proof/hints/controls.png),
the reminder explains that enemies act when you step or turn.

Face an adjacent enemy and [Up or Z attacks](visual-proof/hints/hint-melee.png).
If you have a blade notch, [Z throws it](visual-proof/hints/hint-throw.png)
and Up still attacks in melee. Use the X menu for potions. Talking and inspecting a chest or
[grate](visual-proof/hints/hint-grate.png) are free.

Select Eat to see how much HP you'll recover. If a living enemy is next
to you, even behind you, [Eat warns you](visual-proof/hints/hint-eat.png)
before you confirm. X backs out for free. Confirming still gives enemies
a turn even when you can't eat.

```sh
python3 -B scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/hints \
  --scenes controls hint-melee hint-throw hint-grate hint-potion hint-eat blade-lock blade-throw
```

## Turn feedback

The upper message line shows what your action did. A kill that earns a
level shows both results together. The lower line marks the enemy response
with a red `!`. One attacker shows its name, hit or flank, and damage.
Several attackers show their count and combined damage. Damage takes
priority over a slime merge. Shield loss appears alongside the hit and on
the shield badge. Both lines expire together.

See the native captures for [Eat in combat](visual-proof/turn-feedback/eat-flanked.png),
[a kill and level-up](visual-proof/turn-feedback/level-flanked.png),
[a goblin's gold and level-up](visual-proof/turn-feedback/gold-flanked.png),
[a shield purchase](visual-proof/turn-feedback/shield-purchase.png) and
[a failed lock attempt](visual-proof/turn-feedback/lock-shield-loss.png).
Regenerate them from the Cartport root with

```sh
python3 -B scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/turn-feedback \
  --scenes eat-flanked level-flanked gold-flanked shield-purchase lock-shield-loss
```

## Glow-up build

### Title and interface (2026-12-12)

![Torchlit entrance](visual-proof/interface/title.png)

The title screen pairs a cloaked traveler and a barred arch with the dungeon's
two-frame torch animation. During play, the level, floor and heading sit above
the same 126×84 view. The red HP and blue XP bars leave a visible pixel for
any positive amount. Six new 8×8 icons identify both loose items and supplies
in the HUD. Counts show through 999, then display `+++`.

The [action strip](visual-proof/interface/actions-rat.png) sits above the
corridor. It highlights the selected action in gold, explains its effect
and warns in yellow that enemies get a turn. Without food or potions,
only Listen and the confirm and cancel controls appear. Lock and trade prompts keep their
supply counts in the header. The lock prompt leaves room for shield loss
and the result of the attempt.
Both death screens keep the final stats visible. Only exploration shows the
movement shortcuts when a message expires.

The [new captures](visual-proof/interface/) and [previous captures](visual-proof/interface/before/)
compare the same scenes with the creature pass as the baseline. The shield
loss scene uses a failed lock attempt followed by a wraith attack. To
regenerate the current captures, run

```sh
python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/interface \
  --scenes title arrival-first controls hud-counts item-ration actions-food actions-idle actions-rat \
  lock-notches lock-shield-loss prisoner-offer rest-in-pieces
```

### Creature motion (2026-12-12)

![Six encounters in the dungeon](visual-proof/creatures/idle.gif)

The slime compresses and sheds a droplet, the wraith rises and reaches, and
the bat spreads its wings between strokes. The rat sniffs, the skeleton
shifts its jaw and shield, and the goblin crouches. Each pose is a 16×16
drawing. A dark edge separates ordinary creatures from the walls. Elites
keep their red outline and gold marks. Shadows stay on the floor and health
bars stay still while the creatures move.

The [previous poses](visual-proof/creatures/before/idle.gif) use the same
camera positions and floor materials. Both loops show crops of native PICO-8
captures with the torch frame held still. The top row shows the slime,
wraith and bat. The bottom row shows the rat, skeleton and goblin.

The cartridge samples a two-second loop at eight ticks per second. Animation
never calls the gameplay random number generator or spends a turn. To capture
all 16 ticks from the current cartridge, run

```sh
python3 scripts/render-oubliette.py --output /tmp/oubliette-poses \
  --scenes moss-slime pit-wraith pit-bat rat skeleton brick-goblin moss-slime-x3 elite \
  --idle-frames 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15
```

### Dungeon environments (2026-12-12)

All four floors now have their own walls, paving and overhead textures. The
crypt has chipped slabs and stepped stonework. Moss hangs over damp paving,
brick has short red courses and a dark cornice, and the pit has fractured
basalt walls with thin blue seams. Two flame sprites flicker above iron
sconces. The prisoner's face is visible behind the bars of an arched oak door.
The door still occupies a solid wall and opens the same trade menu.

The matching PICO-8 captures in `visual-proof/floor-themes/` and its `before/`
folder use the same camera positions. The corridor fixtures hold the run at
floor one and override the material to isolate each theme. The wide room,
grate, prisoner and wraith scenes show how exits and encounters read against
the new surfaces. To regenerate the current views, run

```sh
python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/floor-themes --scenes crypt moss brick pit wide-room moss-grate-near brick-prisoner-middle pit-wraith
```

### Wall sounds

Walking forward or backing into stone plays a short knock for the current
floor. The [native PICO-8 recording](audio/wall-bumps.wav) starts with the old
bump sound, still used for damage. Then each wall sounds twice in floor
order, crypt, moss, brick and pit. A bump still costs no turn or HP.

Each 32×32 wall supplies one cycle of its waveform. The
[generator](../../scripts/oubliette-audio.py) reads 4×4 patches from left
to right, top to bottom, and converts their brightness into 64 signed samples.
It centers and smooths the loop and sets its volume. SFX 4–7 hold the four
waveforms. SFX 8–11 play them at different pitches with a short attack and
decay. The game only selects the sound.

### Combat sounds

The [PICO-8 recording](audio/combat.wav) opens with two melee strikes, two
thrown shards and two fire potions. Next comes damage alone, damage with
shield loss, then a melee exchange that costs a shield point. The last two
turns include a level-up, first from melee and then from fire.

Each 8×8 inventory icon supplies 64 samples, one per pixel. The sword gives
melee its low impact and a thrown shard its higher whistle. The potion
provides the glass sound before the rush of fire. Other potion outcomes
keep their existing silence. The shield rings twice when defense drops,
once per turn even if several attackers break through.

SFX 0, 2 and 3 hold the sword, shield and potion waveforms. SFX 12–15 play
melee, shard, fire and shield loss. Attacks, damage (SFX 1), shield loss
and level-up (SFX 16) each have their own channel. The shield follows the
impact and the level-up chime starts about a fifth of a second later.
These delays are part of the sounds and never hold up input.

After editing wall art or these icons, run `python3 scripts/oubliette-audio.py`
from the repo root. The native checks and both Make exports check for stale audio.

### Crypt visual slice (2026-11-21, visuals approved; gameplay integrated)

The first slice follows the agreed direction: improve readability in an oppressive,
weathered dungeon with warm torchlight, preserving the existing turn-based rules.
The viewport grows from 72 to 84 pixels tall. A compact HUD replaces the portrait
panel and keeps health, XP, supplies, and messages visible. Large counts and the
three-choice lock menu are included in the native proofs.

Crypt stone retains chipped edges and short fractures, with quieter wall grain,
distinct floor slabs, a dark vault, and occasional hanging iron links. Other
themes retain their previous materials. The rat has a low body, pointed muzzle,
and trailing tail; the wraith has a hollow hood and hanging, separated limbs.
Those two shared sprites are the creature art examples for this slice.

Turns and steps resolve immediately, followed by a six-frame camera settle.
This is a small visual offset, not interpolated traversal of the grid. New input
can replace it immediately. Rat/wraith idle poses use a deterministic animation
clock. Outgoing slashes and incoming damage borders coexist for ten frames;
they do not consume gameplay RNG or advance enemies. A separate shield-loss
badge survives later enemy messages and displays the loss count for 45 frames.
The resource-tradeoff gameplay from `135d53a` is integrated: prisoner trading,
notch-based lock odds and wear, and species-dependent shield wear. The badge
is verified against the real seed-7 purchase reproduction: the rat breaks the
new shield, the slime attacks afterwards, and the shield loss remains visible.

Matching native renders are in `visual-proof/crypt-slice/` and its `before/`
directory. Anthony approved this slice. The later environment pass keeps the
same creature sprites and HUD.
Native regression checks establish mechanics, rendering, input, and timing;
they do not establish full-run balance. All 21 native groups and 64 layout seeds
pass. Unused theme/color metadata and repeated drawing calls were condensed to
fit the integrated cartridge within PICO-8's token limit. A full, unpruned cart
startup/draw smoke test passes; test/render fixtures retain unchanged reachable
function bodies so their extra instrumentation also fits the limit.

Reproduce the slice with:

```sh
python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/crypt-slice --scenes crypt wide-room junction room-corner rat wraith chest-near grate-near grate-menu hud-counts walk-feedback turn-feedback hit-feedback shield-feedback controls
make run CART=oubliette
```

### Existing cartridge architecture

`pico8/oubliette/oubliette.p8` has been rebuilt as a clean, self-contained cart rather than an incremental patch over the first prototype.

The gameplay intent is unchanged: Oubliette is still a turn-by-turn first-person dungeon crawler about descending floor after floor, managing dwindling supplies, and surviving a hostile maze.

Current shape:

- Title, play, actions menu, and death/restart states.
- Connected room-and-passage generation with reserved stone, occasional loops, floor themes, and a locked grate at maximum walking distance.
- First-person viewport with projected masonry, a dark vanishing point, warm torch edges, iron floor grates, open arrival shafts, items, chests, and monsters.
- Turn loop where player actions resolve first, then monsters act when the action spends a turn.
- Movement, backward stepping, bump/attack, `Z` use, grate descent, and an `X` menu for listening, eating and throwing potions.
- Monster roster with floor-scaled selection, elite variants, line-of-sight wakeups, hunting, wandering, attacks, drops, and XP rewards.
- Slimes touching along an edge spend both of their turns combining. The survivor adds their remaining/max health and attack strength, keeps any elite status, and grows visibly with an `x2`, `x3`, etc. label. Wounds carry over. Each participant can combine only once per enemy turn and cannot also move or attack that turn; larger clusters take multiple turns to merge.
- Inventory and progression for HP, XP, level, gold, potions, keys, rations, attack, and defense.
- The blade inventory slot counts collected notches, starting at zero. [Melee damage](#blade-notches-and-keys) depends on the current count and player level. A throw consumes exactly one notch and deals exactly 1 damage, without base attack, level, randomness, or elite modifiers. Bump attacks remain melee and do not consume notches. Throws spend one turn and use normal enemy death/reward handling. No target means no notch is spent.
- Locked chests with a choice to spend a key, risk repeated lock-breaking attempts, or leave. Opening one produces gold plus a useful stat/supply bump.
- Persistent title header and a compact bottom HUD with framed status bars and a six-icon inventory; development telemetry and the minimap are intentionally omitted.
- Two message lines share space with idle arrow/`Z`/`X` hints.

Implementation stance:

- The map is a single tile grid: wall, floor, grate. Each floor records its arrival tile, including the first floor.
- Monsters and items are separate entity lists.
- Wall rendering traces each viewport column through the full tile grid to its first solid face. Rays start inside the player’s tile and step one cell at a time. The solid perimeter lets them read the grid directly and reuse the tile index to identify the wall face. Actors and items are clipped against those distances. Torches stay on their own wall faces.
- Grates and arrival shafts use 16×16 textures projected onto the floor and ceiling with native sprite strips. The grate has iron crossbars and a brass lock over a dark pit. The open shaft stays above the arrival tile as the player moves and turns; its wide rim remains partly visible directly overhead. Both openings draw before walls for occlusion and use the existing distance fade. They never enter the cached backdrop or consume gameplay RNG.
- The view is anchored to the player's current tile. An adjacent wall's near boundary is half a tile away. Actors and objects project at tile centers, and floor/ceiling coordinates use the same eye position and focal scale.
- The viewport spans columns 1–126 and rows 8–91, centered at (64,47). Its wider field of view retains the tuned horizontal focal scale and tile spacing; geometry and objects share the new center. Objects up to four cells to either side are considered for the wider view.
- Visual depth is compressed after the adjacent boundary: a wall one move away is half the adjacent wall's width, rather than one third. `view_z()` defines that artistic spacing for walls, actors, and objects; floor and ceiling mapping invert it. Movement, collision, and attack distances remain grid-based. Mid-distance stone retains its base color to avoid reading as a more distant wall.
- Sprite sheet rows 0–31 hold creatures, items, openings and the 48×8 title lettering. Rows 32–47 contain four 32×16 floors. Rows 80–95 hold the avatar, four 16×16 ceilings, two torch poses and the bat's spread wings. Rows 96–127 hold the four 32×32 walls. Theme textures run left to right in floor order.
- The game generates the labyrinth in the Lua table `g`. Map RAM at `0x2000..0x2fff` stores a 128×64 title illustration. Each line of `__map__` contains two rows in framebuffer byte order. The title copies them to screen rows 28–91 and draws the flames over the stone.
- Rows 48–79 alternate between generated and authored art. On a theme change the renderer writes torchlit stone to columns 0–31 and distant stone to 64–95. Unlit stone comes directly from the original wall. Columns 32–63 hold four alternate creature poses and 96–127 hold the prisoner's door. Its transparent corners reveal the underlying wall.
- The renderer blends wall detail between 1.5 and 3.5 tiles. At 2.5 tiles half the nearer texture is visible. Only the two side faces ahead on each side can carry torchlight. Landmarks and the prisoner's door take precedence over sconces and hanging chains.
- Each species has its own projected size. Walking enemies stand on the floor while bats and wraiths float. Health bars appear on nearby or wounded monsters.
- Chests use a 16×16 sprite with a flat wooden lid, dark lid seam, iron straps, and a brass lock. Their larger projected size distinguishes them from loose pickups and preserves the box silhouette at a distance.
- Floor and ceiling textures follow the walls through the six-frame settle and screen shake. The frame and HUD stay fixed. When the theme changes, the renderer projects a 144×90 backdrop with eight extra pixels on each side and three above and below. PICO-8 packs two pixels per byte, so the renderer caches even and odd pixel alignments at `0xc000` and `0xe000`. Each redraw copies the visible part of each row from one of these two banks.
- Walls, openings, floor and ceiling fade to black from four to eight tiles using 16 stable coverage steps. Waiting until the wall blend finishes keeps the two dither patterns from obscuring distant passages.
- Screen shake, stone grain, and two-frame torch animation do not consume gameplay RNG.
- Native scanline palette switching (`0x5f5f`, `0x5f70..0x5f7f`) gives rows 8–91 the dungeon palette while the title strip and bottom HUD retain the UI palette. Stone gains a warm highlight and brown shadow tone. World blues and skin tones also have their own mappings. Both display palettes are applied after sprite blits and masonry blending reset them. The title illustration and the action and death panels fit inside the dungeon palette band.
- A dirty-view flag limits the heavier masked redraw to state changes, short visual effects, message changes, and low-frequency torch/creature ticks.
- Turn resolution is intentionally explicit: player input -> action result -> monster phase -> death check. Every spent turn includes the monster phase, including rotations. Only one player action is accepted per update, so simultaneous inputs cannot act again after a fatal turn.
- Slimes combine opportunistically with an adjacent partner that has not acted yet, staying on the survivor's tile. Absorption grants no kill rewards. Defeating the survivor scales XP by the number of combined slimes, with no gold or potion drops. Projected size grows with the square root of that count, capped at twice normal size; health and attack continue adding beyond the visual cap.
- The action menu is a list of names, hints, and action functions assembled on opening. Chests and grates share the same lock choices and resolution, with hints distinguishing free choices from enemy turns. The compact overlay leaves HP and messages visible below it. Confirm/cancel keys must be released after menu transitions before they can act again.
- Browser and cartridge exports are generated from the `.p8` cart after validation.

## Automated playtesting

Run `python3 -B scripts/monkey-lives.py` for a seeded native playtest with
random inputs, an explorer, two survival strategies, Greedy, Shopper and Veteran.
Each run saves its inputs and verifies them in a fresh cart.

- `python3 -B scripts/monkey-lives.py --mode paired --seeds 32` tests
  spending the last key on a chest against saving it for a grate.
- `python3 -B scripts/monkey-lives.py --mode shop-pair --seeds 32` tests
  whether seeking out prisoners and spending gold helps Greedy survive.
- `python3 -B scripts/monkey-lives.py --mode veteran-pair --seeds 200` tests
  whether Shopper gets farther by finishing exploration on F1–3 before descending.

See [Monkey Lives](HILLS.md#monkey-lives) for replay and saved comparisons.

## Visual verification

The native motion check samples the floor and ceiling across the full viewport
in all four themes. It checks every frame of both turns and both step directions,
including the settled view, plus maximum shake in each direction. It also checks
that the frame and HUD stay in place. For stills, run
`python3 scripts/render-oubliette.py --scenes turn-feedback walk-feedback hit-feedback --output /tmp/oubliette-motion`.

`visual-proof/prisoner/` shows the door at three distances, on a side wall, and in a generated floor, plus the offer, insufficient-gold, and sold-out menus. Reproduce with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/prisoner --scenes prisoner-near prisoner-middle prisoner-far prisoner-side prisoner-offer prisoner-poor prisoner-sold prisoner-generated`. Native checks cover 64 seeded placements, the spawn boundary, all five items, stable stock, purchases and enemy turns, free choices, held keys, sold-out state, door orientation/occlusion, RNG preservation, and rendering cost. Native check carts include unchanged function bodies reachable from each fixture, and split menu rendering from input checks, to fit PICO-8's token limit; exports use the full cart.

`visual-proof/lock-notches/` shows boosted lock odds, the reduced odds and message after a notch breaks, and the zero-notch grate choice. Reproduce with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/lock-notches --scenes lock-notches lock-notch-lost grate-menu-break`. Native checks cover both lock types, the success floor/cap, independent notch loss on success or failure, pre-loss odds, rewards/descent, and retry hints. Slime gameplay and rendering checks run in separate temporary carts to stay within PICO-8's token limit.

`visual-proof/grates/` shows the grate at three distances, its key/break prompt, arrivals on floors one and two, and the same ceiling shaft from three positions. `before/` retains the old stairs. Reproduce with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/grates --scenes grate-near grate-middle grate-far grate-menu grate-menu-break arrival-first arrival-second shaft-0 shaft-1 shaft-2`. Native checks cover key use, repeated breaking, leaving, enemy turns before descent, fatal unlocks, recovery order, shafts in every facing, wall occlusion, and redraw cost with both openings and an elite slime.

`visual-proof/chest-menu/` shows key use, no keys, lock breaking, leaving, and an enemy attack after a failed attempt, plus the regular action menu in its compact layout. Native checks cover arrival versus inspection costs, key consumption, the 10% success boundary, repeated enemy turns, rewards, held keys, death/restart, and preservation of the HUD below the prompt.

`visual-proof/chests/` compares the chest at one, two, and three tiles away; `before/` retains the old rounded sprite at the same positions. Reproduce the current views with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/chests --scenes chest-near chest-middle chest-far`.

`visual-proof/slime-combining/` shows a normal slime, sizes two through four, and a wounded pair after an actual merge. Native checks cover both list orders, spent turns, retained wounds/elite status, later attacks, repeated merging, invalid partners, rewards, visible growth, and viewport clipping. Reproduce these scenes with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/slime-combining --scenes slime slime-x2 slime-x3 slime-x4 slime-merge`. These five scenes use 40–43% of the warm redraw budget. Combat balance still needs playtesting.

`visual-proof/actions/` shows the earlier action menu. Render the current Listen prompt, directional clue, quiet corridor and fatal turn with `python3 -B scripts/render-oubliette.py --output /tmp/oubliette-listen --scenes actions-listen listen-right listen-quiet rest-in-pieces`. Native input checks exercise free navigation/cancel, held keys, eating and listening with different supplies, enemy turns, healing limits, and fatal listening/restart. See [directional listening](HILLS.md#directional-listening) for the score and regression checks.

`visual-proof/palette-hud/` records the full-width view, separate dungeon/UI palettes, all six monsters, title/death overlays, and large inventory/status counts with a two-line message. Native checks verify all 128 row selectors, final palette memory after sprite drawing, shared overlay colors, and empty bars. The original captures used 34–49% of PICO-8's warm redraw budget. The switch uses PICO-8's [native secondary palette and row mask](https://www.lexaloffle.com/bbs/?pid=80804).

`visual-proof/detail-blend/` contains far, transition, and medium views of the same room, each one move apart; `before/` preserves the previous hard texture switch. Native checks sample the rendered wall at 17 distances, require partial detail halfway through, and bound the change between samples.

`visual-proof/distance-fade/` and its `before/` folder compare the distance shading on identical scenes, including a long hall. Native checks measure every fade level, verify that later drawing is unaffected, and retain the gameplay/RNG/frame/CPU checks. The fade uses PICO-8's [native fill patterns](https://www.lexaloffle.com/dl/docs/pico-8_manual.html#FILLP).

`visual-proof/restored-masonry/` records the earlier seam adjustment with full stone detail restored. `visual-proof/soft-masonry/` retains the earlier experiment, which reduced repetition but flattened the dungeon too much in playtest feedback; its `before/` folder retains the original crypt, wide-room, and corner views.

Run `python3 scripts/check-oubliette.py` for native PICO-8 checks of initial facing, themes/facings, all six monsters at four depths, elite rendering, gameplay RNG preservation, viewport boundaries, avatar atlas preservation, and warm redraw CPU budget. The [warm view check](HILLS.md#warm-dungeon-views) requires each of 256 generated views to redraw below half the CPU budget. Combat checks cover rotations, enemy approach, adjacent attacks, fatal turns, simultaneous inputs, facing damage with and without armor, blocked retreats, and forward attacks. It uses headless `-x` mode, splits rendering, geometry, mechanics, combat, menus, locks, openings, and slimes across temporary carts to stay within the token limit, and removes game callbacks so each process exits.

`visual-proof/before.png` and `visual-proof/after.png` retain the first pass comparison. `visual-proof/pass-2/` contains the next art pass: four dungeon themes, six encounters, a junction, stairs, an elite, and a bestiary sheet. Reproduce these with `python3 scripts/render-oubliette.py`; `--cart` and `--output` allow the same scenes to be rendered from another cart revision. These fixed scenes verify art and projection; they do not establish dungeon balance or end-to-end solvability.

`visual-proof/camera/` records the corrected eye position, including adjacent walls, walls one step away, and side passages beside the player versus one step ahead. Regenerate it with `python3 scripts/render-oubliette.py --output game-specs/oubliette/visual-proof/camera`. The native check also steps toward a wall in all four orientations and verifies that wall depth and side openings advance with the player.

`visual-proof/solid-walls/` records the full-grid renderer; its `before/` folder renders the same scenes with the earlier corridor renderer. Compare `room-corner.png` to see the previously missing wall end face. Native checks verify both faces of that corner, first-wall intersections against an independent ray march in all four orientations, and pixel-identical occlusion of hidden entities. Warm redraws in the original captures used 26–39% of PICO-8's CPU budget.

## Architectural rules

Treat the dungeon as solid stone with deliberate spaces carved out of it.

- Each 19×19 floor selects six to eight chambers from a 3×3 arrangement of possible sites. Rectangular rooms are three or four tiles wide/deep, with at least two solid tiles between neighboring room footprints.
- A connected tree of selected neighboring rooms establishes the routes; one optional extra connection creates a loop. Unselected sites stay solid.
- Each connection is a straight, one-tile-wide passage between interior entrance positions. Passages cross the reserved stone rather than merging room footprints or cutting through room corners.
- Overlapping room carving and accidental wall remnants are removed. Thin partitions are not generated; a future hidden-door exception should be deliberate.
- The locked grate occupies a farthest reachable cell according to breadth-first walking distance, not coordinate distance from the start. The arrival shaft marks the starting cell on every floor.
- Loot and monsters occupy distinct floor cells outside the starting safety area. Placement stops when those cells are exhausted.

The room lattice is a bounded first implementation for the small map. Room shapes, occupied sites, selected connections, and loops vary; larger or less regular architecture can be introduced after playtesting this structure.

Run `python3 scripts/check-oubliette-layout.py` to verify connectivity, wall thickness, room spacing, grate distance, arrival shafts, spawn validity, and capacity handling across 64 seeded floors. Run `python3 scripts/render-oubliette.py --layouts --output game-specs/oubliette/visual-proof/architecture` for the top-down layout proofs. These checks establish navigability, not combat or supply balance.

## Image generation note

The requested `$imagegen` concept/interface pass and asset-sheet pass were generated first and copied into the project:

- `public/carts/oubliette-interface-concept.png`
- `public/carts/oubliette-asset-reference.png`

Full-size copies are also kept alongside them with `-full` suffixes for easier inspection.
