"""Loop bodies as straight-line lists of rounded operations."""
from typing import List, Tuple

from .fp import Value, add, mul

Node = Tuple  # ("in",) for a store variable, or (op, a, b) with op in {"+", "*"}


class Program:
    """The body S.

    Nodes 0..r-1 are the store variables; every later node is RN(a + b) or
    RN(a * b) of two earlier nodes. outputs[i] is the node holding the new x_i.
    """

    def __init__(self, r: int):
        self.r = r
        self.nodes: List[Node] = [("in",)] * r
        self.outputs: List[int] = []

    def op(self, kind: str, a: int, b: int) -> int:
        """Append the node RN(a kind b) and return its index."""
        assert kind in ("+", "*") and a < len(self.nodes) and b < len(self.nodes)
        self.nodes.append((kind, a, b))
        return len(self.nodes) - 1

    def run(self, x: List[Value], p: int) -> List[Value]:
        """One execution of S: the store x goes to F(x)."""
        val = list(x)
        for kind, a, b in self.nodes[self.r:]:
            val.append((mul if kind == "*" else add)(val[a], val[b], p))
        return [val[o] for o in self.outputs]


def square(n: int) -> Program:
    """Rounded A := A * A.

    Entry (i, j) is store index i*n + j, and every sum is added left to right.
    """
    S = Program(n * n)
    for i in range(n):
        for j in range(n):
            total = None
            for k in range(n):
                term = S.op("*", i * n + k, k * n + j)
                total = term if total is None else S.op("+", total, term)
            S.outputs.append(total)
    return S
