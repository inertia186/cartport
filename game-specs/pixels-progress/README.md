# Pixel's Progress

## Premise

Pixel's Progress is a PICO-8 platformer built around an extreme visual and mechanical constraint: the player character begins as a single pixel.

The game should feel:
- simple
- precise
- fair
- readable

The design goal is not complexity for its own sake. The smallness of the player character should drive the entire experience.

## Core Design Pillars

- **Readable at a glance**
- **Precise but fair**
- **Tiny but expressive**
- **One more try energy**
- **Simplicity is part of the fiction**

## High-Level Concept

The player starts as one pixel and tries to remain small enough to make progress through the level.

This is not a combat-first platformer. It is primarily about:
- movement feel
- spatial readability
- route comprehension
- protecting smallness

## Movement Spec v0

### Core moves
- left / right movement
- single jump
- gravity / falling
- light air control

### Explicitly not included
- no double jump
- no wall jump
- no dash
- no attack
- no crouch
- no ledge grab

### Feel goals
- the player should feel small
- the player should feel fragile
- the player should feel controllable
- movement should never feel slippery or random

### Recommended behavior

#### Horizontal movement
- quick acceleration
- quick stop
- slightly slower turning in air than on ground

#### Jump
- one clean arc
- enough height to clearly read intended ledges
- no weird trick jumps required in Level 1

#### Falling
- a little faster than rising
- enough weight to make drops feel intentional

### Hidden fairness features
- coyote time
- jump buffering

These improve feel without making the move set more visibly complex.

## Growth Mechanic v0

Hazards do not deal traditional damage.

Instead:
- hazard contact adds a pixel to the player
- the resulting body shape rotates by 90° / 180° / 270°
- the player gradually becomes too awkward to navigate cleanly
- too many added pixels or an unlucky shape can make a run non-viable

This mechanic reframes damage as burden, corruption, or loss of simplicity.

### Design intent
- the player is not mainly defending health
- the player is defending **smallness**
- the level itself becomes the proof of whether the current body can still progress

### Likely consequences of added pixels
Added pixels may eventually cause:
- reduced ability to fit through tight spaces
- worse jump performance or heavier feel
- less precision on narrow landings
- more accidental contact with hazards or geometry
- routes meant for a 1-pixel body to become impractical or impossible


### Current hazard types

- **Lava** falls, settles into terrain surfaces, remains dangerous, and causes pixel growth plus shape rotation on contact.
- **Sand** falls from random top-screen positions. Falling sand is dangerous, but resting sand becomes harmless stackable terrain. A grain breaks apart if any player pixel occupies its landing spot. Sand stacks in one-pixel columns without rolling or forming hills.

The final level loops back to the first level, and each completed loop makes sand spawn slightly more frequently.

### Important principle
Do not make added pixels feel like generic slowdown only.

The strongest version of the mechanic is spatial: the body changes orientation and shape, and therefore the level changes.

## Restart / Failure Loop

A run does not need to end only because the player "dies."

Instead, the player may realize:
- they have accumulated too many pixels
- the current route no longer works
- the run is no longer viable

At that point, the player should be able to restart quickly and deliberately.

### Restart principles
- restart should be fast
- restart should be frictionless
- it should be obvious when size is the reason progress stalled

The player should think:
- "I got too big"

Not:
- "the game randomly became impossible"

## Level 1 Concept

Level 1 should be a full-screen, no-scroll room.

Inspirations and qualities:
- reminiscent of early Kid Icarus-style screen composition
- the entire level is visible at once
- the room should read more like a composed chamber than a scrolling corridor

### Route structure
The intended path is roughly **N-shaped**:
- start in the bottom-left
- climb upward through the left third
- transition into the middle third at the top
- descend through the middle third
- transition into the right third at the bottom
- climb upward through the right third
- reach the goal in the top-right

### Structural rule
Each third of the room is a distinct area:
- **left third:** ascent chamber
- **middle third:** descent chamber
- **right third:** ascent chamber

Transitions are gated by height:
- the player can only enter the middle third from the top
- the player can only enter the right third from the bottom

### Level 1 teaching goals
- left third teaches movement and trust
- middle third teaches controlled descent and route reading
- right third asks for a final proof of mastery

## Left-Third Module Note

An earlier vertical sketch that looked too staircase-heavy for the whole room may still be useful as a movement-testing column or as the seed for the left-third ascent module.

That vertical module is useful for testing:
- short hop
- full jump
- edge jump
- drop to narrow landing
- spike-adjacent landing
- precision jump

## Design Guidance So Far

### What should create challenge
- spacing
- commitment
- landing precision
- route reading
- preserving smallness

### What should not create challenge, at least early
- oversized move lists
- hidden advanced techniques
- visual ambiguity
- punishment with unclear cause

### Rule of thumb
A room should never require the player to wonder whether they are missing some hidden advanced move.

The answer should remain legible:
- move
- jump
- try again smarter

## World 1 — Foundations

The campaign target is 100 hand-built rooms in ten worlds. The cart currently contains LV1–10. Clearing LV10 returns to LV1 with the same body and zoom. The next loop drops sand more frequently.

Core rules
- a one-pixel starting body
- simple platforming: move, jump, fall, retry
- hazards that add pixels and rotate the body instead of dealing HP damage
- falling sand that is dangerous in motion but becomes harmless stackable terrain
- Each room fits on one screen in MAP. Read the route before zooming in.

The **Level 1 N-family** room is the canonical proof room:
- three separated vertical chambers
- transfer from left to middle at the top
- transfer from middle to right at the bottom
- hazard/growth pressure aimed at preserving smallness through a known structure

The **Level 2 Z-family** room shifts emphasis from chamber ascent/descent to high traverse, directional break, and lower traverse. Growth pressure tests commitment and route reversal rather than only climb precision.

The **Level 3 M-family** room adds repeated crest/valley handoffs: climb, drop, climb, drop, then descend into the lower-right goal. Growth pressure tests whether the player can survive several narrow transfers while their body shape keeps changing.

The **Level 4 L-family** room emphasizes a vertical drop into a long lower escape. Growth pressure tests whether the player can descend cleanly, turn the corner, and cross a pressured base route without the body becoming too awkward.

| Level | Route | What to watch |
| --- | --- | --- |
| 5 · The Basin | U | Drop down the left, cross under the broad foot of the divider, then climb on the right. Can you turn the corner without touching the pools? |
| 6 · Hurdles | Reverse Z | Travel left, right, then left. Clear the raised blocks without jumping past the breaks in the shelves. |
| 7 · The Hook | G | Climb over the roof, drop outside the right edge, then turn back into the pocket. The exit is visible from the wrong side. |
| 8 · Twin Wells | W | Descend twice and climb twice. The central ridge separates the two low crossings. |
| 9 · Uphill Switchbacks | Rising zigzag | Cross each band and climb around the end of the solid shelf. The final traverse runs back to the left. |
| 10 · The Eye | Inward spiral | Take the outside route clockwise. Cross underneath the inner wall, then climb back to the center. |

### Adding a room

Append a record to `rooms` in the [cart](../../pico8/pixels-progress/pixels-progress.p8). Its five rows contain spawn and exit coordinates, solid rectangles, one-way ledges, lava seeds and drip columns. The loader decodes only the current room. All coordinates are in pixels. The floor and exit dimensions are shared. Keep clear space around the spawn for a body carried in from the previous room.

The first four rooms keep their sand timing. The base interval stays at 32 frames through LV10, then drops two frames per subsequent world and five per completed loop, with a minimum of ten before jitter. Check compressed PNG size as the campaign grows. The dedicated map area is still available for packing room records.

### Monkey Lives

The [runner](../../scripts/pixels-monkey.py) appends a [test pilot](../../scripts/pixels-monkey.lua) to a temporary copy of the cart. Each life goes through the game's own button reads and updates. Every recording is replayed using the saved inputs. A replay checks the room, pixel position, body size, try, loop, zoom and clear timer on each frame. The pilots know the intended route and use exact position and velocity. They don't measure human discoverability or visual clarity.

| Mode | Question |
| --- | --- |
| `course` | Can PX1 reach every exit without assistance from growth? Disable lava and sand for this geometry check. |
| `monkey` | Can short random directions, jumps, zooms and restart chords break the cart? The input generator has its own random seed. |
| `climber` | How far can a pilot get by steering toward landings, holding jumps and retrying missed climbs? |
| `shaker` | How much does deliberately shedding change the run? Use the same route, but reverse rapidly on the ground while carrying extra cells. |
| `paired` | Run Climber and Shaker from the same starting seeds with hazards enabled. Their actions can change subsequent random events. |

Run from the repository root. Use a new output directory for each batch.

```sh
python3 -B scripts/pixels-monkey.py
python3 -B scripts/pixels-monkey.py --mode paired --seeds 3 --output /tmp/pixels-pairs
python3 -B scripts/pixels-monkey.py --replay /tmp/pixels-pairs/shaker-1.json
python3 -B scripts/pixels-monkey.py --mode climber --level 10 --frames 1000
```

The default run starts at LV1 and stops at the loop or 6,000 frames. `--level` starts the selected room at PX1. A timeout on a route can mean the pilot missed a waypoint. Inspect the replay before changing geometry. In particular, LV3 has a one-pixel drop at each end of its last wide ledge. Test this with the shape you carried through LV2.

In the first World 1 check, Course completed the loop in 4,236 frames. On seeds 1–3, Climber cleared two rooms each time. Shaker completed the loop in 4,491 and 4,430 frames on seeds 1 and 2, then reached LV8 on seed 3. Extending that last run to 9,000 frames reproduced the original 6,000 frames and finished the loop at frame 7,380. All runs replayed. These three seeds give us a specific drop to playtest before expanding World 2.

### Reading the room

- The white pixel is the starting body. Pink cells show growth. The pink triangle points at the original pixel until the first jump lands, even on the starting floor. Only a fresh run brings it back.
- Blue ledges allow jumps from below. Ribbed steel is solid. The green chevron marks the exit. Lava glows red and orange. Falling sand is gold and settles into pale grains.
- In the opening shaft, MAP shows **Z** to jump, hold for height, and **X** to zoom. Run messages take priority. The readout moves to the floor when the player reaches the ceiling.
- MAP, 2X and 4X share the same artwork. Each world pixel occupies one, two or four screen pixels on each axis.

Run `python3 -B scripts/check-pixels-progress.py` for native PICO-8 checks. On the next embedded playtest, try landing on the last blue pixel of the first ledge at each zoom. Check whether a one-pixel miss is easy to recognize after the marker disappears.

See also:
- `game-specs/pixels-progress/layout-doctrine.md`

## Open Questions

- How exactly should added pixels be represented visually over longer play, beyond the current first-pass accretion behavior?
- At what thresholds does added size begin to affect movement or collision in the best way?
- How much jump-shedding should be allowed as in-level recovery versus reset-only recovery?
- How many hazard contacts should Level 1 tolerate before the intended route breaks down?
- Does the first M-family room need softer trough exits, or is the current risk profile readable enough?
- Does the L-family room read as a deliberate drop-and-escape shape rather than just a hallway after a fall?
