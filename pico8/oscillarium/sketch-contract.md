# Oscillarium Sketch Contract

## Sketch name

`oscillarium-analysis-mode-v0`

## Primary question

Can a player learn waveform recognition by looking at a target waveform and choosing the two component waveforms that would produce it?

## Premise

The player is visiting the Oscillarium, a tiny signal museum where Analysis Mode teaches waveform recognition by reconstructing combined waves. A later Play Mode should use that recognition skill in a more game-like puzzle.

## Analysis Mode

The top plot shows the target. The second plot shows the highlighted component at the same width and scale. Vertical guides divide both plots into four equal sections for comparison. The target is the mean of the two component values at each sample. The player never sees a live sum of their picks.

The blue target and amber component traces stay still as a shared highlight sweeps across them. The eight lights beside the museum sign track solved exhibits in order. A yellow underline marks the current exhibit.

The eight cards below the plots use a yellow cursor and green checked selections. The bottom strip shows controls for the current focus or brief feedback. Its shrinking bar shows how long the feedback will remain.

### Navigation

- Start on the component grid. Arrows move the cursor. Z picks and auditions the highlighted wave. Pressing Z on the picked card removes it.
- X backs out of either area. Arrows switch areas, Z focuses the chosen area, and X returns to the grid.
- With the target focused, arrows cycle through all eight exhibits with wraparound. Changing targets clears pending picks.

### Matching and progression

Check the second pick immediately against the authored pair in either order.

- A wrong pair clears both picks and shows a red retry message. The player can retry immediately.
- A correct pair plays both component cues on separate channels. Mark the current target solved and count it once. Ignore input during the 90-frame confirmation at 60 Hz.
- During confirmation, replace the component plot and cards with a larger plot of both picks. For one second a white dot traces the mean in blue, synchronized with the target above. Hold the finished plot for half a second. The time axis is unchanged and the vertical scale is tripled.
- Move forward to the next unsolved target, wrapping as needed. Reset the cursor to the first card.
- After all eight are solved, announce completion and leave the final target open. Keep the completion count visible during free exploration and replay. Progress lasts until the cartridge restarts.

Run `python3 scripts/check-oscillarium.py` from the repository root to exercise matching and progression in PICO-8.

## Play Mode placeholder

Play Mode is intentionally undefined for now. The key design rule is that it should reward recognition learned in Analysis Mode instead of merely adding more menu matching.

## Out of scope for first cart

- arbitrary audio waveform playback
- exact DSP-accurate rendering of summed waveforms as audio
- freeform waveform editing
- more than two selected components
- complex scoring by curve distance
- procedural puzzle generation beyond a small hand-authored set
