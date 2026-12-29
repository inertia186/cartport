# SPIEL language draft 0.1

**Scripted PICO-8 Interactive Event Language**

Use the [SPIEL framework](VISION.md) to pack game data or describe
interactive scenes. The [precompiler](PRECOMPILER.md) handles the parts
known at build time. [Spieler](SPIELER.md) interprets compiled scenes
during play.

The first implementation has two build paths. The [table packer](../../scripts/spiel.py)
handles Feynjong and Oscillarium. The [scene compiler](../../scripts/spieler.py)
builds the ride and station examples. Combining both kinds of statement
in one source file is still a proposal.

The current sketch uses lowercase printable ASCII for dialogue, wraps
speech at 29 characters over three rows per page and limits choices
to 28 characters per option. Entity names fit 12 characters and verbs
fit 11. Durations and timer intervals fit 1–32767 ticks. Art comes from
fixed sprite slots in each demo's template.

## Example programs

- [Feynjong](../../pico8/feynjong/feynjong.spiel) asks for one generated table. Its
  existing Lua code runs the game.
- [Oscillarium](../../pico8/oscillarium/oscillarium.spiel) packs two tables.
  Its exhibits refer to waves by name.
- [Riverbank](examples/ride/riverbank.spiel) and [kitchen](examples/ride/kitchen.spiel)
  form one game. A player can open a window upstairs, wave at a passing
  child and see the open window from the river.
- [Station](examples/station.spiel) is a separate game. An announcement
  can interrupt a conversation or a luggage exchange.

Here is the entire wave interaction from the player's side.

```text
  on wave window
    unless window is open
      say player "all i can see is me waving."
      stop
    play player wave
    set wave_pending
```

The window's current frame answers the question *is it open?* The flag
remembers that a passenger still owes us a wave.

## Reading a source file

The build supplies the cart root and an explicit list of UTF-8 `.spiel`
files. Read them together as one program. A file can refer to a name
declared later or in another file. There is no implicit directory scan.
Compile the examples above separately, keeping the two ride files
together.

- Write one statement per line. Indent each block by two spaces. A
  dedent ends a block. Reject tabs, skipped levels and empty blocks.
  Ignore blank lines and text from `#` to the end of the line outside
  a string.
- Names match `[a-z][a-z0-9_]*`. Keywords have meaning in their grammar
  position, so `open` can be both a verb and a frame. Display underscores
  as spaces in action menus. Numbers are unsigned decimal integers.
- Double quotes enclose single-line strings. Use `\"` for a quotation
  mark and `\\` for a backslash. Report text the cart cannot display at
  build time. Never silently truncate a line or option.
- In the forms below, uppercase words stand for values, brackets mark
  optional words and `...` allows more of the preceding value. Authors
  type the lowercase words literally.

### Which lines can contain other lines?

| Where | Allowed statements |
| --- | --- |
| Top level | `pack`, `start`, `flag`, `actor`, `object`, `item`, `room`, `fallback` |
| Inside an actor, object or item | `frame`, `animation` |
| Inside a room | `place`, `every`, `on` |
| Inside a handler, branch or option | [Actions](#writing-actions), including nested branches and choices |
| Inside `choose` | `option` only |

Only entity declarations can omit their block when they have no children.
Statements such as `place`, `pack` and `say` always occupy a single line.

## Build instructions

```text
pack "PATH" as OUTPUT
```

The game registers each output with its packer and destination. Paths
resolve inside the cart root. For Feynjong, `pack "deals.json" as deals`
passes the existing JSON to the [deal packer](../../scripts/feynjong_deals.py)
and replaces only the contents of the marked `deals` table. SPIEL has
no tile vocabulary. Another game could register a sprite region or sound
slots in the same way.

Any number of pack instructions can accompany a story. A program of
pack instructions alone ends here. It adds no interpreter, entry point
or event data. A build checks every input, reference and write region
before changing the cart. Reject unknown outputs, paths outside the
cart, conflicting writes and overflow. Rebuilding unchanged inputs must
produce identical bytes.

## Declaring a story

```text
start ROOM
flag FLAG
actor NAME sprite N
object NAME sprite N
item NAME sprite N
room ROOM
  place NAME at X Y [hidden]
  every N ticks emit EVENT
```

A story has one starting room. Declare each room, flag and entity once
across the program. Actors speak and move, objects are fixtures, and
items can go into inventory. The player is an ordinary declared actor
named `player`. Each room places the player once. Place each other
entity at most once per room. Placements, timers and handlers are
independent lists and can appear in any order.

For the first sketch, a sprite is an existing 8 by 8 tile, numbered
0–255. Coordinates locate its top left in pixels from the top left of
the screen, with both axes in 0–120. Draw in placement order. A visible
placement with actions is selectable by name, even when sprites overlap.
The art in the examples is specified by slot only.

An entity declaration may have an indented block of named frames and
animations. The two forms are `frame NAME N` and
`animation NAME every N ticks frames SPRITE ...`. The window has two
poses. The kid's wave lasts 20 ticks.

```text
object window sprite 16
  frame open 17

actor kid sprite 4
  animation wave every 5 ticks frames 5 6 5 6
```

The declared sprite supplies the initial frame `idle`. Frame and
animation names belong to their entity and must be distinct, including
`idle`. An animation plays its nonempty list of sprite numbers once,
holding each for the stated duration, then reveals the current frame.

| Lifetime | What it remembers |
| --- | --- |
| Game | Flags, initially false. Each entity's current frame. Each item's location. |
| Room visit | Positions, visibility, running animations, timers and pending events. Recreate these on entry. |
| Handler | Next instruction, unfinished waits and any open dialogue choice. |

An item has at most one starting placement in the game. An unplaced
item starts offstage. Only an item located in the current room can be
drawn or selected there, even after `show`. A carried or removed item
stays absent from its original room on a return visit. Starting a new
game resets all state.

## Choosing what runs

Each `on` begins a nonempty action block inside a room. Each `fallback`
begins one at the top level. There is at most one handler per exact
trigger in its scope.

| Form | Trigger |
| --- | --- |
| `on enter` | The room has been set up, before input begins. |
| `on leave` | A transition is about to discard this visit. |
| `on VERB TARGET` | The player picks an action for a visible placement. |
| `on use ITEM with TARGET` | The player applies a carried item to a visible placement. |
| `fallback VERB` | A requested action has no exact handler in this room. |
| `on event EVENT` | The room's matching timer comes due. |

Verbs such as `wave` or `climb` come from the author. Reserve `event`,
`enter`, `leave` and `use` for their special forms. Offer a target's
verbs in source order. A game can also offer a common verb like `look`
on every target by declaring `fallback look`. Append these verbs in
declaration order, skipping duplicates. With an item selected the player
may try it on any visible target. Try the exact pair, then `fallback use`,
then a neutral refusal. Only offer `use` with a carried item. Hidden
targets cannot be selected.

Speech, movement and visual actions require a placement in the handler's
room. For a fallback, check that requirement in every room. Inventory
actions and tests refer to game state and can use unplaced items.

## Writing actions

| Form | Effect |
| --- | --- |
| `set FLAG`, `clear FLAG` | Write true or false. Repeating the operation is harmless. |
| `if TEST`, `unless TEST` | Run the indented block if the test is true or false, respectively. An optional sibling `else` handles the other result. |
| `show NAME FRAME [at X Y]` | Set the persistent frame, make the placement visible, cancel its animation and optionally reposition it. |
| `hide NAME` | Hide the placement and cancel its animation. Keep its frame. |
| `play NAME ANIMATION` | Start or replace an animation and continue immediately. |
| `wait NAME` | Pause until that entity's animation finishes. Continue immediately if idle. |
| `move ACTOR to X Y over N ticks` | Move in a straight line. Resume on arrival. |
| `say ACTOR "TEXT"` | Show the speaker and wrapped text. Wait for acknowledgement of each page. |
| `choose` | Display the indented options and wait for one selection. |
| `give ITEM` | Transfer the item to the player from its current location. A second grant never duplicates it. |
| `remove ITEM` | Move a carried item offstage. If absent, do nothing. |
| `go ROOM` | End this handler, run leave cleanup, discard the visit and enter the destination. |
| `stop` | Return from the entire handler, even inside a branch. |

A test is exactly one of `FLAG`, `NAME is FRAME` or `has ITEM`. Nest
branches for multiple conditions. A playing animation does not affect
frame tests. A choice contains two or more distinct `option "TEXT"`
blocks. Run only the chosen block, then continue after the choice.

```text
  on talk porter
    choose
      option "any news of my luggage?"
        if has suitcase
          say porter "you're holding it."
        else
          say porter "i'll need your claim ticket."
      option "when is the next train?"
        say porter "which way are you facing?"
```

Falling off the end returns control to the caller. Keep `on leave`
immediate, allowing only flag updates, tests and `stop`. Allow `go`
only in player actions and fallbacks. This keeps room transitions
from recursively triggering other transitions.

## When a boat or train arrives

Use 30 story ticks per second. Durations and timer intervals are positive
integers. Each timer first fires one full interval after entry completes,
then repeats at that interval. Each event needs exactly one timer and
one handler in its room.

1. Advance animations, movement and timers. Record one pending occurrence
   per event. Ignore a tick of a timer whose event is already pending
   or running. The timer keeps its original cadence.
2. Finish the current line of dialogue, move or animation wait before
   interrupting. A choice can be suspended with its cursor intact. Run
   immediate actions together until a wait, a choice or the handler ends.
3. When idle, at a choice, or immediately after a line or wait finishes,
   service pending events in timer declaration order before proceeding.
   An event owns input until it returns. Events never interrupt each
   other. Resume the suspended handler at its next instruction or
   restore the choice. Never replay earlier actions or
   reuse the button press that dismissed a line.
4. On a room change, cancel all old timers and pending events. A
   completed visit's instructions can never resume in the new room.

For example, the porter removes the ticket before saying "right. one
brown suitcase." If the train arrives during that line, the announcement
waits for the player to finish reading. When the announcer finishes,
the next instruction is `give suitcase`.

## Writing a life

Keep [Monkey Lives](SPIELER.md#monkey-lives) in a separate
`.lives.spiel` file. The test runner reads these files. The story
compiler rejects test instructions so they cannot ship with a game.

```text
life upstairs
  tap right
  expect target stairs
  tap z
  expect room kitchen
  wait 177 ticks
  expect visible kid false
  wait 2 ticks
  expect visible kid true
```

Each `life NAME` starts a fresh game. Give it a unique name other than
`monkey`, at least one expectation and at most 4096 ticks.

- `tap BUTTON ...` presses all listed buttons together for one tick
  and releases them for one tick. Use `left`, `right`, `up`, `down`, `z` or `x`.
- `wait N ticks` advances the game with all buttons released.
- `expect FIELD VALUE` checks the last completed tick without advancing
  time. Try `room`, `target`, `verb`, `item`, `speaker`, `page`, `choice`
  or `saved_choice`. Choice numbers start at 1.
- `expect FIELD NAME VALUE` checks a named property. Use `frame` with
  a pose name, or `visible`, `has`, `taken` and `flag` with `true` or
  `false`. Flags used by the story start out false. An unknown name
  or absent field fails the check.

## Checks for the first implementation

Report errors with source file, line, offending name and reason. Check
references across files, including placement in the handler's room,
entity kinds, frame names and timer pairs. Reject duplicate definitions,
unknown actions, invalid nesting and out-of-range values before writing.

| Try this | Expected result |
| --- | --- |
| Build only the Feynjong example against the current cart | The same 26 deals, byte-for-byte identical cart, zero interpreter code. |
| Change `open` to `opne` in `show window open` | A diagnostic at that line names the unknown frame and its owner. Cart unchanged. |
| Wave with the window shut | A reflection joke. The next boat passes without a reply. |
| Open, wave twice before a boat, then let two boats pass | One reply on the first pass. The second passes quietly. |
| Wave, leave before the boat arrives, return | The river view shows the open window. The kitchen starts a fresh timer with no greeting pending. |
| Interrupt the porter's choice | Restore the highlighted option. The dismissal button does not select it. |
| Interrupt after the porter takes the ticket | Resume with the suitcase grant. End with one suitcase and no ticket. |

Keep the compiled instruction encoding, art allocation and Lua integration
open until we measure a cart. The first draft leaves out arbitrary Lua,
loops and user-defined functions. Repeating scenes use room timers.
