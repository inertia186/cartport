# Spieler

Spieler is the optional adventure engine in the [SPIEL framework](VISION.md).
It runs scenes written in the [SPIEL language](SPIEL.md) on PICO-8.

The name comes from Disney's ride spielers, the cast members who narrate
the ride. In our first adventure, Spieler has to keep the story going
after the player gets off the boat.

Authors write `.spiel` files. The [scene compiler](../../scripts/spieler.py)
turns them into cartridge data. [Spieler](../../pico8/common/spieler.lua)
runs the compiled scenes during play. Feynjong uses the [pack-only
precompiler](PRECOMPILER.md) and ships without Spieler.

## Try the first two sketches

Open **SPIEL** in Cartport (`#spiel`) and choose **The Ride** or
**The Station**. Press the play button inside the game to start. The
arrow on each cartridge downloads the same demo for native PICO-8.
Expand **Read the SPIEL source** below the controls to see the scripts
used to build the selected cartridge.

To run from the repository root, use Python 3.10 or newer and native
PICO-8. Set `PICO8_BIN` if it lives outside the default macOS location.

```sh
make run CART=spieler
make run CART=spieler-station
```

Use left and right to select a target, up and down to select a verb or
reply, and **Z** to act or advance dialogue. **X** cycles through carried
items and back to empty hands. When an item is selected, choose a target
and press **Z** to use it.

- **Ride.** Start on the riverbank. Select the stairs and climb them.
  Wave through the closed window, then open it and wave again. Wait for
  the next boat. Look out after the child replies, then go downstairs
  and look at the window from the river.
- **Station.** Talk to the porter. Highlight the second question and
  wait for the announcement. Dismiss both lines and check the cursor.
  Pick up the claim ticket, press **X** and use it on the porter.

These are small engine demonstrations. The full ride sequence and the
dragon's adventure remain in the [game vision](../untitled-adventure/VISION.md).

## Build and check

`make check-cart CART=spieler` and `make check-cart CART=spieler-station`
build standalone carts in `pico8/spieler/build/` without opening the game.
Edit the [riverbank](examples/ride/riverbank.spiel),
[kitchen](examples/ride/kitchen.spiel) or [station](examples/station.spiel).
The [ride](../../pico8/spieler/ride.p8) and
[station](../../pico8/spieler/station.p8) art templates supply the sprite
sheet and a `backdrop()` drawing function. The compiler inserts the same
engine and a different story table into each template at `-- insert spieler`.
Generated carts are disposable.

Refresh both the browser player and the downloadable cartridge after
changing a demo. Changes to the shared engine need both commands.

```sh
make export-html export-png CART=spieler
make export-html export-png CART=spieler-station
```

Run `python3 -B scripts/check-spieler.py -v` to check both programs and
play scripted inputs through native PICO-8. The [checks](../../scripts/check-spieler.py)
also exercise invalid source, the 180-tick boat interval, animation
completion, leaving and reentering, and both announcement interruptions.

The native token counts exclude test code. Compressed counts are the
code lengths from the exported PNG headers.

| Build | Lua tokens | Compressed code | Story sprites |
| --- | ---: | ---: | --- |
| Shared runtime alone | 1,708 | Unmeasured | None |
| Ride | 3,261 | 4,604 bytes | 1–6, 16–18 |
| Station | 2,317 | 3,604 bytes | 1–5 |

## Monkey Lives

A life starts the game from scratch and drives it through the player's
controls. Run both demos with `make spieler-lives`. Add `CART=spieler`
for The Ride alone or `CART=spieler-station` for The Station.

Each demo gets two kinds of playtester.

- **A scripted player** follows a [test script](SPIEL.md#writing-a-life)
  and checks the results at specific ticks. [The Ride](examples/ride.lives.spiel)
  checks the child's reply and what happens when you leave early.
  [The Station](examples/station.lives.spiel) checks both interruptions.
- **A monkey** tries random presses, holds, chords and releases for 360
  ticks. Its own random stream keeps the buttons independent of random
  draws in the game. The runner reports which rooms each life reached.

The [runner](../../scripts/spieler_monkey.py) prints the directory where
it saves each JSON recording. To run ten seeds and revisit one of them,
choose a new output directory outside version control.

```sh
python3 -B scripts/spieler_monkey.py --demo ride --seeds 10 --frames 600 --output .tmp/boats
python3 -B scripts/spieler_monkey.py --replay .tmp/boats/ride-monkey-7.json
```

The scripted lives run once at the first seed. Random lives use consecutive
seeds starting at `--first-seed` (default 1, maximum 32767). For another
Spieler game, pass `--cart game.p8` and optionally `--lives game.lives.spiel`.
Supply the same compiled cart with `--cart` on replay.

The [test driver](../../pico8/common/spieler-lives.lua) runs in a temporary
copy of the cart. It calls the real update and draw functions each tick,
checks the active room, controls, tasks and timers, and records the seed,
button masks and observed state. The runner starts a fresh PICO-8 process
for every replay, checks the cartridge's SHA-256 fingerprint and reports
the first differing tick or failed expectation. A failing run leaves its
inputs and any captured states in the recording directory.

Test code and tapes use space only in the temporary cart. The driver
models `btnp` on press edges and the clock at 30 ticks per second.
These checks cover game state. Visual presentation and whether a player
can discover a solution still need playtesting.

## Design

An author should be able to write a second adventure without editing
the interpreter. The [untitled ride adventure](../untitled-adventure/VISION.md)
is the first game to try it with.

Borrow the idea behind SCUMM. Give authors a small language for staging
scenes and let a shared PICO-8 program run them. Design the instructions
for our own games. Running original SCUMM game files is outside the scope.

## What the author writes

Draw a room, place its actors, objects and exits, then describe what
happens when the player does something or an event occurs. A verb can
belong to a particular object. The kitchen window can offer **Wave**
without adding that word to every game's controls.

See the [SPIEL language draft](SPIEL.md) for the rules and examples.
This excerpt from [the kitchen](examples/ride/kitchen.spiel) shows how
an author connects a player action to a later event.

```text
  on open window
    show window open

  on wave window
    unless window is open
      say player "all i can see is me waving."
      stop
    play player wave
    set wave_pending

  on event boat_passes
    show kid idle at 8 80
    move kid to 48 80 over 20 ticks
    if wave_pending
      clear wave_pending
      play kid wave
      wait kid
      set waved_back
    move kid to 112 80 over 32 ticks
    hide kid
```

The precompiler resolves `window` to the artwork and records its position.
It compiles `on wave window` into an event handler. Only the interpreter
can tell whether the player has opened the window when they wave.

Wave early and the next boat gets the greeting. Wave too late and
another boat will come along. Leave the kitchen and the greeting expires.
The game can still remember a kid who waved back.

## What Spieler does during play

- Let the player select a target, choose a verb or use a carried item
  on it. Look up the matching script and fall back to a response the
  author supplied for that verb.
- Keep object frames, inventory and story flags across room changes.
  Restore the room's starting positions and visibility on each visit.
- Run instructions until a script ends or needs to wait for movement,
  animation, a line of dialogue or a player choice. Remember where to
  resume while the rest of the room keeps moving.
- Let a room script schedule a recurring event. If a performance needs
  the speaking actor, interrupt at a line break and restore the pending
  conversation or choice afterward. Cancel room events on departure.

## How a game ships

Keep one interpreter source in `pico8/common/`. The sketches compile
the language examples directly so the examples stay playable. The
compiler's `assemble(template, paths)` also accepts a game's own art
template as text and a list of paths to its story files. It returns
the source of a standalone cart.

Measure again as scenes are added. These sketches use Lua tables for
instructions. The cost of dialogue and branching will grow with the story.

## How we'll know it's reusable

1. Run the kitchen scene. Wave through a closed window, open it, wave
   again and get exactly one reply. Leave before the next reply and
   check that it doesn't follow you upstairs.
2. Swap in a tiny railway station. Give the porter a claim ticket to
   collect a suitcase. Let a train announcement interrupt his dialogue,
   then resume without taking the ticket twice.
3. Build both with identical interpreter source. Only the game data
   and assets should change. If the station needs a special case in
   the interpreter, find the missing general operation or simplify
   the scene before writing more rooms.
