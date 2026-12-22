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

### Unlabeled potions

Someone who remembers you might lower a ration through the grate. The
bottle you took from a goblin has been sitting in the dark for far too
long. Would you throw it at your feet with three monsters closing in?

**Rations are dependable. Potions are a gamble.** Keep one potion icon,
one count and one action, **Throw potion**. Roll a fresh effect when the
bottle shatters. Bottles have no hidden type to identify. Whatever happens
to the first bottle tells you nothing about the two still in your pack.

Describe what happens in the room. Try messages like these.

> The room erupts in flames.
>
> The dead stand still.
>
> Your wounds close.
>
> Something stirs below.

**A potion can change the dungeon itself.** On floor 8, you throw a
bottle and get this message.

> The bottle shatters. Nothing happens.

The potion has quietly changed where the next grate leads. Give the
first clue only when the player drops through it.

> The fall lasts longer than usual.

You land on floor 11. Or perhaps you land almost immediately and look
up at the floor number. Somehow you're on floor 7.

Throw a second bottle and again nothing happens. Now the two effects
can add up or cancel out. You might land on floor 13, or reach floor 9
exactly as expected and never suspect either bottle did anything.

Leave the connection for the player to discover. No status icon while
the effect is pending and no explanation when they land.

### A pet for a prisoner

Somewhere in the deeper passages, a giant pill bug scuttles up to you.

> Something curls up at your feet.

It's harmless. Pick it up and the little armored ball becomes its own
inventory icon. You can carry one at a time, even across floors.

Try turning the ration sprite into the pill bug. The cuts in the loaf
already divide its back into armored plates. Give it a slate-gray shell,
a head, antennae and little legs.

Any prisoner will take any pill bug in place of gold for the item he's
offering. There's no owner to track down. He's lonely, and he already
has a name in mind.

> I'll call him Barnaby.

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

### Landmarks from familiar sprites

*I've been here. The passage back to the grate is just past those three skulls.*

Footprints tell you where you've walked. Give a few rooms on each floor
something you can recognize from another entrance. Keep each landmark in
place for the whole visit so players can learn their way around without a map.

The dungeon should reward recognition without guaranteeing orientation. A
player should be able to recognize where they are while still having to
remember how they got there.

Try giving familiar sprites a second job.

| Landmark | Art to reuse |
| --- | --- |
| Three skulls in wall niches | Crop the skeleton's head and set each skull inside the rim of a ceiling shaft. |
| Hanging ice | Turn a torch upside down and recolor the flame in blues and white. |
| Moss along a mortar joint | Crop the slime below its eyes, flip the fringe and repeat it in uneven patches. |
| Stone sarcophagus | Stretch the chest sideways and trade the wood tones for stone. |
| Abandoned cell | Remove the face from the prisoner's door and darken the opening behind the bars. |
| Barred window | Turn the iron grate upright. Let the player glimpse a torchlit passage beyond the bars. |

**A window in the oubliette looks deeper into the prison.** There is no
view outside. Let the player see places they can't reach and wonder who
keeps the torches lit over there.

Try preparing fixed variations when building the cartridge to save code
tokens. Check them from across the room. Can a player still pick out the
chest they can open or the prisoner they can talk to?

## 5. Remember earlier prisoners

Keep records across runs for the deepest floor reached, the highest level
earned, and achievements such as **Rest in Pieces**.

An oubliette is a place where people are left to be forgotten. Let the
player find a trace of a previous character on the floor where they died.

> Here, on the seventh floor, someone scratched their name.

Give the player enough detail to recognize their own last run.

Try a pale, eyeless version of the wraith as the ghost of your last
character. Can you tell at a glance that it's harmless?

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

**Survival depends on anticipating danger.** A pack full of supplies
should never guarantee a way out. At the doorway, do you spend a turn
eating while you have room, or save the ration for later? Once a monster
is next to you, trying to eat costs a turn. You keep the ration, recover
no HP and give every nearby enemy a chance to act.

Sometimes the thought that stays with you after a death should be
*I should have eaten before I went in.*

The December 2026 playtest confirmed the visual direction. The game felt a
little easy to an experienced player who already knew the rules. How hard it
feels to a newcomer is still open. Leave difficulty alone for now and watch
a first-time player explore without coaching. Where do they knowingly take a
risk, and where do they simply misunderstand what an action will do?
