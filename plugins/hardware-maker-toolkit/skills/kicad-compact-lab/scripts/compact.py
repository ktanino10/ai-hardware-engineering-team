"""Search explicitly supplied 2-D layouts. This tool never reads or writes KiCad files."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from random import Random
import sys

from compact_model import LAYERS, SCALE, box, close, contains, mm, pads_at, parse, require, share, xy
from compact_route import negotiate


def placement_issue(spec, board, ref, at, placed):
    body = box(at, spec["parts"][ref]["size"])
    if not contains(board, body):
        return f"{ref}: envelope outside outline"
    pads = list(pads_at(spec, ref, at))
    for item in spec["keepouts"]:
        if item["placement"] and close(body, item["rect"], spec["gap"]):
            return f"{ref}: placement keepout"
        for p in pads:
            if share(LAYERS[p.layer], LAYERS[item["layer"]]) and close(
                    p.rect, item["rect"], p.clearance):
                return f"{p.key}: copper keepout"
    for p in pads:
        if not contains(board, p.rect, spec["edge"]):
            return f"{p.key}: copper edge"
    others = []
    for tag, pos in placed.items():
        if tag != ref:
            other = box(pos, spec["parts"][tag]["size"])
            if close(body, other, spec["gap"]):
                return f"{ref}: envelope too close to {tag}"
            others.extend(pads_at(spec, tag, pos))
    for p in pads:
        for q in others:
            if share(LAYERS[p.layer], LAYERS[q.layer]) and close(
                    p.rect, q.rect, max(p.clearance, q.clearance)):
                return f"{p.key}: pad too close to {q.key}"
        others.append(p)
    return None


def sites(part, board, step):
    x, y, u, v = part["window"]
    w, h = (q // 2 for q in part["size"])
    left, top = max(x, board[0] + w), max(y, board[1] + h)
    right, bottom = min(u, board[2] - w), min(v, board[3] - h)
    return (range(-(-left // step), right // step + 1),
            range(-(-top // step), bottom // step + 1))


def all_pads(spec, positions):
    return {p.key: p for ref, at in positions.items() for p in pads_at(spec, ref, at)}


def hpwl(spec, pads, nets):
    total = 0
    for net in nets:
        x, y = zip(*(pads[key].at for key in spec["nets"][net]["pins"]))
        total += max(x) - min(x) + max(y) - min(y)
    return total


def positions_mm(positions):
    return {ref: xy(p) for ref, p in positions.items()}


def anneal(spec, outline, seed, run):
    rng = Random(seed)
    board, step = outline["rect"], spec["grid"]
    parts = spec["parts"]
    fixed = {r: p["at"] for r, p in parts.items() if p["lock"] == "fixed"}
    fixed.update(outline["interfaces"])
    placed = dict(fixed)
    run["positions"] = positions_mm(fixed)
    for ref, at in fixed.items():
        reason = placement_issue(spec, board, ref, at, placed)
        if reason:
            run["reason"] = reason
            return None

    movable = sorted((r for r in parts if r not in fixed),
                     key=lambda r: (-math.prod(parts[r]["size"]), r))
    windows = {}
    for ref in movable:
        xs, ys = windows[ref] = sites(parts[ref], board, step)
        count = len(xs) * len(ys)
        for idx in rng.sample(range(count), min(count, 4096)):
            j, i = divmod(idx, len(xs))
            at = xs[i] * step, ys[j] * step
            if not placement_issue(spec, board, ref, at, placed):
                placed[ref] = at
                break
        else:
            run["reason"] = f"{ref}: no legal start found ({min(count, 4096)} sites tried)"
            return None

    pads = all_pads(spec, placed)
    best = dict(placed)
    cost = lowest = hpwl(spec, pads, spec["nets"])
    steps = spec["steps"] if movable else 0
    accepted = uphill = 0

    def record(i, stage):
        run["placement_history"].append(dict(step=i, stage=stage, positions=positions_mm(placed),
                                             hpwl_mm=mm(cost), best_mm=mm(lowest)))

    record(0, "initial")
    for i in range(1, steps + 1):
        ref = rng.choice(movable)
        axes = windows[ref]
        if rng.random() < 0.25:
            at = tuple(rng.choice(axis) * step for axis in axes)
        else:
            at = tuple(min(axis[-1], max(axis[0], old // step + rng.randint(-2, 2))) * step
                       for old, axis in zip(placed[ref], axes))
        if at != placed[ref] and not placement_issue(spec, board, ref, at, placed):
            new = {p.key: p for p in pads_at(spec, ref, at)}
            changed = sorted({p.net for p in new.values() if p.net is not None})
            delta = hpwl(spec, pads | new, changed) - hpwl(spec, pads, changed)
            temp = 4 * step * (0.01 ** (i / steps))
            if delta <= 0 or rng.random() < math.exp(-delta / temp):
                placed[ref] = at
                pads.update(new)
                cost += delta
                accepted += 1
                uphill += int(delta > 0)
                if cost < lowest:
                    lowest, best = cost, dict(placed)
        if i % max(1, steps // 10) == 0:
            record(i, "anneal")
    placed, cost = best, lowest
    for ref, at in placed.items():
        if ref in fixed:
            require(at == fixed[ref], f"{ref}: lock changed")
        else:
            require(contains(parts[ref]["window"], (*at, *at)), f"{ref}: outside window")
        issue = placement_issue(spec, board, ref, at, placed)
        require(not issue, issue)
    pads = all_pads(spec, placed)
    require(hpwl(spec, pads, spec["nets"]) == cost, "placement score mismatch")
    record(steps, "selected")
    run.update(positions=positions_mm(placed), hpwl_mm=mm(cost), accepted=accepted, uphill=uphill,
               pads={k: dict(at=xy(p.at), layer=p.layer, net=p.net) for k, p in pads.items()})
    return pads


def area(outline):
    x, y, u, v = outline["rect"]
    return (u - x) * (v - y)


def search(raw, allow_interface_moves=False):
    spec = parse(raw)
    original = next(o for o in spec["outlines"] if o["id"] == spec["baseline"])
    for outline in spec["outlines"]:
        for tag, point in outline["interfaces"].items():
            require(allow_interface_moves or point == original["interfaces"][tag],
                    f"{outline['id']}: interface {tag} moved without permission")
    base = area(original)
    runs, eligible = [], []
    for outline in spec["outlines"]:
        for seed in spec["seeds"]:
            size = area(outline)
            run = dict(outline=outline["id"], seed=seed, rect=list(map(mm, outline["rect"])),
                       area_mm2=size / SCALE**2, reduction_pct=round(100 * (base - size) / base, 6),
                       status="placement_blocked", placement_history=[], route_history=[])
            runs.append(run)
            pads = anneal(spec, outline, seed, run)
            if pads is None:
                continue
            run["route_history"] = negotiate(spec, outline["rect"], pads, seed)
            final = run["route_history"][-1]
            if final["unrouted"]:
                run["status"] = "unrouted"
            elif final["conflicts"]:
                run["status"] = "conflicts"
            else:
                run["status"] = "routed_model"
                eligible.append((size, len(final["vias"]), final["wire_mm"], len(runs) - 1))
    return dict(format="compact-result-1", unit="mm", input_sha256=hashlib.sha256(raw).hexdigest(),
                baseline=spec["baseline"], baseline_area_mm2=base / SCALE**2,
                best_index=min(eligible)[-1] if eligible else None, runs=runs,
                overall="not_assessed", scope="2D search only",
                pending=["native KiCad checks", "enclosure fit", "assembly", "electrical/RF",
                         "manufacturing review"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", help="compact-1 JSON file or - for stdin")
    parser.add_argument("--out", type=Path, help="new JSON file only; default stdout")
    parser.add_argument("--allow-interface-moves", action="store_true",
                        help="compare separately authorized interface coordinates")
    args = parser.parse_args()
    try:
        if args.out is not None:
            require(args.out.suffix == ".json" and not args.out.exists() and not args.out.is_symlink(),
                    "--out must be a new .json file")
        limit = 4 * 1024 * 1024
        if args.input == "-":
            raw = sys.stdin.buffer.read(limit + 1)
        else:
            source = Path(args.input)
            require(source.suffix == ".json" and source.is_file(), "expected a local .json file")
            with source.open("rb") as f:
                raw = f.read(limit + 1)
        require(len(raw) <= limit, "input exceeds 4 MiB")
        result = search(raw, args.allow_interface_moves)
        text = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
        if args.out is None:
            sys.stdout.write(text)
        else:
            with args.out.open("x", encoding="utf-8") as out:
                out.write(text)
        return 0 if result["best_index"] is not None else 3
    except (OSError, ValueError, RecursionError) as e:
        print(f"compact: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
