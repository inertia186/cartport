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

## Three examples

**Feynjong** uses [one line](examples/feynjong.spiel) to pack 26 deals.
The [game's own Lua](../../pico8/feynjong/feynjong.p8) handles tile
selection, matching and undo. The cartridge contains no Spieler code.

**The Ride** shares a window between the [riverbank](examples/ride/riverbank.spiel)
and the [kitchen](examples/ride/kitchen.spiel). Open it upstairs and the
window stays open when you go back down.

**The Station** uses the same engine for a [different story](examples/station.spiel).
A train announcement can interrupt a conversation with the porter.
When it ends, the player can pick up where they left off.

[Try both demos](SPIELER.md#try-the-first-two-sketches) in Cartport's
**SPIEL** section or run them in native PICO-8.
