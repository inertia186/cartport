# SPIEL

SPIEL (Scripted PICO-8 Interactive Event Language) is a language and
framework for building PICO-8 games. A game can use one line of SPIEL
to pack a table or a whole set of scripts to run an adventure.

Each cartridge should pay only for what it uses. Keep the parser and
build tools on the development machine. Include the adventure engine
when the game needs to interpret scenes during play.

## Where to start

- [SPIEL language](SPIEL.md) describes what authors can write in a
  `.spiel` file, from a pack request to a conversation.
- [Precompiler](PRECOMPILER.md) explains how the build prepares
  cartridge data and which parts of a cart each tool can change.
- [Spieler](SPIELER.md) describes the optional runtime, including
  how it remembers a room, interrupts dialogue and resumes a script.
- [Monkey Lives](SPIELER.md#monkey-lives) tests Spieler stories with
  seeded button presses and playthroughs written in SPIEL. Each life
  gets a recording that can be replayed in native PICO-8.

## Examples

**Feynjong** uses [one line](examples/feynjong.spiel) to pack 26 deals.
The [game's own Lua](../../pico8/feynjong/feynjong.p8) handles tile
selection, matching and undo. The cartridge contains no Spieler code.

**Oscillarium** uses [two pack requests](../../pico8/oscillarium/oscillarium.spiel)
for its wave cards and exhibits. Authors pair waves by name. The build
turns those names into the card numbers the game already uses.

**The Ride** shares a window between the [riverbank](examples/ride/riverbank.spiel)
and the [kitchen](examples/ride/kitchen.spiel). Open it upstairs and the
window stays open when you go back down.

**The Station** uses the same engine for a [different story](examples/station.spiel).
A train announcement can interrupt a conversation with the porter.
When it ends, the player can pick up where they left off.

[Try both demos](SPIELER.md#try-the-first-two-sketches) in Cartport's
**SPIEL** section or run them in native PICO-8.

## Procedural generation

**SPIEL should let authors describe generators as well as their output.**
An author could specify that every room must have a route back to the
farm, then choose a shared generator or supply one for that game.
Generator directives are a proposal for a future version of SPIEL.

Choose when to generate content based on what should vary between plays.

- **At build time**, the precompiler could generate hundreds of candidate
  Feynjong deals, check which ones have a solution and pack the author's
  favorites. Only the chosen deals would take up cartridge space.
- **During play**, Aggreculture could use the player's seed to generate
  a connected world. The precompiler could translate SPIEL rules into
  settings for the game's Lua generator or emit specialized Lua directly.
- **In a hybrid approach**, Oubliette could build a library of rooms
  ahead of time and verify that each room's doorways connect. During
  play, the game could use a seed to assemble a floor, place encounters
  and check that the player can reach the exit.

Games could share generators for terrain, puzzles or encounters and
still supply their own rules. Ship only the generators that run during
play. Procedural generation alone should never require Spieler.
