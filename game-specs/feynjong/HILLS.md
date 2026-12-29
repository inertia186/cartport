# Feynjong checks

Run `python3 -B scripts/check-feynjong.py` from the repository root.
Set `PICO8_BIN` to override the default macOS executable.

The check sends button inputs through the cartridge's update loop in
native PICO-8. It plays all twenty-six deals, checks illegal pairs, previews
both openings of The Double Take, undoes the dead end and tries the
rotated pair in both orders. It checks that the last pair stays visible
during comparison and that holding Z can't skip a victory.

The script splits the checks across six temporary cartridges to keep
the game and test code under 8,192 tokens per run. One tests navigation.
The other five play deals 1–8, 9–17, 18–20, 21–23 and 24–26, including the
transition to the next group or back to the title.

The navigation check starts every deal from the title, wraps in both
directions and invokes the registered pause callbacks. It restarts
during comparison and at a dead end, skips deals, replays a clear
and simulates one deal left to check out-of-order completion. The
last group also checks that clearing only 24–26 returns to deal 26
without claiming a full clear.

Photon exchange checks cover adjacency, blocked tiles, shared lines,
both flows, independent line choices, preview timing and undo across
layers. Taking the raised circle at `a2` with `a1` on Double Emission
must leave no moves. Undo must restore a route that uses a trade
on each layer. A breadth-first search found minimum trade counts
of one, two and two on deals 24, 25 and 26.

A continuous native replay cleared all 26 deals and returned to the
title. The first 23 matched the previous cartridge across 1,781
recorded gameplay updates. A Chromium keyboard run cleared deals
24–26 from the selector, including undo at the dead end. The photon
exchange build used 5,989 tokens. With the **Z NEXT** buffer, the
cartridge uses 6,015 tokens, leaving 2,177 free.

Before photon exchange, a native replay cleared deals 1–23 in order and
returned to deal 1 after **ALL DEALS COMPLETE**. In the web export,
a keyboard check jumped to Line Exchange, removed a pair and opened
the pause menu with **P**. Restart Deal reproduced the opening board
pixel for pixel. Deal Select returned to the title on deal 21.
The cartridge with deal selection uses 5,168 tokens, leaving 3,024 free.

The check first verifies that the cartridge matches the
[editable layouts](../../pico8/feynjong/deals.json). Run
`make pack-feynjong CART=feynjong` after changing those layouts.
Packing the seventeen deals reduced the native count from 5,071
to 4,209 tokens, leaving 3,983 free. These counts exclude the test
code. The migration check compared every starting layout and matched
all 2,782 recorded gameplay updates across the two native runs.

Entanglement and its three deals bring the game to 4,509 tokens,
leaving 3,683 free. All 2,770 recorded updates through the last
pair of Cross Currents matched the seventeen-deal cartridge. The
progress display at that point showed four groups of five markers.

Line exchange brings the game to 5,021 tokens, leaving 3,171 free.
The native replay matched all 3,112 recorded gameplay updates through
the last pair of Unified Field. The header fits all 23 progress markers.

The exchange checks cover a rejected pair, the two enlarged tips,
one swap per press, the preview delay, holding Z through release of X,
dropping, undoing and taking a pair in reverse order. Mirror Trade
checks a flip that moves a tip without changing the line pattern.
Crossed Wires checks the dead end with incompatible marks and the
alternate route after undo.

Enumerating free pairs in each orientation and both tip orders found
two complete routes on Line Exchange, two on Mirror Trade and three
on Crossed Wires. This counts each pair once regardless of selection
order or the inputs used to align it. The minimum numbers of swaps
were two, two and four respectively.

The linked-tile checks follow the blocked square through a turn,
preview, failed match, drop, cancellation and undo. Out of Step
tests a linked target that turns with the first tile, the dead end
after taking the unmarked circles and a route across layers.
Unified Field checks an unrelated reduction, a mix that consumes
both stars, a flip that leaves the partner alone and a joint turn
that sets up the next mix.

The December 25 native playtest prompted checks for the blocked and
empty states before pressing Z, the turn cue before holding X, the
distinct and aligned line tips in comparison, and the continuation
prompt after each deal. A separate replay through all three deals
matched the original board, cursor, selection, rotation and outcome
on all 310 updates.

The December 26 check covers the free-tile rule before the first pick,
the reason a tile is blocked and which tile turns in either selection
order. The native replay added a blocked comparison and an attempted
match before turning. All 325 updates matched the previous cart's
gameplay state.

Deals 4–8 have fixed routes in the same input check.
It aligns rotated pairs, backs out of losing openings on The Bridge
and Switchback, and checks that undo restores both covered corners on
The Vault. Deal 3 must advance to Half a Turn. Clearing all ten pairs
on The Vault must advance to Looking Glass.

The reflection check tests both axes at every orientation of each face.
On Looking Glass it tries all four turns, holds a single flip through
the preview delay, flips twice, drops the selection and undoes a match
made in reverse order. Kaleidoscope checks that turning before a flip
and turning after it give different results. Through the Glass checks
the raised opening, undo and the route across layers into Reduction.

The reduction check rejects the recipe on The Bridge and tries both
orders in Leave a Gap. It checks that a turn resets the preview delay,
the preview leaves history untouched and two undos can restore first
the result and then its inputs. Cascade checks same-flow and blocked
inputs, a raised result, a rotated square under undo, both combinations
of input flow and the transition to Interference.

An exhaustive check of deals 12–14 found 5, 3 and 29 complete routes.
It counted both orders of a reduction separately and each ordinary
cancellation once, ignoring the taps used to align it. Every solution
needed one reduction on deals 12 and 13 and two on Cascade. A native
replay matched all 1,961 gameplay updates of the earlier eleven deals
through the last pair of Through the Glass.

The native check turns, flips and cancels all 255 nonempty line
patterns in each orientation. It checks the surviving lines against
each upright family using the exclusive OR of their attachment masks.
On Interference it tries both orders, undoes the dead
end and checks the blue two-line result against the preview. A quarter
turn of that loop against its partner leaves four lines. A half turn
cancels all of them. One Last Line checks a blocked input, a reflected
result, a second mix and two undos. Cross Currents checks the result
on both layers, recipe priority and the transition to Entanglement.

Replaying the first fourteen deals matched all 2,413 recorded gameplay
updates through the last pair of Cascade. Each new deal needs at least
one mix. Even allowing any opposite-flow tiles with equal line counts
to cancel, no route clears a new deal with just cancellations and its
available recipes. Cross Currents also needs a reduction. It starts
with an odd total number of lines. Mixing and cancellation always
remove an even number, while the recipe replaces eight lines with three.

The initial layout check found 2, 8 and 2 complete pair-removal orders
for deals 9, 10 and 11 respectively, counting each pair once regardless
of which end was picked first. None cleared with rotation alone.
Replaying the earlier eight deals matched the previous cartridge's
board, cursor, selection, relative turn, preview timing and outcome
on all 1,496 updates through the last pair of The Vault.

The eight-deal playtest reported missed inputs around matches. A native
replay isolated two cases on frame 15 of the first deal. Pick `a1`,
move to `b1`, hold X for eight updates, then release X as you press
Right or Z. Pressing Right moves to `b2` and pressing Z takes the pair. The check
also distinguishes a fresh Z press from holding Z through X release.
Moving or undoing during the match animation already worked.

The 26-deal timing check counts the final take as frame 0. A fresh
**Z NEXT** on frame 6 is too early. A press on frames 7–9 advances
on frame 10, even if released by then. Holding that press into the
next deal must leave the first tile unselected. Both **Z TITLE**
paths still require a fresh press once the animation ends, including
when the last outstanding deal is cleared out of order.

On A Quarter Turn the check picks `a1` first and turns right, then
picks `b1` first and turns left. Both take a single press with X held.
It checks a quick X + Right press, a 24-frame hold in each direction,
four turns back to the starting angle, and that up, down and Z leave
the comparison alone. The first two deals keep rotation disabled.

The native check draws each face in both flow directions at all four
quarter turns. It checks the square's thick edges and the diamond's
center dot. Use Pinwheel at native size to judge how easily a player
can tell the three shapes apart.

The native playtest found that enlarged squares looked circular in
Opposite Flow and Half a Turn. The check now samples square corners
before and after two turns, the diamond's center dot, and the paths
of the moving dots. It also reverses the circle and square selection
order to check the outline colors. A replay of 291 updates across
11 comparisons preserved the cursor, selection, rotation, match
result, history length and win state.

The blocked-tile check picks `a1` and tries `a2` on Opposite Flow.
It checks the two-line header, the red bars as the tile moves and
settles, and the unchanged faces on either side. Comparing `a1`
with `b1` must still light the newly free left edge of `a2` in green.

The preview check looks for two green outlines and both tile faces
on alignment and 14 updates later. The removal preview starts on the
15th update, half a second at 30 Hz. Turning out of a preview and
back into alignment restarts the wait. On Pinwheel the check leaves
`a1` and `b1` for last, picks `b1` first and turns left, right and left
again. Both tiles must still be visible after another 60 updates.

For a human playtest, watch whether a new player can distinguish the
two layers, spot a newly free edge and discover how to turn a tile.
See the [playtest prompts](README.md#playtest).
