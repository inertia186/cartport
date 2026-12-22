"""Pack six wall decorations into the two lighting buffers before export."""
import argparse
from pathlib import Path

CART = Path(__file__).resolve().parents[1] / "pico8/oubliette/oubliette.p8"


def bake(cart):
    before, art = cart.split("__gfx__\n", 1)
    rows = art.splitlines(keepends=True)
    # Each buffer is 32x32. _init unpacks them before the first torch pass.
    blocks = [["0"] * 96 for _ in range(32)]

    def stamp(x, y, sx, sy, w, h, colors, xs=None, ys=None):
        for j, v in enumerate(ys if ys is not None else range(h)):
            for i, u in enumerate(xs if xs is not None else range(w)):
                c = rows[sy + v][sx + u]
                if c != "0":
                    blocks[y+j][x+i] = colors.get(c, c)

    # Three shaft rims surround cropped skeleton heads. Keep the eye sockets
    # dark even against the bright mortar of the brick theme.
    rim = [0, 2, 4, 6, 7, 8, 9, 11, 13, 15]
    for x in (1, 11, 21):
        stamp(x, 0, 112, 0, 16, 16, {"d":"5", "e":"2", "5":"d"}, rim, rim)
        stamp(x+1, 2, 52, 0, 8, 7, {})
        blocks[5][x+2:x+8] = "11dd11"
        blocks[6][x+2:x+8] = "116611"
        blocks[7][x+2:x+8] = "666166"
        blocks[8][x+3:x+7] = "6d6d"
        blocks[10][x+1:x+9] = "11111111"

    # The trailing edge of the slime forms two mossy ledges and hanging strands.
    for x, y, length in ((0, 0, 8), (15, 0, 5), (9, 3, 6)):
        stamp(x, 11+y, 16, 11, 16, 4, {},
              ys=[3, 2, 1, 0] + [0] * (length-4))
    for y in range(12, 20):
        for x in range(32):
            if (x*7 + x//3) % 9 < y-12:
                blocks[y][x] = "0"
            elif blocks[y][x] == "b" and (x+y*3) % 5:
                blocks[y][x] = "3"

    # Stretch the chest, remove the brass lock and set a skull in the stone lid.
    stone = {"9":"d", "6":"6", "4":"5", "a":"5", "5":"2"}
    stamp(1, 20, 112, 18, 16, 13, stone,
          xs=[0] + [i//2 for i in range(2, 30)] + [15], ys=[0,1,2,3,4,5,6,7,8,9,11,12])
    stamp(12, 24, 52, 0, 8, 7, {"7":"6", "6":"d", "5":"2"})

    # Vary both inverted torch poses across the frozen lintel.
    for x, pose, height in ((65, 0, 6), (71, 1, 9), (77, 0, 5), (83, 0, 10), (88, 1, 6)):
        stamp(x, 0, 84+pose*16, 80, 8, 10, {"4":"1", "9":"c", "a":"6"},
              ys=[9-i*10//height for i in range(height)])
    blocks[0][64:96] = "1155d666dd55dd666d55d666d55dd551"

    # Board up the arch and remove both the face and the brass latch.
    stamp(64, 10, 96, 48, 32, 32, {"4":"2", "f":"1", "9":"2", "a":"2", "e":"1"},
          xs=range(0, 32, 2), ys=[i*31//21 for i in range(22)])
    for y in range(18, 30):
        blocks[y][68:76] = "11111111"
    for i in range(10):
        for x in (67+i, 76-i):
            blocks[19+i][x] = "4"
            blocks[20+i][x] = "e"
    for y in (19, 28):
        blocks[y][67] = blocks[y][76] = "d"
    blocks[30][66:78] = "555555555555"

    # Beyond the ironwork, a distant sconce lights a passage. The steps
    # narrow into darkness. No sky, blue daylight or brass lock.
    stamp(80, 11, 96, 0, 16, 16, {"a":"5", "e":"1", "5":"2", "d":"5"},
          ys=[0,1,2,3,4,5,5,6,6,6,7,8,9,10,11,12,12,13,14,15])
    passage = [
        "511111111115",
        "221eeeeee122",
        "e42ee11ee22e",
        "242111111222",
        "4e41111112ee",
        "442111111222",
        "ee41111112ee",
        "442111111222",
        "24211ee1122e",
        "2e4eeeeee22e",
        "ee22dddd22ee",
        "e2552222552e",
        "255555555552",
        "211111111112",
    ]
    for y, row in enumerate(passage, 14):
        blocks[y][82:94] = row
    stamp(82, 15, 84, 80, 8, 16, {}, xs=[1, 3, 4, 6], ys=range(0, 16, 2))
    # Highlight the iron edges against the shadow behind the window.
    blocks[13][83:93] = "1555555551"
    for y in range(14, 28):
        for x in (85, 89, 92):
            blocks[y][x] = "d" if y in (14, 23) else "5"
    blocks[22][82:94] = "555555555555"
    blocks[28][81:95] = "1555dddddd5551"
    blocks[29][81:95] = "11111111111111"

    for y, block in enumerate(blocks, 48):
        for x in (0, 64):
            rows[y] = rows[y][:x] + "".join(block[x:x+32]) + rows[y][x+32:]
    return before + "__gfx__\n" + "".join(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the art needs regeneration")
    args = parser.parse_args()
    original = CART.read_text()
    updated = bake(original)
    if original != updated:
        if args.check:
            raise SystemExit("Stale landmarks. Run python3 scripts/oubliette-landmarks.py")
        CART.write_text(updated)
