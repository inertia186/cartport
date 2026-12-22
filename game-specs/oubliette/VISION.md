# Oubliette

You have the key. The grate is under your feet. Somewhere down the passage,
someone knocks three times.

Why would you stay?

Give players reasons to risk another turn on this floor and reasons to wonder
what lies below. Even on their twentieth run, they should still be able to
discover something that changes how they play.

The [game spec](README.md) describes the current PICO-8 cartridge. The five
directions below are in priority order. The examples are ideas to playtest.

## 1. Make listening worth a turn

Start here. Turning around costs two turns. **Listen** already costs one,
and monsters act while you wait. Give the player enough information to decide
whether to turn, retreat, or keep working on that lock.

Let footsteps, dripping water, rattling grates, and the sounds of individual
creatures break long stretches of silence. Pair useful sounds with short
messages so players can follow the clues with the volume off.

> Something wet moves to the east.
>
> You hear chains dragging behind you.
>
> A faint voice pleads through the stone.
>
> Somewhere below, something enormous stirs.
>
> Silence.

Tie directional clues to things the player can actually find. Leave room for
the occasional sound from far below that nobody on this floor can explain.

## 2. Give the dungeon secrets

A prisoner might trade a piece of information in place of the usual supplies.
Another might have scratched a warning into the wall. A player who puts the
two together could find treasure behind a false wall.

Some rooms should be rare. Some encounters might happen only under particular
conditions. Keep the grate reachable even if the player misses every secret.

## 3. Give each monster a different tactic

Slimes already make the player choose whether to rush in before two of them
combine. Aim for a similarly recognizable decision with each species.

| Monster | Behavior | Decision for the player |
| --- | --- | --- |
| Rat | Flees when wounded | Chase it into an unexplored room or let it go? |
| Slime | Combines with an adjacent slime, as it does today | Spend a blade notch to finish one off before they merge? |
| Bat | Strikes and retreats | Follow it or wait for it to come back? |
| Skeleton | Occasionally blocks frontal attacks | Attack now or use the turn to reposition? |
| Goblin | Steals gold and runs | How far is that gold worth chasing? |
| Wraith | Passes through walls | Where can you stand to see it coming? |

## 4. Make depth matter

The crypt, moss, brick, and pit themes repeat every four floors. Try giving
every fourth floor a landmark or an encounter worth remembering. A drowned
chapel. An abandoned prison block. A creature chained to the floor.

One day the player reaches a familiar grate and finds that someone has
already opened it from underneath.

Leave the question of whether the oubliette has a bottom open for now.

## 5. Remember earlier prisoners

Keep records across runs for the deepest floor reached, the highest level
earned, and achievements such as **Rest in Pieces**.

An oubliette is a place where people are left to be forgotten. Let the
player find a trace of a previous character on the floor where they died.

> Here, on the seventh floor, someone scratched their name.

Give the player enough detail to recognize their own last run.

## What to preserve

Keep the first-person view, the sparse HUD, and the cost of looking around.
Knowing when to fight, when to save a key, and when to leave should pay off.

**Seeing a monster should leave you with a decision.** At a doorway,
you can see a rat across the room. Pacing back and forth or spending
turns listening should never reliably bring it into your line of attack.
It might wander closer. You can also risk crossing the room or stepping
into its line of sight. Once it has a clear approach, waiting can be
dangerous.

Keep this rule when adding [monster tactics](#3-give-each-monster-a-different-tactic).
A thrown shard can draw a survivor's attention because the player has
committed a turn and a blade notch to that fight. Other monsters still
react to their own surroundings. See the [pursuit rules](README.md#enemy-pursuit).

The December 2026 playtest confirmed the visual direction. The game felt a
little easy to an experienced player who already knew the rules. How hard it
feels to a newcomer is still open. Leave difficulty alone for now and watch
a first-time player explore without coaching. Where do they knowingly take a
risk, and where do they simply misunderstand what an action will do?
