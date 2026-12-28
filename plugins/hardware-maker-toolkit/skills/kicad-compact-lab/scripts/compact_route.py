"""Two-face Manhattan tree routing with negotiated congestion; no assumed planes."""
from collections import Counter
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import pairwise
from random import Random

from compact_model import FACES, LAYERS, close, contains, mm, require, share, xy


@dataclass(frozen=True)
class Piece:
    net: str
    a: tuple
    b: tuple
    width: int
    drill: int = 0

    @property
    def layers(self):
        return (0, 1) if self.drill else (self.a[2],)

    @property
    def rect(self):
        r = self.width // 2
        x, y, _ = self.a
        u, v, _ = self.b
        return min(x, u) - r, min(y, v) - r, max(x, u) + r, max(y, v) + r


class Mask:
    """Rasterize strict open intervals; copper at exactly the specified gap is allowed."""

    def __init__(self, board, step, rule):
        self.step, self.rule = step, rule
        self.ox, self.oy = -(-board[0] // step), -(-board[1] // step)
        self.nx = board[2] // step - self.ox + 1
        self.ny = board[3] // step - self.oy + 1
        self.trace = [bytearray(self.nx * self.ny) for _ in FACES]
        self.via = bytearray(self.nx * self.ny)

    def index(self, x, y):
        return (y // self.step - self.oy) * self.nx + x // self.step - self.ox

    def paint(self, pixels, rect, margin):
        x, y, u, v = rect
        left = max(0, (x - margin) // self.step + 1 - self.ox)
        top = max(0, (y - margin) // self.step + 1 - self.oy)
        right = min(self.nx, (u + margin - 1) // self.step + 1 - self.ox)
        bottom = min(self.ny, (v + margin - 1) // self.step + 1 - self.oy)
        if left >= right:
            return
        row = b"\x01" * (right - left)
        for j in range(top, bottom):
            k = j * self.nx
            pixels[k + left:k + right] = row

    def obstacle(self, rect, layers, clearance, same=False, fixed=False):
        gap = max(self.rule["clearance"], clearance)
        if not same:
            # Half a step prevents a thin off-grid keepout slipping between samples.
            margin = self.rule["width"] // 2 + gap + (self.step // 2 if fixed else 0)
            for z in layers:
                self.paint(self.trace[z], rect, margin)
        if self.rule["via"]:
            self.paint(self.via, rect, self.rule["via"]["diameter"] // 2 + gap)


def nodes(pad):
    return [(*pad.at, z) for z in LAYERS[pad.layer]]


def connect(board, edge, pad, tree, hard, soft, history, toll):
    step, rule = hard.step, hard.rule
    wall = edge + rule["width"] // 2
    via_wall = edge + rule["via"]["diameter"] // 2 if rule["via"] else None
    x0, y0, x1, y1 = board
    xs = [p[0] for p in tree]
    ys = [p[1] for p in tree]
    l, r, t, b = min(xs), max(xs), min(ys), max(ys)

    def inside(x, y, d):
        return x0 + d <= x <= x1 - d and y0 + d <= y <= y1 - d

    def estimate(x, y):
        return (max(l - x, x - r, 0) + max(t - y, y - b, 0)) // step

    dist, prev, queue = {}, {}, []
    for p in nodes(pad):
        x, y, z = p
        if inside(x, y, wall) and not hard.trace[z][hard.index(x, y)]:
            dist[p], prev[p] = 0, None
            heappush(queue, (estimate(x, y), 0, p))
    while queue:
        _, neg_cost, p = heappop(queue)
        if dist[p] != -neg_cost:
            continue
        if p in tree:
            path = []
            while p is not None:
                path.append(p)
                p = prev[p]
            return path, None
        if len(dist) > 250_000:
            return [], "state_limit"
        x, y, z = p
        neighbors = [(x + step, y, z), (x - step, y, z), (x, y + step, z), (x, y - step, z)]
        if via_wall is not None and inside(x, y, via_wall) and not hard.via[hard.index(x, y)]:
            neighbors.append((x, y, 1 - z))
        for q in neighbors:
            u, v, layer = q
            if not inside(u, v, wall):
                continue
            i = hard.index(u, v)
            if hard.trace[layer][i]:
                continue
            via = z != layer
            occupied = soft.trace[layer][i] or (via and soft.via[i])
            cost = -neg_cost + (8 if via else 1) + history[q] + (toll if occupied else 0)
            if q not in dist or cost < dist[q]:
                dist[q], prev[q] = cost, p
                heappush(queue, (cost + estimate(u, v), -cost, q))
    return [], "no_path"


def compress(net, path, rule):
    start = path[0]
    for a, b in pairwise(path):
        if a[2] != b[2]:
            if start != a:
                yield Piece(net, start, a, rule["width"])
            via = rule["via"]
            yield Piece(net, a, b, via["diameter"], via["drill"])
            start = b
        elif start[0] != b[0] and start[1] != b[1]:
            yield Piece(net, start, a, rule["width"])
            start = a
    if start != path[-1]:
        yield Piece(net, start, path[-1], rule["width"])


def gap(net, root, key, reason):
    return {"net": net, "from": root, "to": key, "reason": reason}


def route_net(spec, board, pads, obstacles, routes, net, attempt, history, toll):
    rule = spec["nets"][net]
    hard = Mask(board, spec["grid"], rule)
    soft = Mask(board, spec["grid"], rule)
    for rect, layers, owner, clearance in obstacles:
        hard.obstacle(rect, layers, clearance, same=owner == net, fixed=True)
    for other, (wires, _) in routes.items():
        if other != net:
            for wire in wires:
                soft.obstacle(wire.rect, wire.layers, spec["nets"][other]["clearance"])
    pins = rule["pins"]
    first = (attempt - 1) % len(pins)
    root, *pending = pins[first:] + pins[:first]
    tree = set(nodes(pads[root]))
    wires, missing = [], []
    for key in pending:
        path, reason = connect(board, spec["edge"], pads[key], tree, hard, soft, history, toll)
        if not path:
            missing.append(gap(net, root, key, reason))
            continue
        tree.update(path)
        tree.update(nodes(pads[key]))
        for piece in compress(net, path, rule):
            if piece.drill:
                hard.obstacle(piece.rect, piece.layers, rule["clearance"], same=True)
            wires.append(piece)
    return wires, missing


def nearest(line, point, layer):
    def clamp(a, b, x):
        return min(max(a, b), max(min(a, b), x))

    return (clamp(line.a[0], line.b[0], point[0]), clamp(line.a[1], line.b[1], point[1]), layer)


def inspect(spec, board, obstacles, wires, history):
    """Check continuous copper boxes, not just A* grid samples. Keep one witness per pair/face."""
    hits = {}
    active = []
    max_gap = max(r["clearance"] for r in spec["nets"].values())
    for a in sorted(wires, key=lambda p: p.rect[0]):
        rect, clearance = a.rect, spec["nets"][a.net]["clearance"]
        require(contains(board, rect, spec["edge"]), "route check: edge violation")
        for obstacle, layers, owner, spacing in obstacles:
            if a.drill or (owner != a.net and share(a.layers, layers)):
                require(not close(rect, obstacle, max(clearance, spacing)),
                        f"route check: {a.net} intersects a fixed obstruction")
        active = [b for b in active if b.rect[2] + max_gap > rect[0]]
        for b in active:
            if a.net == b.net and not (a.drill and b.drill):
                continue
            if not share(a.layers, b.layers) or not close(
                    rect, b.rect, max(clearance, spec["nets"][b.net]["clearance"])):
                continue
            for z in a.layers:
                if z in b.layers:
                    q = nearest(b, a.a, z)
                    p = nearest(a, q, z)
                    history[p] += 2
                    history[q] += 2
                    pair = tuple(sorted((a.net, b.net)))
                    if pair[0] != a.net:
                        p, q = q, p
                    hits.setdefault((pair, z), {"nets": list(pair), "layer": FACES[z],
                                                "at": xy(p), "peer_at": xy(q)})
        active.append(a)
    return list(hits.values())


def snapshot(attempt, toll, wires, missing, conflicts):
    tracks, vias = [], []
    length = 0
    for w in wires:
        if w.drill:
            vias.append(dict(net=w.net, at=xy(w.a), diameter=mm(w.width), drill=mm(w.drill)))
        else:
            tracks.append(dict(net=w.net, a=xy(w.a), b=xy(w.b), layer=FACES[w.a[2]], width=mm(w.width)))
            length += abs(w.b[0] - w.a[0]) + abs(w.b[1] - w.a[1])
    phase = "before" if not attempt else ("route" if attempt == 1 else "retry")
    return dict(attempt=attempt, phase=phase, toll=toll, wire_mm=mm(length), tracks=tracks,
                vias=vias, unrouted=missing, conflicts=conflicts)


def negotiate(spec, board, pads, seed):
    rng = Random(seed)
    obstacles = [(p.rect, LAYERS[p.layer], p.net, p.clearance) for p in pads.values()]
    obstacles += [(k["rect"], LAYERS[k["layer"]], None, 0) for k in spec["keepouts"]]
    work = sorted(spec["nets"])
    gaps = [gap(n, r["pins"][0], pin, "pending") for n, r in spec["nets"].items()
            for pin in r["pins"][1:]]
    result = [snapshot(0, 0, [], gaps, [])]
    routes, history = {}, Counter()
    for attempt in range(1, spec["passes"] + 1):
        toll = 0 if attempt == 1 else 4 * (attempt - 1)
        rng.shuffle(work)
        for n in work:
            routes[n] = route_net(spec, board, pads, obstacles, routes, n, attempt, history, toll)
        pieces = [w for n in sorted(routes) for w in routes[n][0]]
        missing = [g for n in sorted(routes) for g in routes[n][1]]
        conflicts = inspect(spec, board, obstacles, pieces, history)
        result.append(snapshot(attempt, toll, pieces, missing, conflicts))
        work = sorted({g["net"] for g in missing} | {n for c in conflicts for n in c["nets"]})
        if not work:
            break
    return result
