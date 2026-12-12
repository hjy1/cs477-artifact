"""Experiments of the report.

  python3 experiments.py trace     # the Kleene iterates of the running example
  python3 experiments.py example   # the running example at p = 24 and p = 53
  python3 experiments.py ablation  # the analysis without the same-shape rule
  python3 experiments.py random    # 400 random positive matrices, n = 2..5
"""
import argparse
import math
import random
import time

from ratio import Program, initial, iterates, kleene, log_ratio, rn, square

A0 = [(1, -1), (1, -1), (1, -2), (3, -2)]  # [[1/2, 1/2], [1/4, 3/4]]
STEPS = 60
SHOWN = (10, 20, 30, 40, 60)                # steps printed in the table of concrete values


def log2(v) -> float:
    m, e = v
    return e + math.log2(m)


def example() -> None:
    """B0 and B* for the running example, and how many bounds a real run reaches."""
    for p in (24, 53):
        S, x0 = square(2), [rn(m, e, p) for m, e in A0]
        B, steps = kleene(S, x0)
        x, seen = x0, initial(x0)
        for step in range(1, STEPS + 1):
            x = S.run(x, p)
            if step in SHOWN:
                print(f"p={p} step {step:2d}: a11 = 2^{log2(x[0]):.2f}, a12 = 2^{log2(x[1]):.2f}")
            seen = [[max(seen[i][j], log_ratio(x[i], x[j])) for j in range(4)] for i in range(4)]
        reached = sum(seen[i][j] == B[i][j] for i in range(4) for j in range(4) if i != j)
        print(f"p={p}: B0   = {initial(x0)}")
        print(f"      B*   = {B}  ({steps} applications of phi)")
        print(f"      seen = {seen}")
        print(f"      {reached} of 12 off-diagonal bounds reached in the first {STEPS} steps")


def show(B) -> str:
    return "\n".join("    " + " ".join(f"{v:>4}" for v in row) for row in B)


def trace() -> None:
    """B0, B1, B2 = B* for the running example."""
    for p in (24, 53):
        seq, stopped = iterates(square(2), [rn(m, e, p) for m, e in A0])
        print(f"p={p}: {len(seq)} distinct iterates, stopped = {stopped}")
        for t, B in enumerate(seq):
            print(f"  B{t} =\n{show(B)}")


def doubling() -> Program:
    """x1 := RN(x1 + x1); x2 := RN(x2 + x2)."""
    S = Program(2)
    S.outputs = [S.op("+", 0, 0), S.op("+", 1, 1)]
    return S


def ablation() -> None:
    """The two failures of the analysis without the same-shape rule."""
    x0 = [rn(m, e, 24) for m, e in A0]
    B, steps = kleene(square(2), x0, rule2=False)
    print(f"running example, p=24, without rule (2): {B} after {steps} application(s) of phi")
    one = [rn(1, 0, 24), rn(1, 0, 24)]
    print(f"doubling loop, with rule (2):    {kleene(doubling(), one)}")
    seq, stopped = iterates(doubling(), one, rule2=False)
    print(f"doubling loop, without rule (2): stopped = {stopped} after {len(seq)} iterates;"
          f" first ones {seq[:4]}")


def random_matrices(seed: int = 0) -> None:
    """20 random matrices for each n and p, with and without rule (2)."""
    rng = random.Random(seed)
    for n in (2, 3, 4, 5):
        for p in (8, 11, 24, 53, 113):
            found, ablated, steps, times = 0, 0, [], []
            for _ in range(20):
                S = square(n)
                x0 = [rn(rng.randrange(1, 1 << 12), -rng.randrange(0, 20), p) for _ in range(n * n)]
                start = time.perf_counter()
                B, k = kleene(S, x0)
                times.append(time.perf_counter() - start)
                found += B is not None
                steps.append(k)
                ablated += kleene(S, x0, rule2=False, budget=200)[0] is not None
            print(f"n={n} p={p:3d}: invariant {found}/20, phi applied {min(steps)}-{max(steps)} times,"
                  f" median {sorted(times)[10]:.3f} s; without rule (2): {ablated}/20", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    tasks = {"trace": trace, "example": example, "ablation": ablation, "random": random_matrices}
    parser.add_argument("experiment", choices=list(tasks))
    tasks[parser.parse_args().experiment]()


if __name__ == "__main__":
    main()
