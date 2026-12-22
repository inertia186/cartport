# Oubliette hills

**All three measured hills reached their targets.**
Players can spend a turn to locate a sound as proposed in the
[vision](VISION.md). All 256 sampled views redraw below half the CPU budget.
The climb left 1,008 tokens free. After [feature spending](#feature-spending),
the full cartridge uses 7,325 of 8,192 tokens, leaving 867 free.

| Hill | Baseline | Current | Target | Measure from the Cartport root |
| --- | ---: | ---: | ---: | --- |
| Directional listening | 0/72 | 72/72 | 72/72 | `python3 -B scripts/measure-oubliette.py listen` |
| Warm dungeon views below half the CPU budget | 251/256 | 256/256 | 256/256 | `python3 -B scripts/measure-oubliette.py render` |
| Free cartridge tokens | 639 | 867 | ≥1,000 at end of climb | `python3 -B scripts/measure-oubliette.py tokens` |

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
`python3 -B scripts/measure-oubliette.py check-tokens` and fails below 867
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

**One fix for lost feedback.** In the seed-7 probe, six pickups and five
prisoner purchases kept their acquisition message when safe. In all eleven
repeats with a flanking slime, the hit replaced that message before the
draw (11/22 retained). The items still arrived. Exercise both outcomes in
one regression when fixing the shared message handling. Preserve damage and
shield-loss feedback too.

## Future hill for automated playtesting

**How long does careful health management pay off?** In an earlier version,
an experienced player could breeze through floor 25. In the December 2026
playtest, the player stopped watching HP and died on floor 6 with 23 potions
left. Preserve the risk of that surprise. Check whether attentive players
can keep getting farther while still having to decide when to heal, fight
or leave.

**Proposed measure.** Replay legal inputs in the native cart across hundreds
of fixed starting seeds, using only information available to the player.
Keep exploration and combat rules the same and vary when the player heals.
Compare a player who checks HP only between fights with one who also checks
before spending a turn in danger. Record the exact rules and repeat each
run to verify the result. Different actions can change later random draws,
so a shared starting seed does not guarantee identical later floors.

Report the percentage of runs reaching each floor, highlighting floors 6,
15 and 25. Track supplies spent and left at death, gear wear and killing
blows. Then compare a novice, a cautious explorer, a monster hunter, a
treasure hunter and a player rushing the grate on the same seeds.

**Ceiling.** Watch for both extremes. Does everyone coast to floor 25, or
do careful players hit the same wall as careless ones? Widening the survival
gap by killing careless players earlier proves little. Replays cannot tell
us whether a decision felt tense or a death felt fair.

### Monkey Lives

Borrow the replay idea from [Steve Capps' Monkey](https://folklore.org/Monkey_Lives.html).
Use [temporary test carts](../../scripts/pico8_check_cart.py) to feed button
presses and releases through `btn`, `btnp` and `_update60`. Keep the runner
outside the shipping cartridge so it costs no game tokens. Generate inputs
independently of the game's random draws. Save the cart revision, starting
seed and exact inputs so a failure can become a regression test.

| Proposed mode | How it plays | What to check |
| --- | --- | --- |
| Monkey | Press random buttons, including holds and simultaneous presses. | Look for crashes, extra turns, invalid positions and impossible inventory or HP values. |
| Curious Monkey | Remember visited paths and favor unexplored passages, pickups and grates. | Can it find the way down often enough to test deeper floors? |
| Survival Monkey | Manage health, equipment and combat deliberately. | Compare healing rules while keeping its other decisions fixed. |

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

**Next step.** Build a reusable runner and verify that Curious Monkey can
reach deeper floors before setting a scaling baseline. Keep difficulty
unchanged until we have repeatable results and an [uncoached first-time
playtest](VISION.md#what-to-preserve). Use both to choose a target.
