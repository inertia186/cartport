# Oubliette hills

**All three measured hills reached their targets.**
Players can spend a turn to locate a sound as proposed in the
[vision](VISION.md). All 256 sampled views redraw below half the CPU budget.
The climb left 1,008 tokens free. After [feature spending](#feature-spending),
the full cartridge uses 8,139 of 8,192 tokens, leaving 53 free.

| Hill | Baseline | Current | Target | Measure from the Cartport root |
| --- | ---: | ---: | ---: | --- |
| Directional listening | 0/72 | 72/72 | 72/72 | `python3 -B scripts/measure-oubliette.py listen` |
| Warm dungeon views below half the CPU budget | 251/256 | 256/256 | 256/256 | `python3 -B scripts/measure-oubliette.py render` |
| Free cartridge tokens | 639 | 53 | ≥1,000 at end of climb | `python3 -B scripts/measure-oubliette.py tokens` |

All three baselines reproduced twice on 2026-12-20 at
`43acafd17065da73ad8607b0d8ab5765b5e1d592` with macOS, Python 3.15.2 and
PICO-8 0.2.7 in `/Applications`. The [runner](../../scripts/measure-oubliette.py)
reads the working [cartridge](../../pico8/oubliette/oubliette.p8) and uses
temporary carts. No sibling checkout, network or wall clock enters the score.
The fixed cases and budget checks draw on Hive Together's replay and request
budget hills.

## Directional listening

One point is a correct direction in the active message after **Listen**.
Seed 7 starts each case. A single monster starts three tiles away and moves
one tile closer. Test all six species, four player headings and three unseen
directions (right, behind, left). Facing north with a rat to the east,
either “east” or “right” earns the point. Facing east with a wraith behind,
“west” or “behind” works. The baseline says `listen...` in every case.

**Climb.** Improve how Listen finds a real source or reports its direction.
The runner matches whole English direction words and rejects conflicting
directions. Four empty corridors must stay quiet. Listening still costs one
turn, preserves food, HP, position and heading in these cases, and lets the
monster act. Hard-coded fixture answers and changes to enemy movement earn
no credit.

**Regression check.** The [native suite](../../scripts/check-oubliette.py)
checks all 72 directions plus 24 head-on cases, empty corridors, blocked
paths, ties, range, combat priority and the menu input path. The runner
finds Listen by name so menu order can change without changing the 72
cases or the four quiet controls. The input checks verify that X then Z
listens with or without food.

**Ceiling.** This score tests text in a straight corridor. It cannot judge
audio, whether the clue fits on screen, or whether a player acts on it.

## Warm dungeon views

One point is a second draw with native `stat(1) < 0.5`, extending the
[existing creature budget](../../scripts/check-oubliette.py) to generated
views. For each seed 1–64, generate floor `1 + (seed % 4) * 3` as in the
[layout checks](../../scripts/check-oubliette-layout.py). From the arrival
tile, face north, east, south and west in turn. Force a draw, flip, then
force the measured draw. The comparison runs before rounding.

| Seed | Floor | Heading | CPU fraction at baseline | After wall lookup change |
| ---: | ---: | --- | ---: | ---: |
| 25 | 4 | South | 0.5001 | 0.4276 |
| 43 | 10 | East | 0.5037 | 0.4294 |
| 43 | 10 | South | 0.5055 | 0.4303 |
| 59 | 10 | East | 0.5007 | 0.4260 |
| 59 | 10 | South | 0.5075 | 0.4317 |

**Climb.** Remove one source of redundant rendering work. Compare native
framebuffers and palettes before and after on the same views. Keep the
pixels, gameplay RNG and inputs identical. Skipping a draw, hiding an actor
or moving work outside the measured frame earns no credit.

**Regression check.** The native suite runs `python3 -B scripts/measure-oubliette.py check-render`.
It uses the same 256 views as `render` and fails on any miss. It caught all
five misses on `b7007f7`. After the change, the highest reading was 0.4324
on seed 25 facing east. Framebuffers, palettes, scanline selectors and RNG
state matched `b7007f7` byte for byte across all 256 views.

**Ceiling.** The score measures CPU headroom. It cannot establish dropped
frames. This sample omits cold draws, most dungeon positions, input handling
and browser performance.

## Free cartridge tokens

One point is one free PICO-8 code token. The baseline used 7,553 of 8,192.
Directional listening spent 89 tokens, bringing usage to 7,642. The compact
action strip spent another 100 and the wall lookup used two more, bringing
usage to 7,744 at `7c284e7` (448 free). The runner appends 1,000 three-token
assignments to a temporary copy and subtracts 3,000 from
PICO-8's reported total. PICO-8 can stay open on the size error, so the
runner bounds the wait and requires the native count.

**Climb.** Simplify one piece of code while preserving behavior, appearance
and the other scores. Count the entire cartridge. Dropping features, pruning
callbacks or shifting code into an external loader earns no credit.

**Regression check.** The native suite runs
`python3 -B scripts/measure-oubliette.py check-tokens` and fails below 53
free tokens. The original 1,000-token check rejected `7c284e7`. When a feature
intentionally spends part of the reserve, record its cost here and adjust
the check in the same commit.

**Verification.** Each step reproduced its token count twice and passed the
native suite, 64 layout seeds, 72 listening cases, four quiet controls and
256 warm draws. All 90 fixed scenes matched the pre-climb captures at every
step. Comparing the final cart with `7c284e7` also gave identical framebuffers,
palettes and RNG state across the 256 views. A temporary replay of 48 inputs
on each of 64 seeds matched the recorded player, inventory, enemy, item,
menu, message and RNG state after each input.

**Ceiling.** Free tokens measure room for code. They say nothing about
compressed size, CPU cost or readability. Record later feature spending
separately so the reserve can serve its purpose.

### Feature spending

On 2026-12-21, floor and ceiling motion spent 141 of the 1,008 tokens
available at `fc63126`. Two full-cart measurements confirmed 867 free.
All 256 settled views matched the previous framebuffer and palette bytes.
The same views with a five-pixel right turn peaked at 0.4381 CPU. Baking
the backdrop on the first draw of seed 7 went from 1.7612 to 2.1836 CPU.

On 2026-12-21, [turn feedback](README.md#turn-feedback) spent 114 of the
867 tokens available at `d5cda05`. Two full-cart measurements confirmed
753 free. Replaying 48 saved Monkey Lives input sequences against the new
cart matched all recorded fields except messages across 22,973 events.

On 2026-12-21, [contextual hints](README.md#contextual-hints) spent 81 of
the 753 tokens available at `7fd811d`. Two full-cart measurements confirmed
672 free. Replaying 24 Monkey Lives recordings from that commit matched
all 10,577 events, including messages.

On 2026-12-21, [breadcrumbs](README.md#breadcrumbs) spent 223 of the 672
tokens available at `00ef4a9`. Two full-cart measurements confirmed 449
free. All 10,577 events matched across 24 Monkey Lives replays. A separate
pass marked every tile in the 256 warm views, with the idle hints visible,
10 HP and two blade notches. The highest CPU reading was 0.4542.

On 2026-12-21, [gold rewards](README.md#gold-rewards) and their turn
feedback spent 33 of the 449 tokens available at `177462b`. Two full-cart
measurements confirmed 416 free.

On 2026-12-21, [blade scaling and warnings](README.md#blade-notches-and-keys)
spent 46 of those 416 tokens. Two full-cart measurements confirmed 370
free. Native checks cover all four damage rolls against regular and elite
enemies at levels 1–14 with zero through three notches, then exercise a
key, a broken notch, a throw and two replacement notches.

On 2026-12-21, [unlabeled potions](README.md#unlabeled-potions) spent 306
of the 370 tokens available at `b181e67`. Two full-cart measurements
confirmed 64 free. The renderer fixture outgrew its test cart. Removing
its extra startup wrapper and single-iteration facing loop kept the same
two seeds, four theme and heading pairs, monster poses and assertions.

On 2026-12-21, [wall sounds](README.md#wall-sounds) spent two of the 64
tokens available at `2af261f` to select a knock by floor theme. Two full-cart
measurements confirmed 62 free. The waveforms and knocks use eight SFX slots.

On 2026-12-21, [combat sounds](README.md#combat-sounds) spent 12 of the 62
tokens available at `1a0680d`. Two full-cart measurements confirmed 50 free.
The renderer test cart exceeded its limit by nine tokens. Sharing the
expected random value for seed 99 and using the atlas byte addresses
directly kept all its scenes and assertions.

On 2026-12-21, [room landmarks](README.md#room-landmarks) used 155 tokens.
Simplifying room connections, starting direction and lookup tables freed
161 compared with `8e5ade7`. Two full-cart measurements confirmed 56 free,
up from 50. Across 64 seeds, the layout, starting direction, room bounds,
monsters, loot, prisoner offers and next random draw matched the old cart.

On 2026-12-22, showing the [chest item](README.md#gold-rewards) alongside
gold and lock wear spent five of the 56 tokens available at `c4326cd`.
Two full-cart measurements confirmed 51 free.

On 2026-12-22, [stacking hidden potion effects](README.md#unlabeled-potions)
and sharing the landing code freed two tokens compared with `7fdc76e`.
Two full-cart measurements confirmed 53 free.

## Recording a climb

Run the relevant measure twice. A successful command means the measurement
completed. Compare its score to the target. Before keeping a change, run
`python3 -B scripts/check-oubliette.py` and
`python3 -B scripts/check-oubliette-layout.py` from the repo root, including
the full-cart startup check. Use the [game spec](README.md) for visual checks.

Keep one improvement per commit and log its score below. Record changed
fixtures, runtime drift and measurement corrections separately. For a hold,
record the excluded cases, evidence, reason and reopening condition. No
cases are held. When a target is reached, add a regression check for it.

| Date | Hill | Climb | Score | Cart commit |
| --- | --- | --- | ---: | --- |
| 2026-12-20 | Listening | Baseline | 0/72 | `43acafd` |
| 2026-12-20 | Warm views | Baseline | 251/256 | `43acafd` |
| 2026-12-20 | Free tokens | Baseline | 639 | `43acafd` |
| 2026-12-20 | Listening | Find the closest creature down an open passage and describe its direction. Both runs passed all four quiet controls. | 72/72 | `:/^Give Oubliette directional listening` |
| 2026-12-20 | Warm views | Index the grid directly as rays step toward the solid perimeter. Reuse the hit tile index for the wall face. Both runs passed. | 256/256 | `:/^Speed up Oubliette wall raycasts` |
| 2026-12-21 | Free tokens | Share player defaults and simplify sprite, palette and state initialization. (+175) | 623 | `:/^Share Oubliette startup and restart defaults` |
| 2026-12-21 | Free tokens | Reuse neighbor counts and simplify grid, grate and loot placement. (+73) | 696 | `:/^Simplify Oubliette floor generation` |
| 2026-12-21 | Free tokens | Share pickup movement, grate inspection, menu entries and enemy distance checks. (+171) | 867 | `:/^Reuse Oubliette action and combat logic` |
| 2026-12-21 | Free tokens | Share viewport clipping, camera projection and wall strip drawing. (+141) | 1,008 | `:/^Share Oubliette rendering calculations` |

## Checked separately

**Lost feedback fixed.** The seed-7 probe retained 11/22 acquisition
messages. A flanking slime erased every contested pickup and purchase.
The native regression now verifies all 22 results, including both HUD rows
under attack. It also covers the floor-one playtest where a flanking bat
hid a failed Eat and a slime kill that earned level 2.

## Future hill for automated playtesting

**How long does careful health management pay off?** In an earlier version,
an experienced player could breeze through floor 25. In the December 2026
playtest, the player stopped watching HP and died on floor 6 with 23 potions
left. Preserve the risk of that surprise. Check whether attentive players
can keep getting farther while still having to decide when to heal, fight
or leave.

**Measure.** Compare the percentage of runs reaching each floor, especially
6, 15 and 25. Only compare the two Survival Monkey policies to isolate the
choice to throw a potion under attack. Different inputs change later random draws, so a shared
starting seed does not guarantee identical later floors.

**Ceiling.** Watch for both extremes. Does everyone coast to floor 25, or
do careful players hit the same wall as careless ones? Widening the survival
gap by killing careless players earlier proves little. Replays cannot tell
us whether a decision felt tense or a death felt fair.

### Monkey Lives

Inspired by [Steve Capps' Monkey](https://folklore.org/Monkey_Lives.html),
the [runner](../../scripts/monkey-lives.py) feeds presses, short holds and
releases through `btn`, `btnp` and `_update60` in [temporary native
carts](../../scripts/pico8_check_cart.py). It costs no shipping cart tokens.

| Mode | How it plays | What to check |
| --- | --- | --- |
| Monkey | Press random buttons alone or together for one to four frames. Python seeds these choices separately from the game. | Crashes, extra turns, invalid positions, menu cursors, inventory and HP. |
| Curious Monkey | Remember paths, seek the nearest unvisited opening, collect visible loot and descend. | Whether exploration reaches deeper floors without deliberate healing. |
| Survival Monkey | Also turn toward threats after losing HP and manage healing. | How often each potion rule gets the player farther. |
| Greedy Monkey | Play like Survival's `between` policy and spend even the last key on a chest. | Whether chest rewards cover the cost of forcing grates. |
| Shopper Monkey | Play like Greedy, seek visible prisoner doors and return for supplies after saving up. | Which offers are affordable and what a detour costs. |
| Veteran Monkey | Play like Shopper, but finish exploring F1–3 before taking the grate. | Whether extra experience and supplies justify the risk of staying longer. |

The [test fixture](../../scripts/monkey-lives.lua) approximates what a
player can see. It reads nearby openings, the tile ahead, and the first foe
up to four tiles down a clear hall. It tracks steps and headings from the
entrance. It has no route to the grate in advance. The explorers bump
enemies to save blade notches. Curious and Survival reserve one key for
the grate. Greedy, Shopper and Veteran open every chest they reach with a key.
Without a key the explorers leave chests locked and try to break grate locks.

Shopper notices a door beside it or up to four tiles straight ahead.
A wall or enemy blocks the search. It learns the item and price by
opening the menu. It buys rations, shields, blade notches and iron keys.
It passes up potions because it follows Greedy's food-only healing rule.
If short on gold, it leaves and tries to retrace visited squares once it
can pay. It forgets the offer when it changes floors.

Veteran shares Shopper's combat, food, key and trade decisions. On F1–3
it remembers the grate when it sees it one square ahead. It looks for
other unvisited squares reachable along known paths, then takes the
shortest known route back to the grate. Each new floor clears that
memory. From F4 onward it takes the grate as Shopper would.

Both Survival policies try to eat at or below 70% HP when no enemy is in
sight ahead, HP did not fall on the last input and no grate or pickup
takes priority. `between` relies on food. `early` also throws a potion
immediately after a hit leaves it at or below 70% HP. It uses X, Up, Z
without knowing the result. Earlier runs with drinkable potions used
different strategies.

Run from the Cartport root with Python 3.10+ and native PICO-8. Set
`PICO8_BIN` if the binary is outside the usual macOS app location.

```sh
# One seed, all policies, with an automatic replay of each run.
python3 -B scripts/monkey-lives.py

# Use a new output directory. Without --output the runner prints a temporary path.
python3 -B scripts/monkey-lives.py --seeds 200 --limit 2048 --output /tmp/oubliette-200
python3 -B scripts/monkey-lives.py --replay /tmp/oubliette-200/curious-28.json

# Compare the two key strategies with the same healing rule.
python3 -B scripts/monkey-lives.py --mode paired --seeds 32 --output /tmp/keys

# Keep Greedy's key and healing rules. Let only Shopper trade.
python3 -B scripts/monkey-lives.py --mode shop-pair --seeds 32 --output /tmp/shops

# Compare Shopper and Veteran with the same shopping and combat rules.
python3 -B scripts/monkey-lives.py --mode veteran-pair --seeds 200 --output /tmp/veterans

# Compare saved policies, even across revisions. Both directories must exist.
python3 -B scripts/monkey-lives.py --compare /tmp/keys between /tmp/keys greedy
```

Use `--mode monkey|curious|survival|greedy|shopper|veteran`, `--healing between|early` and
`--first-seed` to narrow a run. Each recording includes the cart's SHA-256,
seed, exact inputs and observed events. A fixed Z press starts the game.
Each subsequent byte stores six button bits and two bits for extra held
frames, followed by a release. A fresh process replays those inputs without
consulting the strategy and reports the first differing event. It compares
player stats, position, heading, menu state, entity counts, gear wear, the
lethal attacker and messages. Hidden enemy positions and rendered frames
are outside that comparison.

`summary.json` counts each floor actually visited once per run, even if a
player returns to it. A long fall gives no credit for skipped floors.
It also records percentages by floor, supplies used
and left, gear losses and killing blows. Runs that exhaust the input budget
count separately from deaths. The [native suite](../../scripts/check-oubliette.py)
checks the last-key choice on seed 1, rejects mismatched batches and
deliberately corrupts an event to test replay detection.

Each recording's `trades` list gives the input number, floor, item,
price and wallet at first inspection and at purchase. Returning to the
same prisoner counts as one offer. Only opened menus count, so a missed
door and a floor without a prisoner both yield zero offers. The summary
counts offers affordable at first inspection, purchases, purchases after
saving up, gold spent and items bought. Older tapes still replay without
trade data.

`--mode paired`, `--mode shop-pair` and `--mode veteran-pair` each write
`comparison.json`. The default batch keeps the last-key comparison there,
writes Greedy versus Shopper to `shopping.json` and writes Shopper versus
Veteran to `veteran.json`.
Each pair shows both outcomes, the change in deepest
floor reached (right minus left), and the first differing input and event.
The title tap produces event 0. Input 1 produces event 1. A null index
means the sequences matched. The `identical` count shows how many ties
had the same inputs and events. Once decisions differ, later encounters
and loot can differ too.

Totals run left to right. Counts include keys spent on chests and grates,
attempts to force each kind of lock, broken notches and gold left at the
end. `last_key_chest` is a subset of `chest_key`. Older recordings without
lock counts omit those totals. `--compare` reads two saved batches with
matching seed sets and input limits and writes a new comparison directory.
It records both cart hashes. Only `--replay` reruns a saved tape, and that
requires the original cart.

**Pilot on 2026-12-21 at `d5cda05`.** A temporary native PICO-8 test ran
two random input patterns on seeds 1–32. Each run ended at death or after
512 button taps. The weighted pattern favored forward movement and included
short menu sequences. Neither pattern used observations to choose actions.

| Input pattern | Taps | Deaths | Alive at limit | Reached floor 2 |
| --- | ---: | ---: | ---: | ---: |
| Uniform random | 9,883 | 19 | 13 | 0 |
| Weighted random | 11,066 | 17 | 15 | 0 |

All 20,949 recorded events matched on replay. The turn, position, HP and
inventory checks passed. No run left floor 1, so the pilot tells us
nothing about difficulty at depth.

**Correction to the first full run.** Treat the Survival results below as
historical. The playtester mistook every square ahead for a prisoner door
whenever the floor had a prisoner. Both Survival policies skipped potions
on those floors. Rerun the comparison before drawing balance conclusions.
The corrected playtester checks only the square ahead. On seed 1 with the
80% prisoner chance, the earlier regression checked the first decision where the
policies differ. After a rat flanks the player, `early` drinks a potion
and `between` turns to fight.

**First full run, 2026-12-21.** With the same cart at `d5cda05`, Python
3.15.2 and PICO-8 0.2.7, each policy played seeds 1–200 with a 2,048-input
limit. All 800 runs replayed successfully across 331,529 inputs, excluding
the title tap. Only the random Monkey hit the limit (24 runs).

| Policy | Reached floor 2 | Floor 6 | Floor 7 | Deepest floor |
| --- | ---: | ---: | ---: | ---: |
| Monkey | 0 | 0 | 0 | 1 |
| Curious | 90 | 1 | 0 | 6 |
| Survival, between fights | 176 | 40 | 20 | 9 |
| Survival, early potion | 175 | 49 | 12 | 9 |

On seed 28, Curious Monkey died on floor 6 with nine potions left. Across
the 200 starting seeds, early healing went farther 63 times, tied 91 times
and fell short 46 times. Both Survival policies had a median of floor 4.
The advantage at floor 6 reversed at floor 7. Neither strategy reached
floor 15 or 25, so these runs leave late-game scaling open.

**Gold playtest, 2026-12-21.** A player reached F8 with 758 gold and
19 potions. The prisoner offered one more potion for 18 gold. To isolate
income from combat, keep prices, prisoner placement and treasure unchanged.
We ran both corrected Survival policies on `177462b` and the cart with
only the gold changes (SHA-256 prefix `b30b81592194`) using
`python3 -B scripts/monkey-lives.py --mode survival --seeds 32 --limit 2048`.
All 64 pairs took identical inputs. Across 39,415 events, only gold and
the coin text in kill messages changed.

| First arrival | Runs | Median gold before | Median gold after |
| --- | ---: | ---: | ---: |
| F3 | 57 | 54 | 14 |
| F6 | 24 | 223.5 | 63 |
| F8 | 7 | 383 | 106 |

Kills supplied 2,035 of the 2,531 gold carried into F8 before the change
and 205 of 701 afterward. Neither policy shops. All seven F8 arrivals
could still afford any single offer, so check how much a human player
actually spends on the way down.

In a temporary probe, record the price and wallet the first time the
player faces each prisoner's door from one tile away. On F1–2, saving
the last key for the grate left 3 of 23 offers affordable, down from 11.
Repeating the same seeds on the new cart, always using a key on a chest
or trying to break the lock without one, made 15 of 30 offers affordable.
Opening chests changes later encounters, so the two strategies see
different doors.

**Blade playtest, 2026-12-21.** Repeat the gold playtest with the
level 7 and 10 melee bonuses tied to held notches. All 64 new runs
replayed successfully. Compared with the gold-only cart, 55 runs matched
every recorded input and event. The other nine first differed on a
melee hit at level 7 or 8 with no notches left. On seed 28 with healing
between fights, a bat survived the first swing and hit back for 4 HP.
Two runs ended a floor or two earlier and 62 reached the same floor.
Only 11 runs reached player level 10. The Survival policies never throw
shards, so these runs say little about when players will spend one.

**Unlabeled potion playtest, 2026-12-21.** Both Survival policies played
seeds 1–32 with a 2,048-input limit. All 64 runs replayed successfully
across 26,945 inputs. The 106 throws produced 38 fires, 25 freezes, 33
heals and 10 hidden changes. Five grates sent the player down three floors
and three sent the player up one. All other descents went down one floor.
The old healing comparison no longer applies. Watch whether players
recognize that food is their reliable way to heal, and whether they can
afford to save a bottle for a crowded room.

**Last-key playtest, 2026-12-22.** On the cart at `e43ad3f`, run
`python3 -B scripts/monkey-lives.py --mode paired --seeds 32`. All 64
runs replayed across 26,865 inputs. Eighteen pairs had identical inputs
and events. The other 14 first differed at a chest with one key left.
Greedy reached a deeper floor in ten and a shallower floor in four.
Across all seeds, Greedy spent 16 last keys on chests, attempted 431
grate breaks and lost 33 notches to locks. Survival attempted 287 grate
breaks and lost 16 notches. Neither strategy shops, so extra gold cannot
help either one survive.

**Shopper playtest, 2026-12-22.** On the cart at `95a9a2b`, run
`python3 -B scripts/monkey-lives.py --mode shop-pair --seeds 32`.
All 64 recordings matched on a second run. Shopper could afford 6 of
31 offers on F1–2 at first inspection and 5 of 8 on deeper floors.
It passed up one affordable potion, bought ten items immediately and
returned for six more. The 345 gold paid for six rations, four shields,
three keys and three blade notches.

Shopper went deeper on four seeds, tied on 20 and fell short on eight.
On two of those eight it never bought anything. Turning to inspect a
door or doubling back can change the fight. Neither monkey reached F7,
so this sample leaves the F8 gold supply an open question.

**Veteran playtest, 2026-12-22.** On the cart at `d692c27`, Shopper and
Veteran played seeds 1–200 with a 2,048-input limit. All 400 runs ended
in death and replayed exactly. Veteran went deeper on 76 seeds, tied on
75 and fell short on 49. The median final floor rose from F3 to F4.

| Strategy | Reached F4 | F5 | F6 | F7 | F8 | Deepest | Purchases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shopper | 96 | 42 | 18 | 8 | 2 | F9 | 107 |
| Veteran | 106 | 75 | 42 | 15 | 4 | F8 | 237 |

The F6 gain held outside the original 32 pilot seeds. On seeds 33–200,
34 Veterans reached F6 and 17 Shoppers did. More exploration also gave
Veteran more chances to shop. It inspected 448 offers and spent 5,225
gold across all runs. Shopper inspected 255 and spent 2,240.

The six F8 arrivals carried 63–159 gold. None inspected a prisoner offer
on F8, so this sample still leaves spending at that depth untested.

**Next step.** Watch an [uncoached first-time playtest](VISION.md#what-to-preserve)
before setting a balance target. Keep difficulty unchanged for now. Future
strategies could model a novice, a cautious explorer, a monster hunter, a
treasure hunter and a player rushing the grate.
