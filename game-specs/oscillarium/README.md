# Oscillarium

## Premise

Oscillarium is a PICO-8-minded waveform puzzle toy about learning how simple waves combine into a final signal.

The player is a visitor in a tiny signal museum — the **Oscillarium** — guided by a docent who insists on pronouncing it **Oscill-ARIUM**.

## Analysis Mode — Component Match

Primary question: can the player learn to recognize which two component waves produce a displayed target waveform?

Analysis Mode is the teaching/inspection mode. It builds the waveform literacy that a later Play Mode should spend on the real puzzle.

### How to play

Each of the eight exhibits shows a target made from two of the eight component waves. The full-width plots share a time axis. Move the cursor to compare a single component with the target. Try following the peaks and troughs, especially where two waves might cancel each other out.

- **Arrows** move between cards. The lower plot shows the highlighted component.
- **Z** picks that component and plays its short sound. Press Z on the same card again to undo the pick. A green check marks a picked card.
- **X** backs out to area selection. Use the arrows to choose the target or the components and Z to focus. With the target focused, arrows cycle through the exhibits in either direction. Press X twice to return to the cards.

The second pick immediately checks the pair in either order. There is no live sum preview. A wrong pair clears both picks so you can try again on the same target.

A correct pair plays both cues together and marks the exhibit solved. Watch the white dot move halfway between the yellow and pink waves. It draws their average in blue, matching the target above. Try **Mirror** to see how two opposing waves nearly cancel.

After 1.5 seconds, the next unsolved exhibit opens. You can revisit any exhibit, and each counts once. Finish all eight and the counter reads **8/8 complete**. You can keep exploring. Restarting the cart clears progress.

### Design notes

The target is the average of the two component waves, which keeps the trace within the plot. The cart checks the authored pair by identity. The short PICO-8 sound effects are cues for the components. The puzzle is playable with sound off.

The [sketch contract](../../pico8/oscillarium/sketch-contract.md) describes the cartridge behavior.

### Authoring exhibits

[Oscillarium's SPIEL file](../../pico8/oscillarium/oscillarium.spiel)
packs two tables into the cartridge. The existing Lua handles input,
matching, drawing and replay.

```text
pack "waves.json" as waves
pack "puzzles.json" as puzzles
```

Edit [waves.json](../../pico8/oscillarium/waves.json) for the eight
cards. Their order sets the grid positions and sound cue slots. Each
wave has a unique name of up to five characters, a frequency of 1–12
whole cycles across the plot, an amplitude of 1–18 whole pixels and
a phase in turns from 0 up to 1 (exclusive, up to six decimal places).

Edit [puzzles.json](../../pico8/oscillarium/puzzles.json) for the eight
exhibits. For example, Mirror pairs two waves half a turn apart.

```json
{"name": "mirror", "pair": ["low", "wide"], "say": "opposites make a polite wobble"}
```

Each exhibit has a unique name of up to seven characters and two
distinct wave names. Start names with a lowercase letter and use
lowercase letters and digits. The packer resolves each pair to card
numbers, so answers follow the waves if you move them. The cartridge
stores the lowercase docent line in `say` for future use.

Run `make pack-oscillarium CART=oscillarium` to refresh both tables.
Run and export targets pack automatically. Use
`python3 -B scripts/oscillarium_exhibits.py --check` to detect stale
data without writing. The [native checks](../../scripts/check-oscillarium.py)
also verify the original answer key, so review it after intentional
changes to the exhibits or card order.

## Play Mode Direction

Play Mode is not defined yet. Working intent: the real puzzle should require recognition skills learned in Analysis Mode, rather than simply repeating the same two-wave matching exercise.

Possible future puzzle shapes:

- tune machines/doors/creatures by recognizing the hidden component pair
- route energy through exhibits whose behavior reveals component waves
- repair unstable signals under time or move constraints
- use sound/shape recognition to pick tools before interacting with the environment

## Tone

Educational toy pretending to be a puzzle game.

Docent energy:

- “Welcome to the Oscill-ARIUM.”
- “Two waves enter. One confusing wiggle leaves.”
- “Please do not tap the glass. The sine waves are very sensitive.”

The joke should recur lightly, not dominate the puzzle.
