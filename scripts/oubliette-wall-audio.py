"""Bake four wall textures into PICO-8 waveform instruments and impact cues."""
import argparse
from pathlib import Path

CART = Path(__file__).resolve().parents[1] / "pico8/oubliette/oubliette.p8"
# Relative brightness of the dungeon inks, indexed by sprite sheet colour.
LEVEL = (0, 29, 40, 59, 83, 83, 153, 235, 78, 180, 226, 160, 149, 111, 77, 178)


def waveform(rows, left):
    # Scan an 8x8 grid of 4x4 patches. The common factor of 16 cancels below.
    blocks = [sum(LEVEL[int(row[x + dx], 16)] for row in rows[y:y + 4] for dx in range(4))
              for y in range(0, 32, 4) for x in range(left, left + 32, 4)]
    mean = sum(blocks) / 64
    samples = [v - mean for v in blocks]
    # Smooth across the loop seam, then match loudness with room for peaks.
    for _ in range(2):
        samples = [(samples[i-1] + 2*v + samples[(i+1) % 64]) / 4 for i, v in enumerate(samples)]
    rms = (sum(v*v for v in samples) / 64) ** .5
    if not rms:
        raise ValueError(f"Wall at x={left} produced a silent waveform")
    gain = min(40 / rms, 110 / max(map(abs, samples)))
    return bytes(round(v * gain) % 256 for v in samples)


def instrument(samples):
    # .p8 stores each little-endian sample pair as pitch, instrument, volume,
    # effect. The top bit of the instrument lives in bit 15 of the note.
    notes = []
    for i in range(0, 64, 2):
        word = int.from_bytes(samples[i:i+2], "little")
        voice = (word >> 6 & 7) | (word >> 12 & 8)
        notes.append(f"{word & 63:02x}{voice:x}{word >> 9 & 7:x}{word >> 12 & 7:x}")
    return "00018000" + "".join(notes)  # bass octave, waveform mode


def knock(slot, pitch):
    # One tick of attack, a low body and a fading tail. Bit 3 selects a
    # custom instrument. Slide after the attack and fade the last note out.
    envelope = [(18, 4, 0), (5, 5, 0), (2, 5, 1), (1, 4, 1), (0, 3, 1), (0, 3, 1),
                (-1, 2, 1), (-1, 2, 1), (-1, 1, 1), (-2, 1, 1), (-2, 1, 1), (-2, 1, 5)]
    notes = "".join(f"{pitch+delta:02x}{8+slot:x}{volume}{effect}"
                    for delta, volume, effect in envelope)
    return "00010000" + notes.ljust(160, "0")


def bake(cart):
    walls = cart.split("__gfx__\n", 1)[1].splitlines()[96:128]
    waves = [instrument(waveform(walls, x)) for x in range(0, 128, 32)]
    # Crypt, moss, brick, pit. Keep the pitched cues four slots above the waves.
    sounds = [knock(slot, pitch) for slot, pitch in enumerate((8, 4, 14, 6), 4)]
    before, section = cart.split("__sfx__\n", 1)
    lines = section.splitlines(keepends=True)
    end = next((i for i, line in enumerate(lines) if line.startswith("__")), len(lines))
    lines[end:end] = ["0" * 168 + "\n"] * max(0, 12 - end)
    lines[4:12] = [row + "\n" for row in waves + sounds]
    return before + "__sfx__\n" + "".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the cart needs regeneration")
    args = parser.parse_args()
    original = CART.read_text()
    updated = bake(original)
    if updated != original:
        if args.check:
            raise SystemExit("Stale wall sounds. Run python3 scripts/oubliette-wall-audio.py")
        CART.write_text(updated)
