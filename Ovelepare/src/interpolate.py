"""Make the outlines of all weights point compatible, for the variable font.

Outlines come out of boolean operations, so contour order, start points and segment counts differ from weight to
weight. match(masters) pairs the contours, aligns their features (corners and the joints between lines and arcs)
from each weight to the next, and redraws every weight on the same points. Each weight keeps its own shape; only
the way it is divided into points is shared.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import itertools
import math
from bisect import bisect_right

TOLERANCE = 0.06  # largest allowed distance from the original outline, in units (cap height 160)
SKIP = 0.9  # cost of leaving a feature unmatched


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def ev(s, t):
    while len(s) > 1:
        s = [lerp(p, q, t) for p, q in zip(s, s[1:])]
    return s[0]


def angle(a, b):
    """Signed turn from direction a to direction b, in degrees."""
    return math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))


def signed_area(contour):
    p = [ev(s, i / 6) for s in contour for i in range(6)]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def box(contour):
    x, y = zip(*(ev(s, i / 6) for s in contour for i in range(6)))
    return min(x), min(y), max(x), max(y)


class Path:
    """A closed contour addressed by arc length."""

    N = 12

    def __init__(self, contour):
        self.pts, self.dirs, self.pos = [], [], [0.0]  # flattened outline: each piece has a start and a direction pair
        self.nodes = []  # (position, point, direction in, direction out, curved in, curved out)
        segs = []
        for s in contour:
            n = 1 if len(s) == 2 else self.N
            p = [ev(s, i / n) for i in range(n + 1)]
            if sum(map(math.dist, p, p[1:])) > 0.02:
                segs.append((s, p))
        ends = []
        for s, p in segs:
            d = [self._tangent(s, i / (len(p) - 1), p) for i in range(len(p))]
            start = self.pos[-1]
            for i in range(len(p) - 1):
                self.pts.append((p[i], p[i + 1]))
                self.dirs.append((d[i], d[i + 1]))
                self.pos.append(self.pos[-1] + math.dist(p[i], p[i + 1]))
            length = self.pos[-1] - start
            ends.append((start, p[0], d[0], d[-1], angle(d[0], d[-1]) / length))
        self.length = self.pos[-1]
        for a, b in zip(ends[-1:] + ends[:-1], ends):
            bend, ka, kb = angle(a[3], b[2]), a[4], b[4]
            joint = abs(ka - kb) > max(0.12, 0.3 * max(abs(ka), abs(kb)))  # curvature in degrees per unit
            if abs(bend) > 5 or joint:
                self.nodes.append((b[0], b[1], a[3], b[2], abs(ka) > 0.12, abs(kb) > 0.12))
        if not self.nodes:  # a full circle: start at its topmost point
            i = min(range(len(self.pts)), key=lambda i: (round(self.pts[i][0][1], 1), abs(self.dirs[i][0][1])))
            self.nodes = [(self.pos[i], self.pts[i][0], self.dirs[i][0], self.dirs[i][0], True, True)]

    @staticmethod
    def _tangent(s, t, p):
        while len(s) > 2:
            s = [lerp(a, b, t) for a, b in zip(s, s[1:])]
        d = (s[1][0] - s[0][0], s[1][1] - s[0][1])
        n = math.hypot(*d)
        if n < 1e-6:
            d = (p[-1][0] - p[0][0], p[-1][1] - p[0][1])
            n = math.hypot(*d) or 1
        return d[0] / n, d[1] / n

    def at(self, s, before=False):
        """(point, direction) at arc length s; before: the direction arriving at a corner instead of leaving it."""
        s %= self.length
        if before and s < 1e-7:
            s = self.length
        i = min(bisect_right(self.pos, s) - 1, len(self.pts) - 1)
        if before and s - self.pos[i] < 1e-7 and i:
            i -= 1
        size = self.pos[i + 1] - self.pos[i]
        t = (s - self.pos[i]) / size if size else 0
        d = lerp(*self.dirs[i], t)
        n = math.hypot(*d) or 1
        return lerp(*self.pts[i], t), (d[0] / n, d[1] / n)


def pair_contours(masters):
    """Reorder and orient the contours of each master like those of the one before."""
    out = []
    for contours in masters:
        sign = 1 if signed_area(max(contours, key=lambda c: abs(signed_area(c)))) > 0 else -1
        if sign < 0:
            contours = [[s[::-1] for s in c[::-1]] for c in contours]
        info = [(box(c), signed_area(c) > 0) for c in contours]
        if out:
            cost = [[sum(map(abs, (x - y for x, y in zip(a[0], b[0])))) + 1e4 * (a[1] != b[1]) for b in info] for a in last]
            order = min(itertools.permutations(range(len(info))), key=lambda o: sum(cost[i][j] for i, j in enumerate(o)))
            contours, info = [contours[j] for j in order], [info[j] for j in order]
        out.append(contours)
        last = info
    return out


def node_cost(a, b):
    turn = lambda p, q: abs(angle(p, q)) / 40
    return math.dist(a[1], b[1]) / 9 + turn(a[2], b[2]) + turn(a[3], b[3]) + 0.4 * ((a[4] != b[4]) + (a[5] != b[5]))


def align(A, B):
    """Best order-preserving pairs (i, j) between two cyclic feature lists."""
    n, m = len(A), len(B)
    cost = [[node_cost(a, b) for b in B] for a in A]
    anchors = sorted((cost[i][j], i, j) for i in range(n) for j in range(m))[: max(4, n // 3)]
    best = None
    for c0, i0, j0 in anchors:
        rows = [cost[(i0 + i) % n] for i in range(1, n)]
        T = [[j * SKIP for j in range(m)]]
        for i in range(1, n):
            row, prev, r = [i * SKIP], T[-1], rows[i - 1]
            for j in range(1, m):
                row.append(min(prev[j - 1] + r[(j0 + j) % m], prev[j] + SKIP, row[-1] + SKIP))
            T.append(row)
        total = c0 + T[-1][-1]
        if best is None or total < best[0] - 1e-9:
            pairs, i, j = [], n - 1, m - 1
            while i and j:
                if abs(T[i][j] - T[i - 1][j - 1] - rows[i - 1][(j0 + j) % m]) < 1e-9:
                    pairs.append(((i0 + i) % n, (j0 + j) % m))
                    i, j = i - 1, j - 1
                elif abs(T[i][j] - T[i - 1][j] - SKIP) < 1e-9:
                    i -= 1
                else:
                    j -= 1
            best = total, [(i0, j0)] + pairs[::-1]
    return best[1]


def tracks(paths):
    """Positions of shared points: tracks[k][m] is where point k lies on master m, in cyclic order for every m."""
    T = [[node[0]] for node in paths[0].nodes]
    for m in range(1, len(paths)):
        prev, path = paths[m - 1], paths[m]
        real = {round(node[0], 6): node for node in prev.nodes}
        index = [k for k, t in enumerate(T) if round(t[-1], 6) in real]
        pairs = align([real[round(T[k][-1], 6)] for k in index], path.nodes)
        pairs = [(index[i], j) for i, j in pairs]
        out = []
        for (k0, j0), (k1, j1) in zip(pairs, pairs[1:] + pairs[:1]):
            K = (k1 - k0) % len(T) or len(T)
            J = (j1 - j0) % len(path.nodes) or len(path.nodes)
            start, end = [*T[k0], path.nodes[j0][0]], [*T[k1], path.nodes[j1][0]]
            lengths = [p.length for p in paths[: m + 1]]
            whole = len(pairs) == 1
            span = [(e - s) % L if not whole else L for s, e, L in zip(start, end, lengths)]
            inner = []
            for q in range(1, K):  # only on earlier weights: same share of the way on this one
                t = T[(k0 + q) % len(T)]
                f = ((t[-1] - start[m - 1]) % lengths[m - 1]) / (span[m - 1] or 1)
                inner.append((f, [*t, (start[m] + f * span[m]) % lengths[m]]))
            unwrap = lambda t: [s + (x - s) % L for x, s, L in zip(t, start, lengths)]
            old = [(0.0, start)] + [(f, unwrap(t)) for f, t in inner] + [(1.0, [s + d for s, d in zip(start, span)])]
            for q in range(1, J):  # new on this weight: the same share between its neighbours on the earlier ones
                s = path.nodes[(j0 + q) % len(path.nodes)][0]
                f = ((s - start[m]) % lengths[m]) / (span[m] or 1)
                i = max(i for i, (g, _) in enumerate(old) if g <= f)
                i = min(i, len(old) - 2)
                (f0, a), (f1, b) = old[i], old[i + 1]
                u = (f - f0) / (f1 - f0) if f1 > f0 else 0
                t = [(x + u * (y - x)) % L for x, y, L in zip(a[:m], b[:m], lengths)]
                inner.append((f, [*t, s]))
            inner.sort(key=lambda e: e[0])
            out.append(start)
            out += [t for _, t in inner]
        T = out
    return T


def quad(path, s0, s1):
    """Control point of the quadratic that leaves s0 and arrives at s1 with the outline's own tangents."""
    (p, u), (q, v) = path.at(s0), path.at(s1, before=True)
    d = u[0] * v[1] - u[1] * v[0]
    mid = lerp(p, q, 0.5)
    chord = math.dist(p, q)
    if abs(d) > 0.02 and chord > 1e-6:
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d
        c = (p[0] + t * u[0], p[1] + t * u[1])
        if t > 0 and (q[0] - c[0]) * v[0] + (q[1] - c[1]) * v[1] > 0 and math.dist(c, mid) < chord:
            return c
    return mid


def deviation(path, s0, size, k, straight=False):
    """Largest distance between the outline and k quadratics (or one line) drawn over it."""
    worst = 0
    for i in range(k):
        a, b = s0 + size * i / k, s0 + size * (i + 1) / k
        p, q = path.at(a)[0], path.at(b, before=True)[0]
        c = lerp(p, q, 0.5) if straight else quad(path, a, b)
        curve = [ev([p, c, q], j / 12) for j in range(13)]
        for j in range(1, 6):
            o = path.at(a + (b - a) * j / 6)[0]
            worst = max(worst, min(_distance(o, e, f) for e, f in zip(curve, curve[1:])))
    return worst


def _distance(p, a, b):
    d = (b[0] - a[0], b[1] - a[1])
    n = d[0] ** 2 + d[1] ** 2
    t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / n)) if n else 0
    return math.dist(p, (a[0] + t * d[0], a[1] + t * d[1]))


def redraw(paths):
    """The same contour on every master as ([points], [on-curve flags]); the flags are shared."""
    T = tracks(paths)
    out, flags = [[] for _ in paths], []
    for a, b in zip(T, T[1:] + T[:1]):
        spans = [((y - x) % p.length if len(T) > 1 else p.length) for x, y, p in zip(a, b, paths)]
        spans = [0 if p.length - d < 1e-6 and len(T) > 1 else d for d, p in zip(spans, paths)]
        if max(spans) < 1e-6:
            continue
        if all(deviation(p, s, d, 1, True) < TOLERANCE / 2 for p, s, d in zip(paths, a, spans) if d > 1e-6):
            flags.append(1)
            for o, p, s in zip(out, paths, a):
                o.append(p.at(s)[0])
            continue
        k = 1
        while k < 16 and any(deviation(p, s, d, k) > TOLERANCE for p, s, d in zip(paths, a, spans) if d > 1e-6):
            k += 1
        flags += [1, 0] * k
        for o, p, s, d in zip(out, paths, a, spans):
            for i in range(k):
                s0, s1 = s + d * i / k, s + d * (i + 1) / k
                o.append(p.at(s0)[0])
                o.append(quad(p, s0, s1) if d > 1e-6 else p.at(s0)[0])
    return out, flags


def match(masters):
    """masters: one list of contours per weight -> (contours per weight as point lists, on-curve flags per contour)."""
    masters = pair_contours(masters)
    shapes, flags = [[] for _ in masters], []
    for same in zip(*masters):
        points, f = redraw([Path(c) for c in same])
        flags.append(f)
        for shape, p in zip(shapes, points):
            shape.append(p)
    return shapes, flags
