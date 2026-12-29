# SPIEL precompiler

The [SPIEL framework](VISION.md) lets a game prepare content at build
time and ship a standalone PICO-8 cartridge. The precompiler handles
work the author can settle in advance. The game handles player decisions.

## What goes in a `.spiel` file

A `.spiel` file is editable source written in [SPIEL](SPIEL.md).
The [Feynjong build](../../pico8/feynjong/feynjong.spiel) takes
one line to request the game's deal packer.

```text
pack "deals.json" as deals
```

The boards stay in JSON. The packer produces the existing `deals` table
and the build ends there.

## Implemented so far

The [SPIEL precompiler](../../scripts/spiel.py) handles top-level `pack` statements,
blank lines and comments. [Feynjong's build script](../../scripts/feynjong_deals.py)
supplies the cart root, an explicit list of source files and a dictionary
of output names to packers. Each packer takes an asset path and yields
Lua table entries without separating commas. The precompiler finds the matching
table inside `__lua__` and supplies the commas and line breaks.

For an output called `deals`, keep these three marker lines in the cart.

```lua
deals={
}
-- end deals
```

Only the lines between the braces belong to the precompiler. It checks
all statements before replacing the cart, skips identical writes and
offers a read-only `--check`. It checks Lua source length. Native PICO-8
still determines token and compressed size limits.

Run `python3 -B scripts/check-spiel.py` for disposable build tests and
`python3 -B scripts/feynjong_deals.py --check` to verify the local cart.

## Tables that refer to each other

[Oscillarium](../../pico8/oscillarium/oscillarium.spiel) packs eight
wave cards and eight exhibits. The [game's packer](../../scripts/oscillarium_exhibits.py)
registers `waves` before `puzzles` and requires both outputs. SPIEL runs
the packers in registration order, so either directive can appear first
in the source. The wave packer assigns a number to each name. The
puzzle packer uses those numbers to translate pairs such as
`["low", "wide"]` into `{1,4}`.

An unknown wave prevents both writes. See [Authoring exhibits](../oscillarium/README.md#authoring-exhibits)
for the inputs and build commands.

## Compiling scenes

The [Spieler sketches](SPIELER.md#try-the-first-two-sketches) use a separate
[scene compiler](../../scripts/spieler.py). The kitchen script describes
where a window goes and what happens when someone waves. The compiler resolves placement
at build time and emits instructions for the wave. The cart only needs
the compiled output and the code to use it. The source files and parser
stay on the development machine.

## Let each game choose how much to use

Make two decisions independently. What should the tools generate at
build time? What shared code, if any, should run inside the cartridge?

- **Light use.** Oubliette could use just the landmark generator. It
  would get finished pixels in its sprite sheet and keep its existing
  drawing code, sound tools and game loop.
- **Extensive use at build time.** Feynjong could compile every deal,
  hint and rule selection and still run entirely on its own Lua code.
- **Extensive use during play.** The ride adventure could compile
  whole rooms and use Spieler to run conversations, move
  actors and respond to the player.

A game can mix these approaches scene by scene. For instance, Feynjong
could add a scripted lesson before the first deal, then hand control
back to its existing board. The other deals would need no changes.

Choose each capability separately. A tool that only produces pixels
should add zero Lua tokens. If a game needs a playback routine for one
scene, measure its cost against the whole cart. Even code that runs
only once takes up space.

## Start with a deal we already ship

In [Feynjong’s first deal](../../pico8/feynjong/deals.json), the author
lays out two rows of tiles.

```text
A+ B+ B- A+
A- A- B+ B-
```

The [deal packer](../../scripts/feynjong_deals.py) checks the layout,
encodes the tile faces and directions, and adds the starting position
and rules. The result takes one line in the cartridge.

```text
opposite flow,-,1,4,0,0,0,0,8,16,-16,8,0,-8,-8,16,-16
```

[Feynjong](../../pico8/feynjong/feynjong.p8) reads that line when a
deal starts. It still draws the tiles, decides which pairs cancel and
handles undo. Keep this format and the existing rules. A game that
only wants to compile boards pays no cartridge space for dialogue,
actors or an interpreter.

## Build two scenes from one window

In the [ride adventure](../untitled-adventure/VISION.md), draw the
kitchen window once, with open and closed frames. Place it high on the
riverbank and again in the kitchen. Give the kitchen view a place to
stand and an area the player can select. Both views refer to the same
window frame.

The precompiler can assign sprite slots, lay out the fixed scenery,
resolve each reference to the window and turn named actions into compact
instructions for [Spieler](SPIELER.md).
Keep the window separate from the fixed background. Which frame to
show depends on what the player did.

This gives us a practical test for reusable assets. Change the drawing
once and rebuild. Both views should change, their placements should stay
put and the story should still work.

## What games share

Start with the part several tools already do. Take the editable cart
and its inputs, compute the proposed changes in memory, check them and
apply them together.

- Each game supplies the rules for turning its source into content.
  Feynjong knows what `A+` means. An adventure knows which actions a
  character can perform.
- Each output names the part of the cart it owns, such as a marked
  Lua block, a rectangle of sprite pixels or a set of sound slots.
  Reject overlapping writes, missing destinations and content that
  won't fit. Identify the source asset or scene in the error.
- A check compares the proposed cart with the current one without
  writing. A build changes only the owned regions after all checks
  pass. Building twice from the same inputs should give identical bytes.

[Oubliette’s landmarks](../../scripts/oubliette-landmarks.py) and
[sound effects](../../scripts/oubliette-audio.py) give us examples of
partial ownership. Its sound generator reads artwork and writes selected
sound slots. The hand-authored sounds in slots 1 and 16 must survive.

## Adoption checks

For Feynjong, require byte-for-byte agreement across all 26 deals, an
unchanged cart on a bad deal, and a clean second build. Keep the existing
stale-data check and run the [native regression](../../scripts/check-feynjong.py).

Then try the two window views. That exercise should tell us which asset
and scene operations are worth sharing beyond the basic cart writer.
Keep adoption per game through the existing [Makefile](../../Makefile).
Feynjong and Oscillarium repack on run and export. Oubliette checks its assets
on export. Other carts can keep their current workflow.
