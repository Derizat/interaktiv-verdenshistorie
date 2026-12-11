#!/usr/bin/env python3
"""Build the map data for the Napoleonic Wars page (napoleon/): Europe from November 1799 to November 1815, divided
into about 140 regions with a timeline of who held each one at the end of every month.

There is no dataset of the borders of these years, so the regions are put together from today's provinces in
Natural Earth (French departments, Italian regions, Polish voivodeships and so on). Where a border of the time cuts
through a province of today (the Rhine, the line of the French annexation of 1810, the Elbe), the province is cut
along a few straight lines. The borders are therefore approximate; the timelines in napoleon_regions.py are what was
fact-checked.

    python3 scripts/napoleon.py

Neighbouring provinces share their border points exactly, so regions are merged by edge cancellation, as in
ukraine.py. The borders are then stored once, as arcs between the points where three regions meet, and simplified
arc by arc, so that neighbours still fit together (the idea behind TopoJSON). The page puts the arcs back together.
"""
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ukraine import ROOT, CACHE, NE, fetch, clip_line, dp, dp_line  # noqa: E402
import napoleon_regions as R  # noqa: E402

OUT = os.path.join(ROOT, "napoleon", "data")
BBOX = R.BBOX
TOL = 0.02           # Douglas-Peucker tolerance in degrees (about 2 km)
MIN_ISLAND = 0.004   # islands smaller than this many square degrees are dropped (about 30 km2)
DIGITS = 2


def months():
    y, m = map(int, R.FIRST.split("-"))
    out = []
    while f"{y}-{m:02d}" <= R.LAST:
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


# ---------- geometry: rings are lists of (lon, lat) tuples without a repeated last point ----------

NEW = set()   # points made by cutting, which the neighbours of the cut province do not have yet
OPEN = []     # chains that did not close when rings were merged (there should be none)


def pt(x, y):
    return (round(x, 6), round(y, 6))


def ring_area(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2


def cross_pt(p, q, nx, ny, c):
    """Where the edge p-q meets the line nx*x + ny*y = c. The ends are ordered first, so that the two provinces
    that share the edge get exactly the same point."""
    if q < p:
        p, q = q, p
    fp, fq = nx * p[0] + ny * p[1] - c, nx * q[0] + ny * q[1] - c
    t = fp / (fp - fq)
    x = pt(p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
    NEW.add(x)
    return x


def clip(ring, nx, ny, c):
    """The part of a ring where nx*x + ny*y <= c (Sutherland-Hodgman)."""
    out = []
    f = [nx * p[0] + ny * p[1] - c for p in ring]
    if max(f) <= 0:
        return ring
    if min(f) > 0:
        return None
    for i, q in enumerate(ring):
        fp, fq = f[i - 1], f[i]
        if (fq <= 0) != (fp <= 0):
            x = cross_pt(ring[i - 1], q, nx, ny, c)
            if not out or out[-1] != x:
                out.append(x)
        if fq <= 0 and (not out or out[-1] != q):
            out.append(q)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out if len(out) >= 3 and abs(ring_area(out)) > 1e-10 else None


def halfplanes(zone):
    """The inside of a convex polygon as half-planes nx*x + ny*y <= c."""
    if ring_area(zone) < 0:
        zone = zone[::-1]
    out = []
    for i, (bx, by) in enumerate(zone):
        ax, ay = zone[i - 1]
        nx, ny = by - ay, ax - bx
        out.append((nx, ny, nx * ax + ny * ay))
    return out


def bounds(ring):
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def split(rings, zone):
    """Rings cut by a convex zone: (the parts inside, the parts outside)."""
    zb = bounds(zone)
    hps = halfplanes(zone)
    inside, outside = [], []
    for ring in rings:
        b = bounds(ring)
        if b[2] <= zb[0] or b[0] >= zb[2] or b[3] <= zb[1] or b[1] >= zb[3]:
            outside.append(ring)
            continue
        cur = ring
        for nx, ny, c in hps:
            out = clip(cur, -nx, -ny, -c)
            if out:
                outside.append(out)
            cur = clip(cur, nx, ny, c)
            if not cur:
                break
        if cur:
            inside.append(cur)
    return inside, outside


def node(rings):
    """Insert the points made by cutting into every edge they lie on, so that neighbours share them again."""
    cell = 0.25
    grid = defaultdict(list)
    for v in NEW:
        grid[(math.floor(v[0] / cell), math.floor(v[1] / cell))].append(v)
    eps = 2e-6
    out = []
    for ring in rings:
        res = []
        for i, q in enumerate(ring):
            p = ring[i - 1]
            x0, x1 = sorted((p[0], q[0]))
            y0, y1 = sorted((p[1], q[1]))
            found = []
            dx, dy = q[0] - p[0], q[1] - p[1]
            L2 = dx * dx + dy * dy
            for gx in range(math.floor((x0 - eps) / cell), math.floor((x1 + eps) / cell) + 1):
                for gy in range(math.floor((y0 - eps) / cell), math.floor((y1 + eps) / cell) + 1):
                    for v in grid.get((gx, gy), ()):
                        if v == p or v == q:
                            continue
                        t = ((v[0] - p[0]) * dx + (v[1] - p[1]) * dy) / L2
                        if 0 < t < 1 and abs((v[0] - p[0]) * dy - (v[1] - p[1]) * dx) <= eps * math.sqrt(L2):
                            found.append((t, v))
            for _, v in sorted(set(found)):
                if res[-1:] != [v]:
                    res.append(v)
            if res[-1:] != [q]:
                res.append(q)
        if len(res) > 1 and res[0] == res[-1]:
            res.pop()
        out.append(res)
    return out


def dissolve(rings):
    """Merge rings that share edges: an edge walked in both directions disappears; the rest are chained into
    simple rings (counterclockwise outlines, clockwise holes)."""
    # Count instead of a set: where a cut leaves a zero-width bridge, the same edge can occur more than once.
    count = defaultdict(int)
    for ring in rings:
        for i, b in enumerate(ring):
            a = ring[i - 1]
            if a != b:
                count[(a, b)] += 1
    edges = []
    for (a, b), n in count.items():
        edges += [(a, b)] * (n - count.get((b, a), 0))
    nxt = defaultdict(list)
    for a, b in sorted(edges):
        nxt[a].append(b)
    out = []
    for a in list(nxt):
        while nxt[a]:
            path, pos, cur = [a], {a: 0}, a
            while True:
                if not nxt[cur]:      # an open chain: the input was not a clean set of rings
                    OPEN.append(path)
                    break
                b = nxt[cur].pop()
                if b in pos:
                    i = pos[b]
                    loop = path[i:]
                    if len(loop) >= 3:
                        out.append(loop)
                    for v in loop[1:]:
                        del pos[v]
                    del path[i + 1:]
                    cur = b
                    if i == 0:
                        break
                else:
                    pos[b] = len(path)
                    path.append(b)
                    cur = b
    return out


def sphere_km2(ring):
    """Area of a ring on the sphere in km2 (the sign follows the winding)."""
    s = 0.0
    n = len(ring)
    for i in range(n):
        s += math.radians(ring[(i + 1) % n][0] - ring[i - 1][0]) * math.sin(math.radians(ring[i][1]))
    return -s * 6371.0088 ** 2 / 2


def inside(p, ring):
    x, y = p
    c = False
    for i, (x2, y2) in enumerate(ring):
        x1, y1 = ring[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


# ---------- provinces to regions ----------

def ne(name):
    return json.load(open(fetch(NE + name + ".geojson", os.path.join(CACHE, "ne", name + ".geojson"))))


def load_units():
    """Natural Earth provinces inside the map frame: key 'Country/Name' -> rings, clipped to the frame."""
    frame = [(BBOX[0], BBOX[1]), (BBOX[2], BBOX[1]), (BBOX[2], BBOX[3]), (BBOX[0], BBOX[3])]
    hps = halfplanes(frame)
    units = []
    for f in ne("ne_10m_admin_1_states_provinces")["features"]:
        g, p = f["geometry"], f["properties"]
        if not g:
            continue
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = []
        for poly in polys:
            for k, r in enumerate(poly):
                r = [pt(x, y) for x, y in r[:-1]]
                r = [q for i, q in enumerate(r) if q != r[i - 1]]
                if len(r) < 3:
                    continue
                b = bounds(r)
                if b[2] < BBOX[0] or b[0] > BBOX[2] or b[3] < BBOX[1] or b[1] > BBOX[3]:
                    continue
                # Outlines counterclockwise, holes clockwise, whatever the file uses.
                if (ring_area(r) > 0) != (k == 0):
                    r = r[::-1]
                for nx, ny, c in hps:
                    r = r and clip(r, nx, ny, c)
                if r:
                    rings.append(r)
        if rings:
            units.append({"key": f"{p['admin']}/{p['name']}", "admin": p["admin"], "name": p["name"],
                          "group": p.get("region"), "rings": rings})
    return units


def assign(units):
    """Region id -> rings, following the unit lists and the cuts in napoleon_regions.py."""
    by_key = defaultdict(list)
    for u in units:
        by_key[u["key"]].append(u)
        by_key[f"{u['admin']}/@{u['group']}"].append(u)
    claimed = {}
    # Exact names first, then groups ("Country/@Group"), then the rest of a country ("Country/*").
    rank = lambda sel: 2 if sel.endswith("/*") else 1 if "/@" in sel else 0  # noqa: E731
    for level in (0, 1, 2):
        for reg in R.REGIONS:
            for sel in reg["units"]:
                if rank(sel) != level:
                    continue
                if level == 2:
                    got = [u for u in units if u["admin"] == sel[:-2]]
                elif sel in by_key:
                    got = by_key[sel]
                else:
                    raise SystemExit(f"no province matches {sel!r}")
                for u in got:
                    if id(u) not in claimed:
                        claimed[id(u)] = reg["id"]
                    elif level == 0 and claimed[id(u)] != reg["id"]:
                        raise SystemExit(f"{u['key']} is in both {claimed[id(u)]} and {reg['id']}")
    drop = set(R.DROP)
    missing = sorted({u["key"] for u in units if id(u) not in claimed and u["key"] not in drop})
    if missing:
        raise SystemExit("provinces without a region: " + "; ".join(missing))

    ids = {reg["id"] for reg in R.REGIONS}
    pieces = defaultdict(list)
    for u in units:
        if u["key"] in drop:
            continue
        rest = u["rings"]
        for sels, zones, rid in R.CUTS:
            if rid not in ids:
                raise SystemExit(f"cut to unknown region {rid!r}")
            if u["key"] not in sels and f"{u['admin']}/*" not in sels:
                continue
            for zone in zones:
                got, rest = split(rest, [pt(x, y) for x, y in zone])
                pieces[rid] += got
        pieces[claimed[id(u)]] += rest
    return pieces


# ---------- arcs ----------

def on_frame(a, b):
    return (a[0] == b[0] and a[0] in (BBOX[0], BBOX[2])) or (a[1] == b[1] and a[1] in (BBOX[1], BBOX[3]))


def topology(rings_of):
    """Region rings -> (arcs, the regions on each side of every arc, and every ring as a list of signed arc numbers:
    i for arc i walked forwards, ~i for backwards)."""
    left = {}
    for rid, rings in rings_of.items():
        for ring in rings:
            for i, b in enumerate(ring):
                left[(ring[i - 1], b)] = rid

    def sides(a, b):
        other = left.get((b, a))
        return other if other is not None else ("frame" if on_frame(a, b) else None)

    nbrs = defaultdict(set)
    kinds = defaultdict(set)
    for (a, b), rid in left.items():
        nbrs[a].add(b)
        nbrs[b].add(a)
        k = frozenset((rid, sides(a, b)))
        kinds[a].add(k)
        kinds[b].add(k)
    junction = {v for v in nbrs if len(nbrs[v]) != 2 or len(kinds[v]) != 1}

    arcs, arc_sides, index = [], [], {}
    out = {}
    for rid, rings in rings_of.items():
        out[rid] = []
        for ring in rings:
            n = len(ring)
            cuts = [i for i in range(n) if ring[i] in junction]
            refs = []
            if not cuts:
                # A closed arc (an island, or an enclave): start at its smallest point, in the direction of the
                # smaller neighbour, so that the ring on the other side finds the same arc.
                i = min(range(n), key=lambda j: ring[j])
                pts = ring[i:] + ring[:i]
                forward = pts[1] <= pts[-1]
                pts.append(pts[0])
                runs = [(pts, forward, ("loop", pts[0], pts[1] if forward else pts[-2]))]
            else:
                runs = []
                for j, start in enumerate(cuts):
                    end = cuts[(j + 1) % len(cuts)]
                    pts, i = [ring[start]], start
                    while True:
                        i = (i + 1) % n
                        pts.append(ring[i])
                        if i == end:
                            break
                    forward = (pts[0], pts[1]) <= (pts[-1], pts[-2])
                    canon = pts if forward else pts[::-1]
                    runs.append((pts, forward, (canon[0], canon[1], canon[-1])))
            for pts, forward, key in runs:
                if key not in index:
                    index[key] = len(arcs)
                    arcs.append(pts if forward else pts[::-1])
                    arc_sides.append([None, None])
                a = index[key]
                # The region is on the left of its own rings; the other side is a region, the sea or the frame.
                arc_sides[a][0 if forward else 1] = rid
                arc_sides[a][1 if forward else 0] = sides(pts[0], pts[1])
                refs.append(a if forward else ~a)
            out[rid].append(refs)
    return arcs, arc_sides, out


def dp_open(pts, tol):
    """Douglas-Peucker on an open line; both ends stay."""
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        best, idx = tol, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * (px - ax) - dx * (py - ay)) / L if L else math.hypot(px - ax, py - ay)
            if d > best:
                best, idx = d, i
        if idx > 0:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def simplify(arcs):
    out = []
    for a in arcs:
        s = dp(a, TOL) if a[0] == a[-1] else dp_open(a, TOL)
        s = [(round(x, DIGITS), round(y, DIGITS)) for x, y in s]
        out.append([p for i, p in enumerate(s) if i == 0 or p != s[i - 1]])
    return out


def densify(arc, step=1.0):
    """Extra points on long straight edges: d3 draws edges as great circles, which bend away from a straight cut."""
    out = [arc[0]]
    for (ax, ay), (bx, by) in zip(arc, arc[1:]):
        n = int(max(abs(bx - ax), abs(by - ay)) / step)
        out += [(round(ax + (bx - ax) * i / (n + 1), 3), round(ay + (by - ay) * i / (n + 1), 3)) for i in range(1, n + 1)]
        out.append((bx, by))
    return out


def stitch(refs, arcs):
    pts = []
    for r in refs:
        a = arcs[r] if r >= 0 else arcs[~r][::-1]
        pts += a if not pts else a[1:]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts.pop()
    return pts


def label_point(ring):
    """A point well inside a ring: the grid point farthest from its edge."""
    x0, y0, x1, y1 = bounds(ring)
    best, at_ = -1.0, ((x0 + x1) / 2, (y0 + y1) / 2)
    n = 14
    for i in range(1, n):
        for j in range(1, n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n
            if not inside((x, y), ring):
                continue
            d = min(seg_dist(x, y, ring[k - 1], ring[k]) for k in range(len(ring)))
            if d > best:
                best, at_ = d, (x, y)
    return [round(at_[0], 2), round(at_[1], 2)]


def seg_dist(x, y, a, b):
    # Longitude is squeezed by about cos(50 degrees), so that "far from the edge" is in true distance.
    k = 0.64
    ax, ay, bx, by, px = a[0] * k, a[1], b[0] * k, b[1], x * k
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((px - ax) * dx + (y - ay) * dy) / L2)) if L2 else 0.0
    return math.hypot(px - ax - t * dx, y - ay - t * dy)


# ---------- timelines ----------

def at(points, m):
    """The last row of a list of (from month, ...) rows that starts at or before month m."""
    cur = None
    for row in points:
        if row[0] <= m:
            cur = row
    return cur


def timeline(reg, all_months):
    """Runs of months with the same owner, status, occupation and note: [index of first month, owner, status,
    occupying side or '', note]."""
    runs = []
    for i, m in enumerate(all_months):
        row = at(reg["tl"], m)
        if row is None:
            raise SystemExit(f"{reg['id']}: no owner in {m}")
        owner = row[1]
        note = row[2] if len(row) > 2 and row[2] else ""
        status = row[3] if len(row) > 3 else None
        if status is None:
            if owner not in R.STATES:
                raise SystemExit(f"{reg['id']}: no status for {owner!r} in {m}")
            st = at(R.STATES[owner], m)
            if st is None:
                raise SystemExit(f"{reg['id']}: {owner!r} has no status in {m}")
            status = st[1]
        occ, occ_note = "", ""
        for o in reg.get("occ", ()):
            if o[0] <= m <= o[1]:
                occ, occ_note = o[2], (o[3] if len(o) > 3 else "")
        if occ_note:
            note = occ_note
        cur = [owner, status, occ, note]
        if not runs or runs[-1][1:] != cur:
            runs.append([i] + cur)
    return runs


# ---------- basemap ----------

def lines_of(g):
    return g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]


def basemap():
    rivers = defaultdict(list)
    for src in ("ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe"):
        for f in ne(src)["features"]:
            p, g = f["properties"], f["geometry"]
            name = R.RIVERS.get(p.get("name") or p.get("name_en"))
            if not name or not g:
                continue
            for ln in lines_of(g):
                for run in clip_line(ln, BBOX):
                    s = [[round(x, 2), round(y, 2)] for x, y in dp_line(run, TOL)]
                    s = [q for i, q in enumerate(s) if i == 0 or q != s[i - 1]]
                    if len(s) >= 2 and s not in rivers[name]:
                        rivers[name].append(s)
    rivers = [{"type": "Feature", "properties": {"n": n}, "geometry": {"type": "MultiLineString", "coordinates": c}}
              for n, c in sorted(rivers.items())]
    lakes, seen = [], set()
    for src in ("ne_10m_lakes", "ne_10m_lakes_europe"):
        for f in ne(src)["features"]:
            g, p = f["geometry"], f["properties"]
            if not g:
                continue
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            out = []
            for poly in polys:
                r = [pt(x, y) for x, y in poly[0][:-1]]
                b = bounds(r)
                if b[2] < BBOX[0] or b[0] > BBOX[2] or b[3] < BBOX[1] or b[1] > BBOX[3] or abs(ring_area(r)) < 0.012:
                    continue
                if (p.get("name") or "") in R.NO_LAKES:
                    continue
                s = dp(r + [r[0]], TOL)
                s = [[round(x, 2), round(y, 2)] for x, y in s]
                if len(s) >= 4:
                    out.append([s if ring_area([tuple(q) for q in s[:-1]]) < 0 else s[::-1]])
            key = (p.get("name"), round(bounds([tuple(q) for q in out[0][0]])[0], 1)) if out else None
            if out and key not in seen:
                seen.add(key)
                lakes.append({"type": "Feature", "properties": {"n": p.get("name")},
                              "geometry": {"type": "MultiPolygon", "coordinates": out}})
    return {"bbox": BBOX, "source": "Natural Earth (public domain)",
            "rivers": {"type": "FeatureCollection", "features": rivers},
            "lakes": {"type": "FeatureCollection", "features": lakes}}


# ---------- build ----------

def build():
    all_months = months()
    units = load_units()
    pieces = assign(units)
    flat = [(rid, r) for rid, rings in pieces.items() for r in rings]
    noded = node([r for _, r in flat])
    by_region = defaultdict(list)
    for (rid, _), r in zip(flat, noded):
        by_region[rid].append(r)
    rings_of = {reg["id"]: dissolve(by_region[reg["id"]]) for reg in R.REGIONS}
    empty = [rid for rid, rings in rings_of.items() if not rings]
    if empty:
        raise SystemExit("regions without land: " + ", ".join(empty))

    # Small islands go before the arcs are made. A ring is an island when none of its edges has a neighbour.
    used = {(r[i - 1], b) for rings in rings_of.values() for r in rings for i, b in enumerate(r)}
    for rid, rings in rings_of.items():
        big = max(abs(ring_area(r)) for r in rings)
        rings_of[rid] = [r for r in rings if abs(ring_area(r)) >= MIN_ISLAND or abs(ring_area(r)) == big
                         or any((b, r[i - 1]) in used for i, b in enumerate(r))]
    raw_arcs, arc_sides, refs_of = topology(rings_of)
    arcs = simplify(raw_arcs)

    order = {reg["id"]: i for i, reg in enumerate(R.REGIONS)}
    regions = []
    for reg in R.REGIONS:
        rid = reg["id"]
        outer, holes = [], []
        for refs, raw in zip(refs_of[rid], rings_of[rid]):
            pts = stitch(refs, arcs)
            if len(pts) < 3 or abs(ring_area(pts)) < 1e-6:
                continue
            (outer if ring_area(raw) > 0 else holes).append((refs, pts, raw))
        outer.sort(key=lambda o: -abs(ring_area(o[2])))
        # d3 wants outlines clockwise and holes counterclockwise: walk every ring backwards.
        back = lambda refs: [~r for r in reversed(refs)]  # noqa: E731
        polys = [[back(o[0])] for o in outer]
        for h in holes:
            for k in range(len(outer) - 1, -1, -1):   # smallest outline that contains the hole
                if inside(h[2][0], outer[k][2]):
                    polys[k].append(back(h[0]))
                    break
        km2 = sum(sphere_km2(r) for r in rings_of[rid])
        label = reg.get("label") or label_point(dp(outer[0][1] + [outer[0][1][0]], 0.1)[:-1])
        regions.append({"id": rid, "n": reg["da"], "km2": round(abs(km2)), "l": label, "p": polys,
                        "tl": timeline(reg, all_months), **({} if reg["europe"] else {"x": 1})})

    borders, coast = [], []
    for i, (a, b) in enumerate(arc_sides):
        if len(arcs[i]) < 2:
            continue
        if a in order and b in order:
            borders.append([i, order[a], order[b]])
        elif "frame" not in (a, b):
            coast.append(i)
    data = {"source": "Drawn for this page from today's provinces in Natural Earth and the timelines in "
                      "scripts/napoleon_regions.py (approximate borders)",
            "license": "GPL-3.0", "months": all_months,
            "arcs": [[list(p) for p in densify(a)] for a in arcs],
            "regions": regions, "borders": borders, "coast": coast}
    return data, units, rings_of, arc_sides


def write(name, data):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  wrote {os.path.relpath(path, ROOT)} ({os.path.getsize(path) // 1024} KB)")


def main():
    data, units, rings_of, arc_sides = build()
    write("regions.json", data)
    write("basemap.json", basemap())
    loose = sum(1 for a, b in arc_sides if a is None or b is None)
    if OPEN:
        print(f"  warning: {len(OPEN)} open chains, the longest with {max(map(len, OPEN))} points")
    print(f"  {len(units)} provinces -> {len(data['regions'])} regions, {len(data['arcs'])} arcs "
          f"({len(data['borders'])} borders, {loose} coast), {len(data['months'])} months, "
          f"{data['months'][0]} to {data['months'][-1]}")


if __name__ == "__main__":
    main()
