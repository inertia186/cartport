# Feynjong

*A Feynman Diagram Solitaire* · PICO-8 · Twenty-six deals

Two identical tiles won't help you. Find the same diagram with the arrow
going the other way. The two loops unwind, the tiles disappear, and you
get a look at what was underneath.

Clear the table. Take as long as you like. Each diamond above the board
stands for one deal. Green marks the ones you've cleared. Yellow marks
the one you're playing.

Select **Feynjong** in Cartport or run `make run CART=feynjong` at the
repository root. The [source cartridge](../../pico8/feynjong/feynjong.p8)
includes the label and sound effects. Run `make export-png export-html CART=feynjong`
to refresh both exports.

The first eleven deals teach cancellation, rotation and reflection.
[Deals 12–14](#deals-1214) introduce reduction and
[deals 15–17](#deals-1517) introduce interference.
[Deals 18–20](#deals-1820) link two tiles with pink stars.
[Deals 21–23](#deals-2123) introduce line exchange and
[deals 24–26](#deals-2426) introduce photon exchange. See
[Later experiments](#later-experiments) for other ways to match tiles.

## Choosing a deal

Press **Z** on a fresh launch to start at deal 1. To start elsewhere,
use **←** and **→** on the title screen. All 26 deals are available.
The list wraps, so three taps left from deal 1 take you to **24. Photon
Exchange**. Press **Z** to play the displayed deal.

During play, open the PICO-8 pause menu with **P**. **Restart Deal**
restores the opening layout. **Deal Select** returns to the title
with the current deal highlighted. Both discard the current board
and its undo history. Choose **Continue** to keep playing that board.

Cleared deals have green names in the selector and green diamonds
on the board. Skipped deals stay gray on the board. Progress lasts
until you finish the campaign or reset the cartridge.

## First pair

Start **Opposite Flow**. The cursor starts on the upper left tile. Press **Z**
to pick it up. Look across the top row. The tile at the far end has the
same three wavy lines, but its arrow runs clockwise too. Try it and both
arrows trace the same path. The first tile stays selected.

Now try the tile directly below the first one. The arrows run in opposite
directions. Both tiles vanish in a few bright pixels, leaving the next
column open.

On the next deal you'll have two ways to cancel the same tile. Which
one opens up the row you need?

## What cancels

Each ivory tile carries a solid loop, one arrow on the loop and a few
wavy lines coming off it. Read the face in two passes.

1. **Same lines.** The wavy lines must leave the loop in the same places.
2. **Opposite flow.** One arrow runs clockwise and the other runs
   counterclockwise.

| Face | Loop shape | Where the wavy lines leave the upright loop |
| --- | --- | --- |
| A | Circle | Top, lower left, lower right |
| B | Thick square | Top, left, right |
| C | Diamond with a dot inside | Top, left, right, lower left, lower right |
| D | Circle with a dot inside | Top, right, lower right |

Look for the same loop shape first. It stays recognizable through a
quarter turn. Then check the line positions and flow. The letters are
for writing down deals. Players see only the diagrams.
Draw the arrow at the bottom of each upright loop. The first two deals
use upright tiles. The third introduces quarter turns. The ninth
introduces the dotted circle and its mirror image. From deal 15,
plain circles can carry other combinations of lines. Count the
positions where the lines leave the loop.

The idea comes from [Furry's theorem](https://web.phys.ntnu.no/~mika/cpp.pdf#page=128).
In quantum electrodynamics, reversing the direction of a closed fermion
loop with an odd number of photon attachments gives a contribution that
cancels the original. Feynjong uses the positions of the wavy lines as
a shorthand for which attachments correspond. The player never has to
calculate an amplitude.

## Which tiles are free?

A tile is free when there's nothing on top of it and at least one of
its left and right edges is open. Check the adjacent spaces on its own
layer. A covered neighbor still blocks that side. The rows above and
below don't matter.

Both tiles must be free **before** either comes off the table. Picking
one up only raises it a pixel. It still blocks its neighbors. A gap stays
open for the rest of the deal unless you undo the move.

## Controls

| Input | Action |
| --- | --- |
| ← or → on the title screen | Browse deals by number and name. Press Z to start. |
| P during play | Pause to continue, restart the current deal or return to deal select. |
| Arrows | Move one space on the grid, including across gaps. Inspect the top tile in that space. |
| Z | Select a free tile, then try a second tile. Press again on the first to put it down. |
| Tap X with a tile selected | Put it down and discard any turns, flips and swaps. |
| Hold X with a tile selected | Compare it with the tile under the cursor. Keep holding to preview what a legal move would reveal. |
| Hold X and tap ← or → on deals 3–23 | Turn the first tile 90° counterclockwise with ← or clockwise with →. |
| Hold X and tap ↑ or ↓ on deals 9–23 | Flip the first tile left to right with ↑ or top to bottom with ↓. |
| Hold X and tap ← or → with a starred tile selected | Turn both stars together, even if the other tile is blocked. |
| Hold X and tap Z on deals 21–23 | Swap the solid and hollow tips on the first tile. |
| Hold X on deals 24–26 | Choose an orange line with ← or → on the first tile and ↑ or ↓ on the second. Release X and press Z to trade. |
| X with empty hands | Undo the last move. Restore both tiles on their original layers in their original orientations. |

## Look before you lift

**Superposition.** Pick a tile, move to another face and hold **X**.
Keep each tile's loop shape in the enlarged view above the rows.
Two faces of the same family share one white outline. For different
families, nest the two outlines. The first tile's outline is yellow
and the second's is blue. A center dot takes its outline's color.
If both tiles have a dot, the shared dot is white.

Shared lines stay white. Lines unique to the first tile are yellow
and those unique to the second are blue. Their tips pulse. A moving
dot of each color follows its own loop, starting at the bottom. If
the dots travel in the same direction, the arrows agree and the pair
won't cancel. You can inspect a blocked face this way, too.
While the diagram occupies the header, show
`blocked - both sides closed` in the footer.

**Virtual pair.** When the lines match, the flows oppose and both tiles
are free, outline both in green and show `pair ready`. Keep holding **X**
for half a second without turning, flipping or swapping to see `preview`. Leave dotted corners
where the pair sat, reveal what's underneath and light the edges that
would become free. The last pair stays visible with `pair ready` for
as long as you hold **X**. Save `no pairs` and **Q.E.D.** for an actual
cancellation.

**Rotation.** On deals 3–23, hold **X** and tap **←** or
**→** to turn the first drawing in place. Each press turns it a quarter
turn, even if you keep the direction held. The wavy lines and arrow turn
together. Flow stays the same. Each turn restores the tiles, updates
the overlay immediately and restarts the half-second wait.

**Reflection.** On deals 9–23, hold **X** and tap **↑** to swap
left and right, or **↓** to swap top and bottom. Flip the first tile
as it appears on screen, even after turning it. The arrow keeps its
flow. Each tap flips once and restarts the preview delay. Two flips
on the same axis restore the drawing. The dotted circle and some
loops made by interference have mirror images that can't be reached
by turning alone.

Hold **X** for a quarter second to compare. A turn, flip or swap starts
comparison immediately. The cursor stays put. During comparison,
**Z** only acts on deals 21–23. Up and down do nothing on deals 1–8.

Releasing **X** restores the table and keeps the first tile selected
with its current angle and tips. You can move or take the pair as soon as you
release **X**, even before the preview appears. Taking the pair requires
a fresh **Z** press. Looking, turning, flipping and swapping never add an undo step.

## Reduction

On deals 12–14, 17 and 20, a diamond and a square with opposite flow become
one upright clockwise circle. Both inputs must be free. Either
`C+ and B-` or `C- and B+` works in either order. Their angles don't
matter. The new circle always has its lines at the top, lower left
and lower right. It cancels with an ordinary `A-` once aligned.

Pick one input and move to the other. The recipe above the rows shows
the two faces and the result. **The first space opens. The circle
stays in the second space, on the same layer.** On a stack, the
circle still covers the tile underneath.

Hold **X** to label the inputs and result. After half a second the
preview puts the circle in its new home and marks the first space
with dotted corners. Release **X** to see the originals. Press **Z**
to reduce, or tap **X** to drop the selection and try the reverse
order. One undo removes the circle and restores both inputs.

## Interference

On deals 15–17 and 20, pick two free tiles with **opposite flow**. Where
the two diagrams share a line, it cancels. Every line that appears
on just one tile survives. If all the lines cancel, both tiles
disappear. Otherwise the surviving lines form a plain loop that
**keeps the second tile's flow, space and layer**.

Try an upright `A+` followed by an upright `C-`.

| Line positions | A+ | C- | Result |
| --- | --- | --- | --- |
| Top, lower left, lower right | Present | Present | All three cancel |
| Left, right | Absent | Present | Both remain |

The diamond's space now holds a counterclockwise two-line loop.
Reverse the order and the same two lines land on the circle's space
with clockwise flow.

Look above the rows for the result before pressing **Z**. Hold **X**
to compare. White lines cancel and the colored lines survive. Turn
or flip the first tile to change the result. Keep holding to see
where it lands. Release **X** and tap **Z** to mix, or to take both
tiles if their lines now coincide. You can turn, flip and mix the
new loop just like any other tile. Each move takes one undo.

On Cross Currents and Unified Field the diamond-and-square recipe takes priority.
It always makes the upright clockwise circle. Look for **Z REDUCE**
instead of **Z MIX**.

## Entanglement

Look for a pink star in the upper left corner of two tiles. Pick
either one and hold **X**. Tap **←** or **→** and both drawings turn
a quarter turn in the same direction. The other tile can turn while
blocked, but you still need an open edge to take it. **↑** and **↓**
flip only the first tile.

Release **X** to keep both turns while looking for a match. Drop
the selection to put both drawings back. When a move uses either
star, the link breaks. A surviving partner keeps its turn. A new
loop made by mixing or reducing has no star. Undo restores the
link and both original angles.

Selection order matters. Pick an unmarked tile first and only that
tile turns, even if the second tile has a star.

## Line exchange

Each drawing has one solid square and one hollow square at the ends
of two wavy lines. Match the lines and find opposite flow as usual.
Now check the squares. Solid must meet solid and hollow must meet hollow.

Hold **X** to see the two faces side by side at twice their board size.
The first tile is on the left. If the two squares are on the right
lines but in the wrong order, the caption reads `swap tips`. Tap **Z**
while holding **X** to trade their places on the first tile. Tap again
to put them back. The lines and flow stay put.

If you see `check tip positions`, look for a flip. A circle can have
identical lines after a flip even though its marked tip moved from
one side to the other. Turns and flips carry both marks with them.
Once you see `pair ready`, release **X** and press **Z** again to take
the pair. You can also release **X** and try another partner.

## Photon exchange

Pick a free tile and move to a free neighbor directly above, below,
left or right on the same layer. Look for one orange line on each.
Press **Z** to trade those two lines. Both tiles stay put and keep
their flow. Even two clockwise loops can trade. Lines that already
occupy the same position on both faces stay put.

Hold **X** for a closer look. **Before** shows the outgoing lines.
After half a second, **After** shows where they land. The board
previews both changes too. On these deals the loops stay upright.
Tap **←** or **→** to change the first tile's offer, or **↑** or **↓**
to change the second's. Each tap restarts the preview.

Release **X** to keep the choice. Press **Z** to trade or tap **X**
to drop the selection. Moving to a different partner resets both
choices to the first available line clockwise from the top. One undo
restores both drawings.

To clear tiles, find identical lines with opposite flow. These two
tiles can be anywhere on the board as long as both are free. Look
for **Z TAKE** when you're ready to remove them.

## Resolving a move

The cursor always lands on the top tile. If both neighbors are in
the way, show `blocked` above `both sides closed` in the header.
Press **Z** to shake the blocked tile briefly from side to side and
flash red bars on its closed edges. Leave both neighbors unchanged.
Only a legal removal preview lights newly free edges in green.

A gap reads `empty`.
Tap **X** to drop a selection or, with empty hands, undo the last pair.
On a bad pair, pulse the differing lines, trace the two arrows or
show the two marked faces with the reason they can't match. Keep
the first selection. Neither action costs a move.

After each move, leave the cursor at the second space and check
the board. Count a pair as available if the player can align it with
the controls for this deal. On deals 9–23, include all four turns
of the reflected face. The player still has to line it up. Count
reduction partners on recipe deals. Linked drawings a quarter turn
apart stay that far apart when turned together. Count other possible
partners before declaring a dead end. On line exchange deals, try both
orders of the marked tips in every orientation. On interference deals, any two
free tiles with opposite flow give a move. On photon exchange deals,
count a trade if each free neighbor has a line the other lacks.
If tiles remain and no
move is available, show `no pairs  x undo`.
Allow as many undos as it takes to get back to a choice. Never reshuffle
the table behind the player's back.

When the last pair disappears, show **Q.E.D.** with the deal number
and **Z NEXT**. A fresh **Z** press in the last three frames of the
ten-frame removal animation starts the next deal as the animation ends.
Holding **Z** from the last match never advances the game.

The final deal offers **Z TITLE**. Only accept a fresh press for
**Z TITLE** once the animation ends.
If any deals remain uncleared, return to the selector on that deal.
Clearing the last outstanding deal in any order earns **ALL DEALS
COMPLETE**. Press **Z** there to return to deal 1 with a fresh campaign.

## First three deals

Read columns from left to right. `+` means clockwise, `-` means
counterclockwise and `..` is an empty space. A tile on the upper layer
sits directly over the matching row and column on the table.

### 1. Opposite flow

    table     1   2   3   4
    a         A+  B+  B-  A+
    b         A-  A-  B+  B-

Start at `a1`. Either end of row a can cancel `b1`. Every legal sequence
clears the table in four pairs. Give the player room to experiment here.

### 2. The double take

    upper     1   2   3   4   5
    a         ..  ..  A+  ..  ..
    b         ..  ..  A-  ..  ..

    table     1   2   3   4   5
    a         C+  B+  B-  B-  C+
    b         B+  A-  C-  C-  A+

Start on the upper `b3`. Compare it with upper `a3`. The preview uncovers
two faces, but both are wedged in. The four free ends are all clockwise.
Release **X** to look elsewhere. If you take the pair, press **X** to
put it back.

Instead, cancel upper `b3` with `b5`. That frees `b4`, a counterclockwise
five-line loop. Either end of row a can take it.

One complete route is `upper b3 + b5`, `a1 + b4`, `a5 + b3`, `a2 + a4`,
`upper a3 + b2`, then `a3 + b1`. Unqualified coordinates refer to the table.

### 3. A quarter turn

    table     1   2   3
    a         A+  B-  C+
    b         A-> C-  B+

The `>` on `b1` means the drawing starts one quarter turn clockwise.
Start on `a1`. There's only one opening, and the lines don't line up yet.
Select `a1`, move down and hold **X**. Tap **→** once. The blinking lines
settle, the dots go their separate ways and both tiles get green outlines.
Keep holding **X** for half a second to see column 2 open.
Release **X**, then tap **Z** to take the pair. Finish with `a2 + b3`
and `a3 + b2`. If you pick `b1` first, hold **X** and tap **←** once.

## Deals 4–8

### 4. Half a turn

The two ends of the top row have opposite flow, but the lines won't
meet after one turn. Hold **X** and tap **←** twice or **→** twice.
Once the ends come off, either choice of partner for the next pair works.

### 5. The bridge

Three raised tiles span the top row. Start at `a5`. Two tiles can
cancel it, one on each layer. Preview both and watch the middle of the
bridge. Which move gives that tile an open edge?

### 6. Pinwheel

Four raised corners point in four directions. Try turning the top left
tile one step right to match the top right tile. If you pick the top
right tile first, turn it one step left. You can clear all six pairs
with one turn apiece.

### 7. Switchback

Two runs of raised tiles meet in the center column. Start with upper
`a3`. Three partners are available. The one that already lines up
leaves you stranded. Look for a way across the rows.

### 8. The vault

Two full layers hide ten pairs. Either diagonal across the four corners
can start a solution. Compare the first two openings, then decide
whether to keep peeling back the upper layer or work on the newly
exposed tiles below.

## Deals 9–11

### 9. Looking Glass

The dotted circle at `a1` has lines at the top, right and lower right.
Its partner at `b1` has lines at the top, left and lower left. Pick
`a1`, move down, hold **X** and tap **↑**. The two right-hand lines
cross to the left and the pair is ready. Take it. Now try **↓** on
the two dotted circles in column 2. Finish with `a3 + b4` and `a4 + b3`.

### 10. Kaleidoscope

Start in the upper left and compare with the lower right. A flip alone
leaves the lines a quarter turn apart. Hold **X**, tap **↑** and then
**→**. Try the same taps in reverse order to see why the order matters.
The second dotted pair sits farther inside the two rows.

### 11. Through the Glass

Two strips of three raised tiles cover the middle columns. The raised
dotted circle at `a2` can take the other end of its strip immediately.
Preview it first. Both newly visible tiles have closed sides.

Instead, compare upper `a2` with the table tile at `a1`. Flip left
to right and turn clockwise. This opens a space on each layer. Keep
watching which ends will open as you clear the remaining seven pairs.

## Deals 12–14

### 12. Reduction

Pick the diamond at `a1`, then move down to the square at `b1`.
Hold **X** to see the clockwise circle appear at `b1`. The space
you leave at `a1` opens the edge of its partner at `a2`. Release
**X** and press **Z**. Pick up the new circle and cancel it with
`a2`. Finish with the two dotted circles.

### 13. Leave a Gap

The square at `b1` is turned sideways. It still combines with the
diamond at `a1`. Try picking the square first. The resulting circle
at `a1` keeps its partner boxed in. Undo and reverse the order to
open the top row. After the circles clear, look for two mirror pairs.

### 14. Cascade

Two full layers hide a second reduction. Start with the raised
diamond at `a4` and reduce it onto the raised square at `a1`. This
uncovers a square at `a4` while the new circle keeps the lower
`a1` covered. Find the opposite-flow circle buried in the top row.
Later, try a clockwise square with a counterclockwise diamond.
Their result is still clockwise.

## Deals 15–17

### 15. Interference

Pick the circle at `a1` and compare it with the diamond at `b1`.
Watch the three white lines disappear in the preview. The two
remaining lines point left and right, just like the ones at `a2`.
Try the reverse order first. What happens to the two arrows?

### 16. One Last Line

Pick the dotted circle at `a1`, move down to `b1` and hold **X**.
Tap **↑** to mirror the circle. Mix to leave two lines on the right
of the new loop. Now pick `a2` and mix it into that same space.
Only the top line survives. Clear column 3 to free the single line
at `b2`, then turn your new loop to meet it.

### 17. Cross Currents

Reduce upper `a2` onto upper `a3`. Cancel the two circles in column
1 with a quarter turn. Now the diamond under the first tile has
an open edge. Mix the raised circle into that diamond to uncover
the dotted circle below. Clear the squares on row b to free the
two-line loop. Save the mirrored pair for last.

## Deals 18–20

### 18. Entanglement

Pick the circle at `a1`, move down to `b1` and hold **X**. Tap
**→** once. Watch the blocked square at `a2` turn with the circle.
Take the circles. The square now has an open edge and already
lines up with the square at `b3`.

### 19. Out of Step

The two raised circles start a quarter turn apart. Compare them
and try turning. Both move. The unmarked circles in column 1
line up, but taking those first leaves no pairs.

Try upper `a2` with `b1` instead. Turn right once, then take the
pair. The surviving raised circle now points down. Pick `a1` and
turn it right once to meet that circle. Clear the diamonds, then
the squares.

### 20. Unified Field

Reduce upper `a4` onto upper `a3` to uncover a dotted circle.
Pick the starred dotted circle at `a1` and compare it with `a4`.
Hold **X**, tap **↑** and then **→**. Only the turn moves the
starred diamond at `b4`. It now stands upright.

Take the dotted circles. Mix the raised circle into the diamond
to make a horizontal two-line loop. Clear the plain three-line
circles and squares to open the edge of its partner at `b3`.

## Deals 21–23

### 21. Line Exchange

Pick `a1` and compare it with `b1`. The lines already agree. Hold **X**
and tap **Z** to move the solid square from the top to the lower right.
Release **X** and press **Z** again. The squares at `a2` and `b3` also
need a swap. The diamonds match as dealt.

### 22. Mirror Trade

Compare the dotted circles in column 1. While holding **X**, tap **↑**,
**→** and **Z**. Watch the solid tip follow the turn and then trade
places with the hollow one. On the plain circles at `a2` and `b4`,
flip left to right to move the hollow tip across the loop. The solid
tip stays at the top.

### 23. Crossed Wires

Both circles in column 5 can cancel the raised circle at `a2` after
a swap. Take the bottom one first and the exposed circles have marks
on incompatible lines. Undo and take the top one instead. This opens
the right edge of the dotted circle at `a4`. Use the raised dotted
circle at `a3` to clear it and uncover a partner for `b1`.

## Deals 24–26

### 24. Photon Exchange

Pick `a1` and move down to `b1`. Both arrows run clockwise.
Hold **X** to see the top line on the first circle trade places with
the lower left line on the second. Release **X** and press **Z**.
Each circle now matches the far end of its row. Clear those pairs
and take the middle column.

### 25. Split Decision

Compare `a1` with `a2`. Hold **X** and tap **↓** once. The second
tile now offers its left line. Trade and match `a2` with `b1`.
Across the gap, trade the default lines on `a4` and `a5`. Look
for a match for the newly exposed `b2`.

### 26. Double Emission

Taking the raised circle at `a2` with `a1` leaves no moves. Undo
and trade `a1` with `b1` instead. Take `b1` with `b4`. Pick the
raised `a2` and compare it with the raised `b2`. Hold **X** and tap
**↑** once to choose the second circle's lower left line. Trade.
Now `a1` can take the upper `a2`, and `b3` can take the upper `b2`.
Clear the two pairs underneath.

## At 128 × 128

Start with 20 × 20 pixel faces on a 22-pixel grid. Five columns leave
room for a rim, a shadow and cursor corners. Offset the upper layer two
pixels up and left so the lip of the lower tile shows. Keep the same
logical grid underneath.

Keep the ivory tiles, green felt, gold trim and wooden click on selection.
Above the felt, write the hints on green slate. Keep the eraser streaks
still and leave the recipe and comparison diagrams clear of chalk dust.
On the **Q.E.D.** screen, draw two opposite loops adding up to zero.
Give free tiles a bright edge. Use corners for the cursor and a full
outline for the selected tile so they stay distinct without color.
Keep the rows in place while the header enlarges the loops. Leave
room between nested outlines. Mark each line tip on the small tiles.
The footer shows the cursor's status and available actions.
Teach the free-tile rule before the first pick on deals 1 and 2.
On deal 3, show `hold x and tap ←→` above `to turn the first tile`.
Later deals show a short clue until you select a tile.
During comparison on deals 3–8, show `←→ turn first tile`. On Looking
Glass and after the first pick on deals 10–11, show the controls in
yellow and their effects in white.

    X+LEFT/RIGHT TURN FIRST TILE
    X+UP         FLIP LEFT-RIGHT
    X+DOWN       FLIP TOP-BOTTOM

When the enlarged diagram takes over the header, keep the pair status
above `X+LEFT/RIGHT TURN FIRST TILE` and `X+UP/DOWN FLIP FIRST TILE`
in the footer. On deals 12–14, show the recipe with the same faces
used on the board. Keep the turn and flip cues when a circle is
selected. For interference, show the inputs and result before the
move. While comparing, put the result beside the enlarged diagram.
For a starred first tile, show `X+LEFT/RIGHT TURN BOTH STARS`.
Keep both marks visible until the preview shows the link breaking.
On Mirror Trade and Crossed Wires, show the matching rules until
the player picks a tile. Then show all three controls on the slate.
Dropping the tile brings the rules back.

    X+LEFT/RIGHT TURN FIRST TILE
    X+UP/DOWN FLIP FIRST TILE
    X+Z SWAP FIRST TILE TIPS

On line exchange deals, label the enlarged faces `first` and `second`
with `X+Z SWAP` between them. Keep both faces visible during preview.
On photon exchange deals, show the two faces in pick order, with
`before` or `after` between them. Highlight both traded lines in orange.
Skip the clock and score.

## Editing deals

Edit [deals.json](../../pico8/feynjong/deals.json) to change the campaign.
The order in the file is the order of play. Each deal gives the name,
starting slot, optional hint, rules and rows. The first two rows are
the table. Add two more rows for a raised layer. Keep every row the
same width, up to five columns, and use `..` for a gap.

- Slots 1–5 are row a and 11–15 are row b. The cursor starts on the
  top tile in the chosen slot.
- Use the face letters from [What cancels](#what-cancels) followed
  by `+` or `-` for flow. The plain loops `across+` and `east+` have
  left and right lines or a single right line, respectively.
- An optional digit gives the orientation. For example, `A-1` turns
  the counterclockwise circle one quarter turn clockwise. Add four
  to reflect left to right before turning, as in `D+5`.
- Enable `turn`, `flip`, `reduce` and `mix` in the deal's `rules` list.
  Leave the list out for upright cancellation only.
- To link two visible tiles, enable `turn` and append `*` to both
  faces, for example `D+*` and `C-3*`. A deal can have one such pair.
- For line exchange, enable only `turn` and `flip` and mark every tile.
  Append a colon and two distinct ray numbers, solid first and hollow
  second. Count clockwise from 0 at the top in eighth turns before
  orienting the tile. For example, `A+:03` marks the top and lower
  right lines. Both numbers must name lines on the upright face.
- For photon exchange, use `["photon"]` as the only rule. Give each
  circle its distinct ray numbers followed by the flow sign. For
  example, `02+` has a top and a right line with clockwise flow.

[feynjong.spiel](../../pico8/feynjong/feynjong.spiel) tells the
[SPIEL precompiler](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/compiler/PRECOMPILER.md) to pack the layouts into
the `deals` table. Edit the JSON and leave the generated lines alone.
The cartridge reads one string per deal and runs on its own.

`make run CART=feynjong` and both export targets pack automatically.
Run `make pack-feynjong CART=feynjong` to refresh just the
[cartridge](../../pico8/feynjong/feynjong.p8), or
`python3 -B scripts/feynjong_deals.py --check` to detect stale data
without writing.

## Playtest

Run `python3 -B scripts/check-feynjong.py` for the [native checks](HILLS.md).
Try these cases at native size, too.

- **Deal select.** From launch, tap left three times and press **Z**.
  Trade the first column in Photon Exchange. Pause and restart the deal.
  Do the tiles, cursor and undo history reset? Pause again and choose
  Deal Select. Does it open on Photon Exchange?
- **Opposite flow.** Compare the ends of row a, then compare `a1` with
  `b1`. Can the player tell which pair works by watching the dots?
  Compare `a1` with `b4` in both orders. The circle and square should
  swap colors when the selection order changes.
- **Blocked tiles.** Pick `a1` and try `a2`. Only `a2` should shake
  and flash its edges. Does the player understand why it can't move?
- **The double take.** Preview both openings from the same selection.
  Only the move with `b5` should light a new free edge. Take the losing
  pair, undo it and play the six-pair route through to **Q.E.D.**
- **A quarter turn.** Try **→** with `a1` first and **←** with `b1`
  first. Hold the direction and check that it turns only once. Cancel a turn by
  putting the tile down. Take the pair, undo it and check that only
  `b1` is turned. Turn away from a preview and back. Do the tiles stay
  in view long enough to check the new orientation?
- **Half a turn.** Compare the two top corners. The enlarged square
  should stay square through both turns. Compare `a1` with the blocked
  diamond at `b2`. Can you follow each color from its outline to its
  moving dot?
- **Pinwheel.** Before holding **X**, try to spot the other dotted
  diamonds. Can you tell them apart from the squares after a turn?
  Leave the left column for last. Pick `b1`, move to `a1`, hold **X**
  and tap **←**. Both tiles should stay visible until you release **X**
  and press **Z**.
- **Looking Glass.** Try four turns on the opening pair, then flip.
  Can the player tell which two lines moved? Undo the pair and try
  picking the lower tile first.
- **Through the Glass.** Take the raised ends, undo `no pairs`, then
  try the opening across layers. Do the previews explain the difference?
- **Reduction.** Can you tell which space the new circle will occupy
  before pressing **Z**? Clear that circle, then undo twice.
- **Leave a Gap.** Compare both orders of the opening reduction.
  Which one lights a new edge on the top row?
- **Cascade.** Reduce onto a raised square. Check that the circle
  covers the same tile, then undo and check the square's angle.
- **Interference.** Try both orders. Does the preview make the change
  in flow clear? Turn one of the two remaining loops twice. Both tiles
  should stay visible with `pair ready`.
- **One Last Line.** Turn or flip a mixed loop before mixing again.
  Undo twice and check both original faces.
- **Cross Currents.** Check the raised pair for `z reduce`. After
  the cross-layer mix, undo and check that the raised circle returns.
- **Entanglement.** Watch the blocked square during a turn, a preview
  and a drop. Then take the circles and undo. Do both stars return?
- **Out of Step.** Take the unmarked circles, undo `no pairs`, then
  find a partner on the other layer for each star.
- **Unified Field.** Does flipping leave the diamond alone? Can you
  tell which lines will survive the mix after turning both stars?
- **Line Exchange.** Hold **Z** through a swap and release **X** first.
  Does the pair wait for a fresh press? Try dropping and undoing.
- **Mirror Trade.** Can you tell a misplaced tip from a reversed pair
  of tips on the plain circles?
- **Crossed Wires.** Take the lower circle in column 5 first. Undo
  `no pairs` and try the upper circle.
- **Photon Exchange.** Can you follow both orange lines into the
  preview? Trade the first column and undo. Check both arrows.
- **Split Decision.** Change the second offer, release **X** and trade.
  Try a different partner and check that shared lines stay put.
- **Double Emission.** Undo the opening dead end and trade across
  the raised pair. Do both lower tiles stay covered?

## Later experiments

These are proposed puzzle rules inspired by the diagrams. Introduce
one at a time. Keep deals 1–26 playable as they are.

### Other rules to try separately

Give each of these its own test deal before adding it to the progression.

- **Three-tile cancellation.** Give tiles signed values. Pick two free
  tiles with **Z**, then compare a third. All three must be free and
  their values must add to zero. Two `+1` tiles and one `−2` tile
  cancel together. Show the running total. Tap **X** to back up one pick.
- **Chain reactions.** After a cancellation, automatically take a pair
  if it already lines up, at least one tile just became free and there
  is only one such pair. Repeat until the chain ends or the player has
  a choice. Show the whole sequence in the preview.
- **Conservation.** Show a balance the remaining board must satisfy.
  For example, allow the counts of clockwise and counterclockwise loops
  to differ by at most one. A reduction can tip the balance. Show the
  proposed counts and explain why a move would exceed the limit.

### Preview and undo

Keep **Z** for picking and confirming. Holding **X** shows the outcome
without spending a move. Each transformation updates the drawings and
restarts the half-second wait before the board preview. Keep the last
pair visible when the move would clear the table. Release **X** to
return to the board and press **Z** to commit.

One undo restores the whole move, including replaced tiles, linked
turns and every pair in a chain. Check the deal's goal after the move
settles. Before reporting a dead end, consider every legal transformation,
selection order and group of tiles the deal allows.

### Puzzle goals

| Puzzle | Goal |
| --- | --- |
| Vacuum | Clear the table, as in all twenty-six deals. |
| Scattering | Leave just the diagram shown above the table. |
| Reduction | Use reduction or interference to reach a target tile count. |
| Conservation | Clear the board while keeping the displayed balance within the deal's limits. |

Test conservation with moves that can actually change the quantity.
Ordinary cancellation always removes one loop of each kind.
