"""The abstract domain, the transfer function Phi, and Kleene iteration.

Rule numbers follow the report:
  (1) bounds read from B, and u <= 2^0 u
  (2) the same-shape rule: RN(a+b) <= 2^max(k,l) RN(c+d), RN(ab) <= 2^(k+l) RN(cd)
  (3) RN(a+b) <= 2^(max(k,l)+1) v  when a <= 2^k v and b <= 2^l v
  (4) u <= 2^k RN(c+d)  when u <= 2^k c
  (5) transitivity
"""
from typing import List, Optional, Tuple

from .fp import Value, log_ratio
from .program import Program

INF = float("inf")
Matrix = List[List[float]]


def phi(S: Program, B: Matrix, rule2: bool = True) -> Matrix:
    """Bounds that hold after one execution of S whenever B holds before it."""
    nodes, N = S.nodes, len(S.nodes)
    K = [[INF] * N for _ in range(N)]  # K[u][v] = k means u <= 2^k * v is proved
    for u in range(N):
        for v in range(N):
            U, V, best = nodes[u], nodes[v], INF
            if u == v:                                              # rule (1)
                best = 0
            elif u < S.r and v < S.r:                               # rule (1)
                best = B[u][v]
            if rule2 and U[0] == V[0] != "in":                      # rule (2)
                join = max if U[0] == "+" else (lambda s, t: s + t)
                (a, b), (c, d) = U[1:], V[1:]
                best = min(best, join(K[a][c], K[b][d]), join(K[a][d], K[b][c]))
            if U[0] == "+":                                         # rule (3)
                best = min(best, max(K[U[1]][v], K[U[2]][v]) + 1)
            if V[0] == "+":                                         # rule (4)
                best = min(best, K[u][V[1]], K[u][V[2]])
            K[u][v] = best
    out, r = S.outputs, S.r
    R = [[K[out[i]][out[j]] for j in range(r)] for i in range(r)]
    for k in range(r):                                              # rule (5)
        for i in range(r):
            for j in range(r):
                R[i][j] = min(R[i][j], R[i][k] + R[k][j])
    return R


def initial(x0: List[Value]) -> Matrix:
    """B0, the smallest abstract element that contains x0."""
    return [[log_ratio(a, b) for b in x0] for a in x0]


def iterates(S: Program, x0: List[Value], rule2: bool = True,
             budget: int = 1000) -> Tuple[List[Matrix], bool]:
    """The Kleene iterates B0, B1, ... of B <- max(B, Phi(B)).

    Returns the list of distinct iterates and whether the iteration stopped
    (False if some bound is infinite or the budget runs out).
    """
    seq = [initial(x0)]
    for _ in range(budget):
        B = seq[-1]
        P = phi(S, B, rule2)
        if any(v == INF for row in P for v in row):
            return seq, False
        new = [[max(b, c) for b, c in zip(rb, rc)] for rb, rc in zip(B, P)]
        if new == B:
            return seq, True
        seq.append(new)
    return seq, False


def kleene(S: Program, x0: List[Value], rule2: bool = True,
           budget: int = 1000) -> Tuple[Optional[Matrix], int]:
    """Least fixed point above B0: (B*, number of applications of Phi), or (None, steps)."""
    seq, stopped = iterates(S, x0, rule2, budget)
    steps = len(seq) if stopped else min(len(seq), budget)
    return (seq[-1] if stopped else None), steps
