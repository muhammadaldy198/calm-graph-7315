"""Exact minimum vertex cover for batches of small graphs (N <= 40).

cover = N - alpha(G). alpha(G) comes from exact reductions (degree 0/1 vertices and
degree-2 vertices inside a triangle), a component split, Konig's theorem on bipartite
components, and a bitset branch-and-bound (max clique of the complement with a greedy
colour-class bound, where colour classes are cliques of G) on whatever is left.
"""
import os
import sys
from functools import reduce as fold
from operator import or_

sys.setrecursionlimit(10000)
IN_DIR = os.environ.get('MVC_INPUT_DIR', '/input')
OUT_DIR = os.environ.get('MVC_OUTPUT_DIR', '/output')
W = 40  # row width of the bit matrix; vertices are 0..39
SMALL = 10000  # input bytes below which the token parse beats building the edge table (measured)


def edge_table():
    """Map each possible edge line b'u v' to the two bits (u,v),(v,u) of a 40x40 bit matrix."""
    head = [b'%d ' % i for i in range(W)]; tail = [b'%d' % i for i in range(W)]; table = {}
    for u in range(W):
        hu = head[u]; r = W * u
        for v in range(u):
            x = (1 << (r + v)) | (1 << (W * v + u))
            table[hu + tail[v]] = x; table[head[v] + tail[u]] = x
    return table


def parse_small(data):
    """Token parse for small batches, where building the edge table would cost more than it saves."""
    t = list(map(int, data.split())); i = 1
    for _ in range(t[0]):
        n, m = t[i], t[i + 1]; i += 2; adj = [0] * n
        for j in range(i, i + 2 * m, 2):
            u = t[j]; v = t[j + 1]; adj[u] |= 1 << v; adj[v] |= 1 << u
        i += 2 * m
        yield n, adj


def parse(data):
    """Yield (n, adjacency bitmasks). Repeated edges fold away because bits are OR-ed."""
    lines = data.split(b'\n'); get = edge_table().__getitem__; row = (1 << W) - 1; i = 1
    for _ in range(int(lines[0])):
        n, m = map(int, lines[i].split()); i += 1
        try:
            M = fold(or_, map(get, lines[i:i + m]), 0)
        except KeyError:  # line not in canonical "u v" form: parse it the slow way
            M = 0
            for ln in lines[i:i + m]:
                u, v = map(int, ln.split()); M |= (1 << (W * u + v)) | (1 << (W * v + u))
        i += m
        yield n, [(M >> (W * u)) & row for u in range(n)]


def reduce_graph(adj, P):
    """Take vertices that lie in some maximum independent set: degree 0/1, degree 2 in a triangle."""
    taken = 0; changed = True
    while changed:
        changed = False; Q = P
        while Q:
            b = Q & -Q; Q ^= b
            if not P & b: continue
            N = adj[b.bit_length() - 1] & P
            if N & (N - 1) == 0 or (N.bit_count() == 2 and adj[(N & -N).bit_length() - 1] & N):
                P &= ~(N | b); taken += 1; changed = True
    return taken, P


def components(adj, P):
    while P:
        C = F = P & -P
        while F:
            N = 0
            while F: b = F & -F; F ^= b; N |= adj[b.bit_length() - 1]
            F = N & P & ~C; C |= F
        P &= ~C
        yield C


def bipartite_alpha(adj, C):
    """alpha of connected G[C] = |C| - maximum matching if G[C] is bipartite, else -1."""
    F = C & -C; seen = F; side = [F, 0]; p = 0
    while F:
        N = 0
        while F: b = F & -F; F ^= b; N |= adj[b.bit_length() - 1]
        N &= C
        if N & side[p]: return -1  # edge inside one BFS parity class: odd cycle
        F = N & ~seen; seen |= F; p ^= 1; side[p] |= F
    mate = {}; vis = 0
    def augment(u):
        nonlocal vis
        Q = adj[u] & C & ~vis
        while Q:
            b = Q & -Q; vis |= b; w = mate.get(b)
            if w is None or augment(w): mate[b] = u; return True
            Q &= ~vis
        return False
    A = side[0] if side[0].bit_count() <= side[1].bit_count() else side[1]; matched = 0
    while A:
        b = A & -A; A ^= b; vis = 0
        if augment(b.bit_length() - 1): matched += 1
    return C.bit_count() - matched


def search_alpha(adj, C):
    """Maximum independent set of G[C] by colour-bounded branch and bound (BBMC style)."""
    # lists shifted by one so that b.bit_length() indexes them directly (no "- 1" per vertex)
    adj = [0] + adj; non = [0] + [C & ~a & ~(1 << v) for v, a in enumerate(adj[1:])]
    bit = [0] + [1 << v for v in range(len(non) - 1)]; best = 0
    def expand(P, size, adj=adj, non=non, bit=bit):  # defaults: fast locals instead of closure cells
        nonlocal best
        kmin = best - size; U = P; k = 0
        while U and k < kmin:  # classes that can never beat best: colour without bookkeeping
            k += 1; Q = U
            while Q: b = Q & -Q; U ^= b; Q &= adj[b.bit_length()]
        if not U: return
        vs = []; cs = []
        while U:
            k += 1; Q = U
            while Q: b = Q & -Q; v = b.bit_length(); U ^= b; Q &= adj[v]; vs.append(v); cs.append(k)
        for i in range(len(vs) - 1, -1, -1):
            if size + cs[i] <= best: return
            v = vs[i]; NP = P & non[v]
            if NP: expand(NP, size + 1)
            elif size >= best: best = size + 1
            P ^= bit[v]
    expand(C, 0)
    return best


def solve_all(data):
    out = []
    for n, adj in (parse(data) if len(data) > SMALL else parse_small(data)):
        alpha, P = reduce_graph(adj, (1 << n) - 1)
        for C in components(adj, P):
            a = bipartite_alpha(adj, C)
            alpha += a if a >= 0 else search_alpha(adj, C)
        out.append(n - alpha)
    return '\n'.join(map(str, out)) + '\n'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name in sorted(os.listdir(IN_DIR)):
        if not name.endswith('.in'): continue
        with open(os.path.join(IN_DIR, name), 'rb') as f: data = f.read()
        with open(os.path.join(OUT_DIR, name[:-3] + '.out'), 'w') as f: f.write(solve_all(data))


if __name__ == '__main__':
    main()
