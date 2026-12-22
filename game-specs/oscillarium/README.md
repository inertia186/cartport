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
