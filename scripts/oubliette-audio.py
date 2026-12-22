"""Bake wall textures and inventory icons into PICO-8 waveform instruments and impact cues."""
import argparse
from pathlib import Path

CART = Path(__file__).resolve().parents[1] / "pico8/oubliette/oubliette.p8"
# Relative brightness of the dungeon inks, indexed by sprite sheet colour.
LEVEL = (0, 29, 40, 59, 83, 83, 153, 235, 78, 180, 226, 160, 149, 111, 77, 178)


def wall(rows, left):
    # Scan an 8x8 grid of 4x4 patches. The common factor of 16 cancels below.
    blocks = [sum(LEVEL[int(row[x + dx], 16)] for row in rows[y:y + 4] for dx in range(4))
              for y in range(0, 32, 4) for x in range(left, left + 32, 4)]
    return waveform(blocks)


def icon(rows, sprite):
    x, y = sprite % 16 * 8, sprite // 16 * 8
    return waveform([LEVEL[int(c, 16)] for row in rows[y:y+8] for c in row[x:x+8]])


def waveform(blocks):
    mean = sum(blocks) / 64
    samples = [v - mean for v in blocks]
    # Smooth across the loop seam, then match loudness with room for peaks.
    for _ in range(2):
        samples = [(samples[i-1] + 2*v + samples[(i+1) % 64]) / 4 for i, v in enumerate(samples)]
    rms = (sum(v*v for v in samples) / 64) ** .5
    if not rms:
        raise ValueError("Art produced a silent waveform")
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


def cue(notes):
    # One tick per note. Custom voices use 8 + the instrument slot.
    return "00010000" + "".join(f"{key:02x}{voice:x}{volume}{fx}"
                                for voice, key, volume, fx in notes).ljust(160, "0")


def knock(slot, pitch):
    # One tick of attack, a low body and a fading tail. Bit 3 selects a
    # custom instrument. Slide after the attack and fade the last note out.
    envelope = [(18, 4, 0), (5, 5, 0), (2, 5, 1), (1, 4, 1), (0, 3, 1), (0, 3, 1),
                (-1, 2, 1), (-1, 2, 1), (-1, 1, 1), (-2, 1, 1), (-2, 1, 1), (-2, 1, 5)]
    return cue((8 + slot, pitch + delta, volume, effect) for delta, volume, effect in envelope)


def combat():
    sword, shield, glass, noise = 8, 10, 11, 6

    # A short swipe with a low, descending impact.
    melee = [(noise, 34, 2, 0), (noise, 42, 3, 1), (noise, 52, 4, 1),
             (sword, 34, 5, 0), (sword, 12, 5, 1), (sword, 7, 4, 1),
             (sword, 9, 3, 0), (sword, 5, 2, 1), (sword, 4, 1, 5)]
    # A shard whistles past before the point strikes.
    shard = [(sword, 35, 1, 0), (sword, 43, 2, 1), (sword, 48, 3, 1),
             (sword, 49, 3, 1), (sword, 49, 2, 0), (sword, 47, 2, 1),
             (sword, 44, 2, 1), (sword, 39, 2, 1), (sword, 29, 1, 1),
             (noise, 52, 3, 0), (sword, 18, 5, 0),
             (sword, 13, 3, 1), (sword, 12, 2, 5)]
    # Bottle fragments lead into a low, uneven rush of flame.
    fire = [(glass, 53, 3, 0), (glass, 39, 2, 0), (glass, 58, 3, 0),
            (glass, 43, 2, 0), (glass, 50, 2, 5)]
    fire += [(noise, pitch, volume, 0) for pitch, volume in
             [(42, 4), (36, 5), (27, 6), (30, 5), (21, 6), (18, 5),
              (23, 5), (18, 4), (12, 4), (19, 3), (13, 3), (9, 3),
              (15, 2), (10, 2), (7, 2), (13, 1), (6, 1)]]
    # Delay the crack so it cuts through the initial attack and hurt sounds.
    rest = (0, 0, 0, 0)
    crack = [rest] * 10 + [
        (shield, 52, 4, 0), (noise, 49, 3, 0), (shield, 39, 4, 0),
        (shield, 39, 3, 0), (shield, 39, 2, 0), (shield, 39, 1, 5),
        rest, rest, rest,
        (shield, 45, 3, 0), (shield, 45, 2, 0), (shield, 44, 2, 1),
        (shield, 44, 1, 0), (shield, 44, 1, 5)]
    return [cue(notes) for notes in (melee, shard, fire, crack)]


def bake(cart):
    rows = cart.split("__gfx__\n", 1)[1].splitlines()[:128]
    waves = [instrument(wall(rows[96:128], x)) for x in range(0, 128, 32)]
    # Crypt, moss, brick, pit. Keep the pitched cues four slots above the waves.
    sounds = [knock(slot, pitch) for slot, pitch in enumerate((8, 4, 14, 6), 4)]
    before, section = cart.split("__sfx__\n", 1)
    lines = section.splitlines(keepends=True)
    # Leave the authored hurt and level-up sounds in slots 1 and 16.
    if len(lines) < 17 or any(line.startswith("__") for line in lines[:17]):
        raise ValueError("Expected the level-up sound in SFX 16")
    for slot, sprite in ((0, 35), (2, 36), (3, 32)):
        lines[slot] = instrument(icon(rows, sprite)) + "\n"
    lines[4:16] = [row + "\n" for row in waves + sounds + combat()]
    return before + "__sfx__\n" + "".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the cart needs regeneration")
    args = parser.parse_args()
    original = CART.read_text()
    updated = bake(original)
    if updated != original:
        if args.check:
            raise SystemExit("Stale Oubliette sounds. Run python3 scripts/oubliette-audio.py")
        CART.write_text(updated)
