"""Pack Oscillarium's wave cards and named exhibit pairs into the cart."""
import json
from pathlib import Path
import re

if __package__:
    from . import spiel
else:
    import spiel

cart = Path(__file__).resolve().parents[1] / "pico8/oscillarium/oscillarium.p8"


def records(path, kind, width, fields):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError(f"expected eight {kind}s")
    names = set()
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or row.keys() != fields:
            raise ValueError(f"{kind} {index}: expected fields {', '.join(sorted(fields))}")
        name = row["name"]
        if not isinstance(name, str) or not re.fullmatch("[a-z][a-z0-9]*", name) or len(name) > width:
            raise ValueError(f"{kind} {index}: expected a short name (up to {width} characters)")
        if name in names:
            raise ValueError(f"{kind} {index}: duplicate name {name!r}")
        names.add(name)
        yield index, name, row


def packed_cart(source):
    ids = {}

    def waves(path):
        for index, name, row in records(path, "wave", 5, {"name", "frequency", "amplitude", "phase"}):
            f, a, p = row["frequency"], row["amplitude"], row["phase"]
            # Card plots span 25 pixels. The reveal scales amplitudes by 1.5.
            if type(f) is not int or not 1 <= f <= 12:
                raise ValueError(f"{name}: expected frequency 1..12")
            if type(a) is not int or not 1 <= a <= 18:
                raise ValueError(f"{name}: expected amplitude 1..18")
            if type(p) not in (float, int) or not 0 <= p < 1 or round(p, 6) != p:
                raise ValueError(f"{name}: expected phase in [0, 1) with at most six decimal places")
            ids[name] = index
            phase = f"{p:.6f}".removeprefix("0").rstrip("0") if p else "0"
            yield f' {{id={index},n="{name}",f={f},a={a},p={phase}}}'

    def puzzles(path):
        for _, name, row in records(path, "puzzle", 7, {"name", "pair", "say"}):
            pair, line = row["pair"], row["say"]
            if not isinstance(pair, list) or len(pair) != 2 or pair[0] == pair[1]:
                raise ValueError(f"{name}: expected two different waves")
            for wave in pair:
                if not isinstance(wave, str) or wave not in ids:
                    raise ValueError(f"{name}: unknown wave {wave!r}")
            if (not isinstance(line, str) or not line.strip() or line != line.lower()
                    or not line.isascii() or not line.isprintable()):
                raise ValueError(f"{name}: expected a lowercase printable ASCII docent line")
            a, b = (ids[wave] for wave in pair)
            yield f' {{name="{name}",ans={{{a},{b}}},say={json.dumps(line)}}}'

    return spiel.pack_tables(source, cart.parent, [cart.with_suffix(".spiel")],
                             {"waves": waves, "puzzles": puzzles}, require_all=True)


if __name__ == "__main__":
    spiel.main(cart, packed_cart)
