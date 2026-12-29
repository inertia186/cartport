"""Compile SPIEL scenes to data and assemble a native Spieler sketch."""
import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import textwrap

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "game-specs/spiel/examples"
DEMOS = {"ride": ["ride/riverbank.spiel", "ride/kitchen.spiel"], "station": ["station.spiel"]}
ENGINE = ROOT / "pico8/common/spieler.lua"
ART = ROOT / "pico8/spieler"
TOKEN = re.compile(r'(?:[a-z][a-z0-9_]*|[0-9]+|"(?:[^"\\]|\\["\\])*")(?= |#|$)')


@dataclass
class Line:
    where: str
    words: list
    children: list = field(default_factory=list)

    def require(self, condition, reason):
        if not condition:
            raise ValueError(f"{self.where}: {reason} in {' '.join(self.words)}")

    def name(self, value):
        self.require(re.fullmatch("[a-z][a-z0-9_]*", value), f"expected name, got {value}")
        return value

    def number(self, word, limit=32767, low=1):
        value = word.lstrip("0") or "0"
        self.require(value.isdecimal() and len(value) <= 5 and low <= int(value) <= limit,
                     f"expected {low}..{limit}")
        return int(value)

    def point(self, x, y):
        return [self.number(n, 120, 0) for n in (x, y)]

    def text(self, word):
        self.require(word.startswith('"'), "expected quoted text")
        text = json.loads(word)
        self.require(text.strip() and re.fullmatch("[ -~]+", text), "expected printable ASCII text")
        self.require(text == text.lower(), "use lowercase dialogue for the PICO-8 font")
        return text


def parse(paths):
    lines = []
    for path in paths:
        levels = [lines]
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            node = Line(f"{path}:{n}", [])
            node.require("\t" not in line, "tabs are not allowed")
            rest = line.lstrip(" ")
            if not rest or rest.startswith("#"):
                continue
            depth, extra = divmod(len(line) - len(rest), 2)
            node.require(not extra and depth < len(levels), "bad indentation")
            while rest and not rest.startswith("#"):
                match = TOKEN.match(rest)
                node.require(match, f"invalid token {rest!r}")
                node.words.append(match[0])
                rest = rest[match.end():].lstrip(" ")
            levels = levels[:depth + 1]
            levels[-1].append(node)
            levels.append(node.children)
    return lines


def entity(node, sprite):
    frames = {"idle": node.number(sprite, 255, 0)}
    animations = {}
    for line in node.children:
        line.require(not line.children and len(line.words) >= 2, "invalid sprite declaration")
        name = line.name(line.words[1])
        line.require(name not in frames and name not in animations, f"duplicate pose {name}")
        match line.words:
            case ["frame", _, value]:
                frames[name] = line.number(value, 255, 0)
            case ["animation", _, "every", ticks, "ticks", "frames", *values] if values:
                animations[name] = [line.number(ticks), [line.number(v, 255, 0) for v in values]]
            case _:
                line.require(False, "expected frame or animation")
    return {"frames": frames, "animations": animations}


def compile_story(paths):
    """Resolve declarations first. Handler addresses are one-based Lua indices."""
    rooms, kinds, entities, flags, fallbacks = {}, {}, {}, set(), {}
    start = None
    for line in parse(paths):
        match line.words:
            case ["start", name]:
                line.require(not start and not line.children, "expected one start")
                start = line
            case ["flag", name]:
                line.require(name not in flags and not line.children, "invalid or duplicate flag")
                flags.add(line.name(name))
            case ["actor" | "object" | "item" as kind, name, "sprite", sprite]:
                line.require(name not in kinds, "duplicate entity")
                line.require(len(name) <= 12, "entity label exceeds 12 characters")
                kinds[line.name(name)] = kind
                entities[name] = entity(line, sprite)
            case ["room", name]:
                line.require(name not in rooms and line.children, "empty or duplicate room")
                rooms[line.name(name)] = line
            case ["fallback", verb]:
                line.require(len(verb) <= 11, "verb exceeds 11 characters")
                line.require(verb not in fallbacks and verb not in ("event", "enter", "leave"),
                             "invalid or duplicate fallback")
                fallbacks[line.name(verb)] = line
            case _:
                line.require(False, "unknown declaration")
    if not start:
        raise ValueError("expected start ROOM")
    first = start.words[1]
    start.require(first in rooms, f"unknown room {first}")
    start.require(kinds.get("player") == "actor", "expected actor player")
    code = []
    items = [k for k in kinds if kinds[k] == "item"]
    placed_items = set()
    result = {"start": first, "entities": entities, "items": items, "rooms": {}, "code": code}

    def block(parent, placed, context):
        parent.require(parent.children, "expected an indented block")
        previous = None
        for line in parent.children:
            op = line.words[0]
            line.require(context != "leave" or op in ("set", "clear", "if", "unless", "stop"),
                         "leave must be immediate")
            line.require(not line.children or op in ("if", "unless", "choose", "else"),
                         "unexpected block")
            if op in ("say", "move", "show", "hide", "play", "wait"):
                line.require(len(line.words) > 1 and line.words[1] in placed, "missing placement")
                if op in ("say", "move"):
                    line.require(kinds[line.words[1]] == "actor", "expected actor")
            match line.words:
                case ["if" | "unless", *test]:
                    match test:
                        case [flag] if flag in flags:
                            cond = ["flag", flag]
                        case ["has", item] if item in items:
                            cond = ["has", item]
                        case [who, "is", frame] if who in entities and frame in entities[who]["frames"]:
                            cond = ["frame", who, frame]
                        case _:
                            line.require(False, "unknown condition")
                    branch = [op, cond]
                    code.append(branch)
                    block(line, placed, context)
                    branch.append(len(code) + 1)
                case ["else"]:
                    line.require(previous in ("if", "unless"), "unmatched else")
                    jump = ["jump"]
                    code.append(jump)
                    branch[-1] += 1
                    block(line, placed, context)
                    jump.append(len(code) + 1)
                case ["choose"]:
                    line.require(len(line.children) >= 2, "expected at least two choices")
                    options, jumps = [], []
                    code.append(["choose", options])
                    for option in line.children:
                        option.require(len(option.words) == 2 and option.words[0] == "option",
                                       "expected option")
                        label = option.text(option.words[1])
                        option.require(len(label) <= 28 and all(o[0] != label for o in options),
                                       "repeated or long option (28 characters max)")
                        options.append([label, len(code) + 1])
                        block(option, placed, context)
                        jumps.append(["jump"])
                        code.append(jumps[-1])
                    for jump in jumps:
                        jump.append(len(code) + 1)
                case ["say", who, text]:
                    rows = textwrap.wrap(line.text(text), 29, break_on_hyphens=False)
                    code.append([op, who, [rows[i:i+3] for i in range(0, len(rows), 3)]])
                case ["move", who, "to", x, y, "over", duration, "ticks"]:
                    code.append([op, who, *line.point(x, y), line.number(duration)])
                case ["show", who, frame, *args]:
                    line.require(frame in entities[who]["frames"], f"unknown frame {who}.{frame}")
                    line.require(not args or (len(args) == 3 and args[0] == "at"), "expected at X Y")
                    code.append([op, who, frame] + (line.point(*args[1:]) if args else []))
                case ["play", who, anim]:
                    line.require(anim in entities[who]["animations"], "unknown animation")
                    code.append(line.words)
                case ["set" | "clear", flag] if flag in flags:
                    code.append(line.words)
                case ["give" | "remove", item] if item in items:
                    code.append(line.words)
                case ["go", room]:
                    line.require(room in rooms and context == "action", "invalid transition")
                    code.append(line.words)
                case ["hide" | "wait", _] | ["stop"]:
                    code.append(line.words)
                case _:
                    line.require(False, "unknown action or operand")
            previous = op

    def handler(line, placed, context="action"):
        address = len(code) + 1
        block(line, placed, context)
        code.append(["stop"])
        return address

    for name, room in rooms.items():
        places, timers, events, handlers = {}, {}, {}, {}
        data = {"places": [], "timers": [], "actions": [], "uses": {}}
        result["rooms"][name] = data
        for line in room.children:
            match line.words:
                case ["place", who, "at", x, y, *extra] if extra in ([], ["hidden"]):
                    line.require(not line.children and who in kinds and who not in places
                                 and who not in placed_items, "unknown or repeated placement")
                    if who in items:
                        placed_items.add(who)
                    places[who] = line
                    data["places"].append([who, *line.point(x, y), int(bool(extra))])
                case ["every", duration, "ticks", "emit", event]:
                    line.require(not line.children and event not in timers, "invalid timer")
                    timers[line.name(event)] = line.number(duration)
                case ["on", *trigger] if trigger:
                    line.require(tuple(trigger) not in handlers, "duplicate handler")
                    handlers[tuple(trigger)] = line
                case _:
                    line.require(False, "expected placement, timer or handler")
        room.require("player" in places, "missing player")
        for trigger, line in handlers.items():
            match trigger:
                case ("enter" | "leave" as kind,):
                    data[kind] = handler(line, places, kind)
                case ("event", event):
                    events[event] = handler(line, places, "event")
                case ("use", item, "with", target) if item in items and target in places:
                    data["uses"][item + ":" + target] = handler(line, places)
                case (verb, who) if who in places and verb not in ("use", "enter", "leave", "event"):
                    line.require(len(verb) <= 11, "verb exceeds 11 characters")
                    data["actions"].append([who, line.name(verb), handler(line, places)])
                case _:
                    line.require(False, "unknown target or invalid trigger")
        room.require(timers.keys() == events.keys(), f"unpaired events {timers.keys() ^ events.keys()}")
        data["timers"] = [[ticks, events[event]] for event, ticks in timers.items()]
    shared = set.intersection(*({p[0] for p in r["places"]} for r in result["rooms"].values()))
    result["fallbacks"] = {verb: handler(line, shared) for verb, line in fallbacks.items()}
    result["verbs"] = [v for v in fallbacks if v != "use"]
    return result


def lua(value):
    """Only emit literal data. Story names and text never become Lua expressions."""
    if isinstance(value, dict):
        return "{" + ",\n".join(f"[{lua(k)}]={lua(v)}" for k, v in value.items()) + "}"
    if isinstance(value, list):
        sep = ",\n" if value and isinstance(value[0], list) else ","
        return "{" + sep.join(map(lua, value)) + "}"
    return json.dumps(value)


def assemble(template, paths):
    """Combine an art cart, explicit story inputs and the shared engine."""
    story = compile_story(paths)
    header, art = template.split("-- insert spieler\n")
    scene = "story=" + lua(story) + "\n" + ENGINE.read_text(encoding="utf-8") + "\n"
    if len(scene) + len(art.partition("\n__gfx__")[0]) > 65535:
        raise ValueError("Spieler sketch exceeds Lua source budget")
    return header + scene + art


def cartridge(demo):
    return assemble((ART / f"{demo}.p8").read_text(encoding="utf-8"),
                    [EXAMPLES / name for name in DEMOS[demo]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", choices=DEMOS)
    args = parser.parse_args()
    try:
        data = cartridge(args.demo)
        output = ART / "build" / f"{args.demo}.p8"
        output.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=output.parent) as tmp:
            path = Path(tmp) / output.name
            path.write_text(data, encoding="utf-8")
            path.replace(output)
        print(f"Built {output}")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
