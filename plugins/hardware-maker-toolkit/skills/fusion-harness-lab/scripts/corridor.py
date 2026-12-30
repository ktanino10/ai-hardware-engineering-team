"""Bounded geometric search for orthogonal cable ends. No electrical net assignments."""
from __future__ import annotations

import argparse
import hashlib
from heapq import heappop, heappush
import json
import math
from pathlib import Path

AXES = tuple(tuple(k if i == j else 0 for i in range(3)) for j in range(3) for k in (1, -1))
LIMIT = 200_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def point(x):
    return isinstance(x, list) and len(x) == 3 and all(number(v) for v in x)


def box(x):
    return isinstance(x, list) and len(x) == 2 and all(point(p) for p in x) and all(
        a < b for a, b in zip(*x))


def check(m):
    require(isinstance(m, dict) and m.get('unit') == 'mm', 'unit: mm required')
    require(box(m.get('bounds')), 'finite positive bounds required')
    step = m.get('grid')
    require(number(step) and step > 0, 'positive grid required')
    require(isinstance(m.get('keepouts'), list), 'declare keepouts, including swept volumes')
    require(isinstance(m.get('cables'), list) and m['cables'], 'no cables')
    ids = set()
    for obj in m['keepouts'] + m['cables']:
        require(isinstance(obj, dict), 'each entry must be an object')
        tag = obj.get('id')
        require(isinstance(tag, str) and tag.strip() and tag not in ids, 'unique nonempty id required')
        ids.add(tag)
    for ob in m['keepouts']:
        require(ob.get('kind') in ('part','rotor','tool','insertion','reserved') and box(ob.get('box')),
                f"{ob['id']}: invalid keepout kind or box")
    lo, hi = m['bounds']
    for c in m['cables']:
        tag = c['id']
        for key in ('od','gap','straight','bend'):
            require(number(c.get(key)) and c[key] > 0, f'{tag}: positive {key} required')
        require(c['bend'] > c['od']/2, f'{tag}: bend must exceed outside radius')
        for key in ('a','b'):
            e = c.get(key)
            require(isinstance(e, dict) and point(e.get('p')), f'{tag}.{key}: exact exit p required')
            require(point(e.get('out')) and tuple(e['out']) in AXES, f'{tag}.{key}: cardinal out required')
            require(type(e.get('count')) is int and e['count'] > 0, f'{tag}.{key}: missing count')
            for a, p, b in zip(lo,e['p'],hi):
                q = (p-a)/step
                require(a <= p <= b and math.isfinite(q) and abs(round(q)-q) <= 1e-9,
                        f'{tag}.{key}: endpoint outside bounds or off grid; do not snap')
        require(c['a']['p'] != c['b']['p'], f'{tag}: coincident endpoints')


def extent(a,b):
    return [tuple(map(min,a,b)),tuple(map(max,a,b))]


def separated(a,b,gap):
    return any(max(a[0][i]-b[1][i], b[0][i]-a[1][i]) > gap for i in range(3))


def compact(path):
    result = [path[0]]
    prev = None
    for a,b in zip(path,path[1:]):
        d = tuple(y-x for x,y in zip(a,b))
        if prev is not None and d != prev:
            result.append(a)
        prev = d
    return result+[path[-1]]


def search(m,c,reserved):
    lo,hi = m['bounds']
    step = m['grid']
    def to_grid(v):
        return tuple(round((x-a)/step) for x,a in zip(v,lo))
    def mm(v):
        return tuple(a+x*step for a,x in zip(lo,v))
    start,goal = to_grid(c['a']['p']),to_grid(c['b']['p'])
    first = tuple(c['a']['out'])
    last = tuple(-x for x in c['b']['out'])
    shell = c['od']/2 + c['bend']
    safe = shell + c['gap']
    obstacles = [(ob['box'],safe,ob['id']) for ob in m['keepouts']]
    obstacles += [(bb,shell+r+max(c['gap'],g),name) for bb,r,g,name in reserved]
    blocked = set()
    def clear(a,b):
        bb = extent(mm(a),mm(b))
        if any(x < lim+safe for x,lim in zip(bb[0],lo)) or any(x > lim-safe for x,lim in zip(bb[1],hi)):
            blocked.add('bounds')
            return False
        for k,d,name in obstacles:
            if not separated(bb,k,d):
                blocked.add(name)
                return False
        return True
    def h(v):
        return sum(abs(y-x) for x,y in zip(v,goal))
    entry = math.ceil((c['straight']+c['bend'])/step)
    middle = math.ceil(2*c['bend']/step)
    cap = max(entry,middle,math.ceil(2*c['straight']/step))
    seed = (start,first,0,True)
    queue = [(h(start),0,seed)]
    costs = {seed:0}
    parents = {seed:None}
    visits = 0
    if not clear(start,start) or not clear(goal,goal):
        return None,0,sorted(blocked)
    while queue and visits < LIMIT:
        _,cost,state = heappop(queue)
        if cost > costs[state]:
            continue
        visits += 1
        pos,old,run,initial = state
        if pos == goal:
            required = math.ceil(2*c['straight']/step) if initial else entry
            if old == last and run >= required:
                pts = []
                while state is not None:
                    pts.append(state[0])
                    state = parents[state]
                if len(set(pts)) != len(pts):
                    return None,visits,['self-crossing; change grid or route order']
                route = [mm(v) for v in compact(pts[::-1])]
                return route,visits,[]
            continue
        for d in AXES:
            turn = d != old
            if turn and (run < (entry if initial else middle) or d == tuple(-k for k in old)):
                continue
            q = tuple(x+y for x,y in zip(pos,d))
            if q == start or (q == goal and d != last):
                continue
            nxt = (q,d,1 if turn else min(cap,run+1),initial and not turn)
            candidate = cost+1+(2 if turn else 0)
            if candidate >= costs.get(nxt,math.inf) or not clear(pos,q):
                continue
            costs[nxt] = candidate
            parents[nxt] = state
            heappush(queue,(candidate+h(q),candidate,nxt))
    if queue:
        blocked.add('search limit')
    return None,visits,sorted(blocked)


def route(m):
    check(m)
    trials = []
    best = None
    orders = [m['cables']]
    if len(m['cables'])>1:
        orders.append(m['cables'][::-1])
    for order in orders:
        taken,results = [],[]
        for c in order:
            pts,visits,blockers = search(m,c,taken)
            rec = dict(id=c['id'],expanded=visits,blockers=blockers,
                       end_counts=[c[k]['count'] for k in ('a','b')],electrical='unverified')
            if pts:
                r = c['bend']
                length = sum(map(math.dist,pts,pts[1:]))-(2-math.pi/2)*r*(len(pts)-2)
                rec.update(vertices=pts,length_mm=round(length,6),bend_mm=r,radius_mm=c['od']/2)
                taken.extend((extent(a,b),c['od']/2+r,c['gap'],c['id']) for a,b in zip(pts,pts[1:]))
            results.append(rec)
        trials.append(dict(order=[r['id'] for r in results],checks=results))
        if all('vertices' in r for r in results):
            total = sum(r['length_mm'] for r in results)
            if best is None or total < best[0]:
                best = (total,results)
    return dict(status='candidate' if best else 'unresolved',scope='orthogonal box corridors only; assembly and electrical status unknown',
                routes=best[1] if best else [],trials=trials)


def run(path):
    data = path.read_bytes()
    try:
        result = route(json.loads(data))
    except (ValueError, OverflowError) as e:
        result = dict(status='invalid',error=str(e),routes=[])
    result['input_sha256'] = hashlib.sha256(data).hexdigest()
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    record = run(args.input)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(record,f,ensure_ascii=False,allow_nan=False,indent=2)
        f.write('\n')
    print(record['status'],record.get('error',''),args.output)
    raise SystemExit({'candidate':0,'unresolved':2,'invalid':3}[record['status']])
