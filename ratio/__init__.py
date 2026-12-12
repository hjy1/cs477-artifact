"""Inductive ratio invariants for rounded loops  x := x0; while (true) { S }.

The invariant is an integer matrix B meaning  x_i <= 2^B[i][j] * x_j  for all i, j.
"""
from .fp import Value, rn, log_ratio
from .program import Program, square
from .analysis import INF, phi, initial, iterates, kleene

__all__ = ["Value", "rn", "log_ratio", "Program", "square", "INF", "phi", "initial", "iterates", "kleene"]
