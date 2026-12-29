"""SPIEL build-time pack statements for marked Lua tables in PICO-8 carts."""
import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory


PACK = re.compile(r'pack +("(?:[^"\\]|\\["\\])+") +as +([a-z][a-z0-9_]*) *(?:#.*)?')


def instructions(programs):
    for program in programs:
        for number, line in enumerate(program.read_text(encoding="utf-8").splitlines(), 1):
            location = f"{program}:{number}"
            if "\t" in line:
                raise ValueError(f"{location}: tabs are not allowed")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            match = PACK.fullmatch(line)
            if not match:
                raise ValueError(f'{location}: expected pack "PATH" as OUTPUT, got {line!r}')
            yield location, Path(json.loads(match[1])), match[2]


def table_span(lines, name):
    opening, closing = name + "={", "-- end " + name
    if lines.count(opening) != 1 or lines.count(closing) != 1:
        raise ValueError(f"expected exactly one {opening} and {closing} marker")
    start = lines.index(opening) + 1
    end = lines.index(closing) - 1
    if end < start or lines[end] != "}" or "}" in lines[start:end]:
        raise ValueError(f"malformed {name} table boundaries")
    return start, end


def pack_tables(source, root, programs, packers, *, require_all=False):
    """Run requested packers in registration order so tables can share names."""
    root = root.resolve()
    lines = source.splitlines(keepends=True)
    text = [line.rstrip("\r\n") for line in lines]
    if text.count("__lua__") != 1:
        raise ValueError("expected one __lua__ section")
    first = text.index("__lua__") + 1
    last = next((i for i in range(first, len(text))
                 if re.fullmatch(r"__[a-z0-9_]+__", text[i])), len(text))
    lua = text[first:last]
    requests = list(instructions(programs))
    if require_all:
        missing = packers.keys() - {output for _, _, output in requests}
        if missing:
            raise ValueError("missing pack output: " + ", ".join(sorted(missing)))

    edits = []
    order = {name: i for i, name in enumerate(packers)}
    for location, path, output in sorted(requests, key=lambda r: order.get(r[2], -1)):
        try:
            if output not in packers:
                raise ValueError(f"unknown output {output!r}")
            asset = (root / path).resolve()
            if path.is_absolute() or not asset.is_relative_to(root):
                raise ValueError("expected a relative path inside the cart directory")
            start, end = table_span(lua, output)
            if any(start <= b and a <= end for a, b, _ in edits):
                raise ValueError(f"conflicting writes to {output}")
            entries = packers[output](asset)
            newline = "\r\n" if lines[first + start - 1].endswith("\r\n") else "\n"
            edits.append((start, end, ("," + newline).join(entries) + newline))
        except (OSError, ValueError) as error:
            raise ValueError(f"{location}: {path} as {output}: {error}") from error
    if not edits:
        raise ValueError("expected at least one pack statement")

    # Spans refer to the original cart, even when earlier tables change length.
    body = lines[first:last]
    for start, end, replacement in sorted(edits, reverse=True):
        body[start:end] = [replacement]
    lua_source = "".join(body)
    if len(lua_source) > 65535:
        raise ValueError(f"packed Lua exceeds 65535 characters ({len(lua_source)})")
    return "".join(lines[:first]) + lua_source + "".join(lines[last:])


def main(cart, compile_cart):
    parser = argparse.ArgumentParser(description=f"Pack SPIEL data into {cart.name}")
    parser.add_argument("--check", action="store_true", help="fail on stale data without writing")
    args = parser.parse_args()
    try:
        original = cart.read_bytes()
        updated = compile_cart(original.decode("utf-8")).encode("utf-8")
        if updated == original:
            return
        if args.check:
            raise SystemExit(f"{cart}: stale SPIEL data, run without --check to refresh")
        with TemporaryDirectory(dir=cart.parent) as temp:
            pending = Path(temp) / cart.name
            pending.write_bytes(updated)
            pending.chmod(cart.stat().st_mode)
            pending.replace(cart)
        print(f"Packed SPIEL data into {cart.name}")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
