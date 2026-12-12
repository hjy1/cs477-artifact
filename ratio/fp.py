"""Floating-point values with unbounded exponents.

A value is a pair (m, e) meaning m * 2^e, with a positive p-bit mantissa m.
Rounding uses integer operations only, so results do not depend on the machine.
"""
from typing import Tuple

Value = Tuple[int, int]


def rn(m: int, e: int, p: int) -> Value:
    """Round m * 2^e to p bits, to nearest, ties to even."""
    k = m.bit_length() - p
    if k <= 0:
        return (m << -k, e + k)
    q, r, half = m >> k, m & ((1 << k) - 1), 1 << (k - 1)
    q += r > half or (r == half and q & 1)
    return (q >> 1, e + k + 1) if q >> p else (q, e + k)


def add(x: Value, y: Value, p: int) -> Value:
    """RN(x + y)."""
    (mx, ex), (my, ey) = x, y
    e = min(ex, ey)
    return rn((mx << (ex - e)) + (my << (ey - e)), e, p)


def mul(x: Value, y: Value, p: int) -> Value:
    """RN(x * y)."""
    (mx, ex), (my, ey) = x, y
    return rn(mx * my, ex + ey, p)


def log_ratio(x: Value, y: Value) -> int:
    """The least k with x <= 2^k * y, for p-bit values x and y."""
    (mx, ex), (my, ey) = x, y
    return ex - ey + (mx > my)
