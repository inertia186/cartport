"""Pack the editable Feynjong layouts into the standalone cartridge."""
import json
from pathlib import Path
import re

if __package__:
    from . import spiel
else:
    import spiel

cart = Path(__file__).resolve().parents[1] / "pico8/feynjong/feynjong.p8"
rules = ("turn", "flip", "reduce", "mix")
# Mixed circles store their attachment mask below bit 8.
faces = {"A": 1, "B": 2, "C": 3, "D": 4, "across": 256 + 68, "east": 256 + 4}
lines = {"A": "035", "B": "026", "C": "02356", "D": "023"}


def pack_deal(deal):
    name, start = deal["name"], deal["start"]
    hint = deal.get("hint", "-")
    enabled = deal.get("rules", [])
    rows = [row.split() for row in deal["rows"]]
    if len(rows) not in (2, 4) or len({len(row) for row in rows}) != 1:
        raise ValueError(f"{name}: expected two or four equal-width rows")
    width = len(rows[0])
    if not 1 <= width <= 5:
        raise ValueError(f"{name}: expected one to five columns")
    if type(start) is not int or not (1 <= start <= width or 11 <= start <= 10 + width):
        raise ValueError(f"{name}: invalid starting slot")
    y, x = divmod(start, 10)
    if all(row[x - 1] == ".." for row in rows[y::2]):
        raise ValueError(f"{name}: empty starting slot")
    photon = enabled == ["photon"]
    if (not photon and set(enabled).difference(rules)) or ("flip" in enabled and "turn" not in enabled):
        raise ValueError(f"{name}: invalid rules {enabled}")
    for text in (name, hint):
        if not re.fullmatch(r"[a-z][a-z0-9 ?!'-]{0,27}|-", text):
            raise ValueError(f"{name}: invalid caption {text!r}")

    fields = [name, hint, start, width, *(int(rule in enabled) for rule in rules)]
    if photon:
        fields[7] = 2  # Third mode for the interference field, using fixed circle masks.
    exchange = any(":" in row for row in deal["rows"])
    if exchange and set(enabled) != {"turn", "flip"}:
        raise ValueError(f"{name}: exchange deals use turn and flip")
    stars = 0
    for y, row in enumerate(rows):
        for x, tile in enumerate(row):
            if tile == "..":
                fields.append(0)
                continue
            if photon:
                if not re.fullmatch(r"[0-7]+[+-]", tile) or len(set(tile)) != len(tile):
                    raise ValueError(f"{name}: expected distinct photon positions and flow on {tile!r}")
                mask = sum(1 << int(i) for i in tile[:-1])
                fields.append((256 + mask) * (8 if tile[-1] == "+" else -8))
                continue
            linked = tile.endswith("*")
            if linked:
                if y < 2 and len(rows) == 4 and rows[y + 2][x] != "..":
                    raise ValueError(f"{name}: linked tiles must be visible")
                stars += 1
                tile = tile[:-1]
            match = re.fullmatch(r"([a-zA-Z]+)([+-])([0-7]?)(?::([0-7]{2}))?", tile)
            if not match or match[1] not in faces:
                raise ValueError(f"{name}: invalid tile {tile!r}")
            face, flow, orientation, tips = match.groups()
            angle = int(orientation or 0)
            if angle and "turn" not in enabled:
                raise ValueError(f"{name}: orientation requires turns")
            value = faces[face] * 8 + angle + (4096 if linked else 0)
            if exchange:
                if linked or not tips or len(set(tips)) != 2 or not set(tips) <= set(lines.get(face, "")):
                    raise ValueError(f"{name}: expected two distinct attachment tips on {tile!r}")
                value += 8192 + int(tips[0]) * 64 + int(tips[1]) * 512
            fields.append(value if flow == "+" else -value)
        fields.extend([0] * (5 - width))
    if stars and (stars != 2 or "turn" not in enabled):
        raise ValueError(f"{name}: link exactly two tiles and enable turns")
    # Missing trailing slots are empty. Keep all eight header fields.
    while len(fields) > 8 and fields[-1] == 0:
        fields.pop()
    return ' "' + ",".join(map(str, fields)) + '"'


def pack_deals(path):
    deals = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(deals, list) or not deals:
        raise ValueError("expected a nonempty list of deals")
    for number, deal in enumerate(deals, 1):
        try:
            if not isinstance(deal, dict) or not isinstance(deal.get("rows"), list):
                raise ValueError("expected a deal with a list of rows")
            if not all(isinstance(row, str) for row in deal["rows"]):
                raise ValueError("expected text rows")
            if not isinstance(deal.get("rules", []), list):
                raise ValueError("expected a list of rules")
            yield pack_deal(deal)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"deal {number}: {error}") from error


def packed_cart(source):
    return spiel.pack_tables(source, cart.parent, [cart.with_suffix(".spiel")], {"deals": pack_deals})


if __name__ == "__main__":
    spiel.main(cart, packed_cart)
