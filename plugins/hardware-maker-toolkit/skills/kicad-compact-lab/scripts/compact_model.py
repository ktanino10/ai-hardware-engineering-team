"""Strict compact-1 input and axis-aligned geometry. Internal length unit: half a nm."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json


SCALE = 2_000_000
FACES = ("F.Cu", "B.Cu")
LAYERS = {"F.Cu": (0,), "B.Cu": (1,), "PTH": (0, 1), "both": (0, 1)}


def mm(x):
    return x / SCALE


def xy(point):
    return [mm(point[0]), mm(point[1])]


def box(at, size):
    x, y = at
    w, h = (v // 2 for v in size)
    return x - w, y - h, x + w, y + h


def contains(outer, inner, gap=0):
    return (outer[0] + gap <= inner[0] and outer[1] + gap <= inner[1]
            and inner[2] + gap <= outer[2] and inner[3] + gap <= outer[3])


def close(a, b, gap):
    return (a[0] < b[2] + gap and b[0] < a[2] + gap
            and a[1] < b[3] + gap and b[1] < a[3] + gap)


def share(a, b):
    return a == b or len(a) == 2 or len(b) == 2


@dataclass(frozen=True)
class Pad:
    key: str
    at: tuple
    rect: tuple
    layer: str
    net: str | None
    clearance: int


def pads_at(spec, ref, at):
    for name, pad in spec["parts"][ref]["pads"].items():
        x, y = pad["offset"]
        pos = (at[0] + x, at[1] + y)
        yield Pad(f"{ref}.{name}", pos, box(pos, pad["size"]), pad["layer"],
                  pad["net"], pad["clearance"])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"duplicate JSON key: {k!r}")
        result[k] = v
    return result


def keys(obj, fields, path):
    require(isinstance(obj, dict), f"{path}: expected object")
    for k in fields:
        require(k in obj, f"{path}.{k}: required")
    for k in obj:
        require(k in fields, f"{path}.{k}: unexpected")


def label(value, path):
    require(isinstance(value, str) and 0 < len(value) <= 256 and value.isprintable()
            and value.strip() == value, f"{path}: invalid label")


def table(value, path, limit):
    require(isinstance(value, dict) and 0 < len(value) <= limit,
            f"{path}: expected object with 1..{limit} entries")
    for name in value:
        label(name, path)
    return value.items()


def sequence(value, path, lo, hi):
    require(isinstance(value, list) and lo <= len(value) <= hi,
            f"{path}: expected array of length {lo}..{hi}")
    return value


def length(value, path, positive=True):
    require(type(value) in (int, Decimal) and -10000 <= value <= 10000
            and (not positive or value > 0)
            and (type(value) is int or value.as_tuple().exponent >= -6),
            f"{path}: invalid mm value (max 6 decimal places)")
    return int(value * SCALE)


def pair(value, path, *, size=False, grid=1):
    result = tuple(length(v, path, size) for v in sequence(value, path, 2, 2))
    require(all(v % grid == 0 for v in result), f"{path}: off grid; no rounding")
    return result


def rect(value, path, window=False):
    x, y, u, v = (length(q, path, False) for q in sequence(value, path, 4, 4))
    require((x <= u and y <= v) if window else (x < u and y < v),
            f"{path}: empty or reversed rectangle")
    return x, y, u, v


def parse(raw):
    def invalid(token):
        raise ValueError(f"non-finite number: {token}")

    try:
        s = json.loads(raw.decode("utf-8"), parse_float=Decimal, parse_constant=invalid,
                       object_pairs_hook=unique)
    except InvalidOperation as exc:
        raise ValueError("decimal outside supported range") from exc
    keys(s, "format unit sources grid edge gap seeds steps passes baseline outlines "
         "keepouts parts nets".split(), "input")
    require(s["format"] == "compact-1" and s["unit"] == "mm", "expected compact-1, mm")
    keys(s["sources"], ["interface", "netlist", "rules"], "sources")
    for name, src in s["sources"].items():
        label(src, f"sources.{name}")
        require(src.lower() not in {"?", "unknown", "tbd", "未定", "不明"},
                f"sources.{name}: unresolved")
    for k in ("grid", "edge", "gap"):
        s[k] = length(s[k], k)
    grid = s["grid"]
    seeds = sequence(s["seeds"], "seeds", 2, 32)
    require(all(type(i) is int and 0 <= i < 2**32 for i in seeds)
            and len(set(seeds)) == len(seeds), "seeds: distinct uint32 values required")
    for key, lo, hi in (("steps", 1, 100000), ("passes", 2, 32)):
        require(type(s[key]) is int and lo <= s[key] <= hi, f"{key}: expected {lo}..{hi}")

    for n, rule in table(s["nets"], "nets", 256):
        path = f"nets.{n}"
        keys(rule, ["pins", "width", "clearance", "via"], path)
        for k in ("width", "clearance"):
            rule[k] = length(rule[k], f"{path}.{k}")
        via = rule["via"]
        if via is not None:
            keys(via, ["diameter", "drill"], path + ".via")
            for k in ("diameter", "drill"):
                via[k] = length(via[k], f"{path}.via.{k}")
            require(via["drill"] < via["diameter"], f"{path}.via: drill >= diameter")
        for pin in sequence(rule["pins"], f"{path}.pins", 2, 1024):
            label(pin, f"{path}.pins")
    max_gap = max(r["clearance"] for r in s["nets"].values())
    actual = {n: [] for n in s["nets"]}
    interfaces = []
    pad_count = 0
    for ref, part in table(s["parts"], "parts", 512):
        path = f"parts.{ref}"
        require("." not in ref, f"{path}: '.' reserved for pad separator")
        require(isinstance(part, dict) and part.get("lock") in ("interface", "fixed", "move"),
                f"{path}.lock: expected interface, fixed or move")
        lock = part["lock"]
        extra = {"interface": [], "fixed": ["at"], "move": ["window"]}[lock]
        keys(part, ["lock", "size", "pads"] + extra, path)
        part["size"] = pair(part["size"], f"{path}.size", size=True)
        if lock == "interface":
            interfaces.append(ref)
        elif lock == "fixed":
            part["at"] = pair(part["at"], f"{path}.at", grid=grid)
        else:
            part["window"] = rect(part["window"], f"{path}.window", window=True)
        for pin, pad in table(part["pads"], f"{path}.pads", 1024):
            pad_count += 1
            require(pad_count <= 4096, "parts: more than 4096 pads")
            p = f"{path}.pads.{pin}"
            require(isinstance(pad, dict) and pad.get("layer") in (*FACES, "PTH"),
                    f"{p}.layer: expected F.Cu, B.Cu or PTH")
            drill = pad["layer"] == "PTH"
            keys(pad, ["offset", "size", "layer", "net"] + (["drill"] if drill else []), p)
            pad["offset"] = pair(pad["offset"], f"{p}.offset", grid=grid)
            pad["size"] = pair(pad["size"], f"{p}.size", size=True)
            require(contains(box((0, 0), part["size"]), box(pad["offset"], pad["size"])),
                    f"{p}: pad outside part envelope")
            if drill:
                pad["drill"] = length(pad["drill"], f"{p}.drill")
                require(pad["drill"] < min(pad["size"]), f"{p}.drill: no annulus")
            net = pad["net"]
            pad["clearance"] = max_gap
            if net is not None:
                require(isinstance(net, str) and net in actual, f"{p}.net: unknown net")
                actual[net].append(f"{ref}.{pin}")
                pad["clearance"] = s["nets"][net]["clearance"]
    for name, pins in actual.items():
        require(sorted(pins) == sorted(s["nets"][name]["pins"]),
                f"nets.{name}.pins: mismatch with assigned pads")

    for i, item in enumerate(sequence(s["keepouts"], "keepouts", 0, 512)):
        path = f"keepouts[{i}]"
        keys(item, ["rect", "layer", "placement"], path)
        item["rect"] = rect(item["rect"], f"{path}.rect")
        require(item["layer"] in (*FACES, "both") and type(item["placement"]) is bool,
                f"{path}: invalid keepout layer or placement flag")
    ids = set()
    for i, outline in enumerate(sequence(s["outlines"], "outlines", 1, 128)):
        path = f"outlines[{i}]"
        keys(outline, ["id", "rect", "interfaces"], path)
        label(outline["id"], path + ".id")
        require(outline["id"] not in ids, f"{path}: duplicate id")
        ids.add(outline["id"])
        x, y, u, v = outline["rect"] = rect(outline["rect"], path + ".rect")
        require(((u - x) // grid + 1) * ((v - y) // grid + 1) <= 1_000_000,
                f"{path}: grid exceeds 1000000 sites per layer")
        locks = outline["interfaces"]
        keys(locks, interfaces, path + ".interfaces")
        for ref in locks:
            locks[ref] = pair(locks[ref], f"{path}.interfaces.{ref}", grid=grid)
    label(s["baseline"], "baseline")
    require(s["baseline"] in ids, "baseline: outline not found")
    require(len(ids) * len(seeds) <= 256, "too many outline × seed combinations")
    return s
