# Untitled comedy adventure

*An early idea for a PICO-8 game. The title is open.*

There's a little street you can see from the boat. A few crooked houses,
a flight of stairs, a yellow light in an upstairs window. You get about
four seconds to look down it before the boat turns and a dragon breathes
fire over your head.

**This time you get to walk down that street.**

## An in-show exit

Start with the childhood wish you get on a dark ride at Disneyland.
What would happen if you could get out halfway through and explore?

Give the game its own ride. On a slow trip through a valley at dusk,
you see a knight challenge a dragon on a stone bridge. The dragon takes
a tremendous breath. Your boat stops.

The work lights come on. An attendant helps everyone ashore and leads
the group across the bridge toward a green EXIT sign. For the first time
you can walk around. The little street is right there.

Let the player make the turn.

At the top of the stairs, a woman is taking a pie out of the oven.
Through her kitchen window you can see the boats moving again. The
work lights go out. The dragon roars. She shuts the window before the
blast blows out the pilot light.

> **Woman**  You came up the front way.
>
> **You**  Is there a back way?
>
> **Woman**  Of course. How do you think we get the piano in?

The back door opens onto a whole town climbing the hillside. A piano
lesson is in progress somewhere up the hill.

## What happens after the bridge?

Come back to the river on foot. Watch the knight issue his challenge,
the dragon breathe fire and a boatload of people disappear through
the arch. The dragon leans out as far as he can to see around the bend.

> **Dragon**  What happens next?
>
> **You**  This is my first time.
>
> **Dragon**  Mine too, if we can get somebody to cover for me.

There's a whole adventure in **getting the dragon a ride**. He knows
every word of the knight's speech. He's been trying to see the ending
for thirty years. Now there are two of you who missed it.

## Play both sides of the ride

From a boat, the town puts on a show for you. On foot, you can get to
know the people who put it on, borrow their things and change what the
next boat sees. Let the player go back and ride through their handiwork.

Keep the *Monkey Island* pleasure of talking to somebody until a
ridiculous idea occurs to you, then finding out the game lets you try it.

- **Find a convincing roar.** The Royal Theatre up the hill does a
  dragon with a washtub, a length of drainpipe and both elbows. Try it
  on the bridge and the dragon politely compliments your duck. Try it
  from inside the hollow stone arch and it shakes the windows. Upstairs,
  a familiar hand reaches out and pulls one shut.
- **See it from the cheap seats.** The knight insists a substitute
  needs wings, scales and a tail. Ask a passenger what they saw.
  Two yellow eyes in the dark. Now take another look at the pair of
  round brass trays in the bakery window.
- **Save him a seat.** The dragon has been quietly folding himself up
  in the town square to see how small he can get. He's down to two rows.
  The knight has been measuring him with a lance.

Let the boats come around as often as the player needs. Give people
time to finish a conversation between performances. When a boat comes
through, the knight can interrupt himself to swear eternal vengeance,
then pick up exactly where he left off about his knees.

## The first adventure for Spieler

Write this adventure in [SPIEL](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/language/SPIEL.md) and run
it with [Spieler](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/engines/SPIELER.md), our SCUMM-inspired
PICO-8 adventure engine. Other games should be able to use Spieler with
their own rooms, actors, art and scripts.

Let [the kitchen](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/src/spiel/examples/ride/kitchen.spiel)
and [the riverbank](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/src/spiel/examples/ride/riverbank.spiel)
refer to the same window.
The [scene compiler](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/compiler/PRECOMPILER.md#compiling-scenes) builds both views
from one drawing. Open it upstairs, then ride past again and see it
standing open from the river.

On [the bridge](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/src/spiel/examples/ride/bridge.spiel),
the knight can challenge a passing boat while you're asking him about
his knees. You can keep talking or walk down to the rail and wave.
The script knows what a boat is. Spieler keeps the conversation and
the performance running at the same time.

## The first thing to try on PICO-8

Build the bend in the river, the stairs and the kitchen. Show the same
boat passing the same window twice. On the first pass you're in the
boat looking up. On the second you're in the kitchen looking down.

Let the player open the window and wave. Give one kid in the back row
just enough time to wave back before the boat turns.

That's the moment to try first. See if the player stays at the window
to find out what else they can do for the next boat.
