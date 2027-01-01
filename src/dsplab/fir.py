"""FIR filters: windowed sinc, and the best filter in the sense of the largest error (Parks-McClellan)."""

from __future__ import annotations

from itertools import pairwise

import numpy as np

from .windows import response, window

Array = np.ndarray


def windowed(order: int, passbands: list[tuple[float, float]], name: str = "hamming") -> Array:
    """order + 1 coefficients: the ideal filter for the passbands, cut off and multiplied by a window.

    Frequencies: 1 is half of the sampling frequency. The gain is set to exactly 1 at one point, as fir1 in MATLAB does:
    at 0 or at 1 when the first passband touches it, otherwise in the middle of the first passband.
    """
    lowest, highest = passbands[0]
    if order % 2 and passbands[-1][1] == 1:
        raise ValueError("an odd order has no gain at half of the sampling frequency, take an even one")
    k = np.arange(order + 1) - order / 2
    h = sum(hi * np.sinc(hi * k) - lo * np.sinc(lo * k) for lo, hi in passbands) * window(name, order + 1)
    at = 0.0 if lowest == 0 else 1.0 if highest == 1 else (lowest + highest) / 2
    return h / np.sum(h * np.cos(np.pi * k * at))


def lowpass(order: int, cut: float, name: str = "hamming") -> Array:
    return windowed(order, [(0, cut)], name)


def highpass(order: int, cut: float, name: str = "hamming") -> Array:
    return windowed(order, [(cut, 1)], name)


def bandpass(order: int, low: float, high: float, name: str = "hamming") -> Array:
    return windowed(order, [(low, high)], name)


def bandstop(order: int, low: float, high: float, name: str = "hamming") -> Array:
    return windowed(order, [(0, low), (high, 1)], name)


def transition(h: Array, points: int = 20_001) -> float:
    """Width of the part of a lowpass where the gain falls from 0.9 to 0.1."""
    f = np.linspace(0, 1, points)
    mag = np.abs(response(h, f))
    return float(f[np.argmax(mag < 0.1)] - f[np.argmax(mag < 0.9)])


def _product(factors: Array) -> tuple[Array, Array]:
    """Sign and logarithm of the product of each row, because a hundred factors leave the range of a float."""
    return np.prod(np.sign(factors), axis=1), np.sum(np.log(np.abs(factors)), axis=1)


def _interpolate(x: Array, nodes: Array, values: Array, products: tuple[Array, Array]) -> Array:
    """The polynomial through (nodes, values), a sum of Lagrange polynomials (modified form, Higham 2004).

    The usual barycentric quotient is shorter, but far from the nodes it loses digits. In the gap of the most extreme
    filter the gain was then wrong by 1%, and through the common coefficients the bands were wrong by 2700.
    products: for each node the product of 2 * (node - other node), as _product gives it.
    """
    d = 2 * (x[:, None] - nodes)
    row, col = np.nonzero(np.abs(d) < 2e-15)
    d[row, col] = 1.0
    (sign, size), (sign_of_node, size_of_node) = _product(d), products
    out = (sign[:, None] * sign_of_node / d * np.exp(size[:, None] - size_of_node)) @ values
    out[row] = values[col]
    return out


def remez(order: int, edges: Array, gains: Array, density: int = 16, rounds: int = 60) -> tuple[Array, float]:
    """Smallest possible largest error inside the bands, for an even order.

    edges: pairs of frequencies, one pair for a band. gains: the wanted gain at each edge, a straight line in between.
    Between two bands the method knows nothing: there the filter may do anything. In the report of 2024 it did.
    Returns the coefficients and the largest error inside the bands.
    """
    if order % 2:
        raise ValueError("only even orders")
    half = order // 2
    step = 1 / (density * (half + 1))
    grid, want, first = [], [], [0]
    for i in range(0, len(edges), 2):
        lo, hi = edges[i], edges[i + 1]
        f = np.linspace(lo, hi, max(2, round((hi - lo) / step) + 1))
        grid.append(f)
        want.append(np.interp(f, [lo, hi], [gains[i], gains[i + 1]]))
        first.append(first[-1] + len(f))
    f, d = np.concatenate(grid), np.concatenate(want)
    x = np.cos(np.pi * f)
    pick = np.round(np.linspace(0, len(f) - 1, half + 2)).astype(int)
    for _ in range(rounds):
        nodes = x[pick]
        between = 2 * (nodes[:, None] - nodes)
        np.fill_diagonal(between, 1)
        products = _product(between)
        w = products[0] * np.exp(products[1].min() - products[1])
        sign = (-1.0) ** np.arange(half + 2)
        delta = (w @ d[pick]) / (w @ sign)
        level = d[pick] - sign * delta
        error = d - _interpolate(x, nodes, level, products)
        chosen = _alternation(error, first, half + 2)
        largest = np.abs(error).max()
        if largest - abs(delta) < 1e-6 * abs(delta) or np.array_equal(chosen, pick):
            break
        pick = chosen
    angles = np.arange(order + 1) * 2 / (order + 1)
    gain = _interpolate(np.cos(np.pi * angles), nodes, level, products)
    k = np.arange(order + 1) - half
    return np.cos(np.pi * np.outer(k, angles)) @ gain / (order + 1), float(largest)


def _alternation(error: Array, first: list[int], count: int) -> Array:
    """count points where the error is largest and changes its sign from one to the next."""
    peaks = []
    for a, b in pairwise(first):
        same_sign = np.split(np.arange(a, b), np.nonzero(np.diff(np.sign(error[a:b])))[0] + 1)
        peaks += [int(run[np.argmax(np.abs(error[run]))]) for run in same_sign]
    best: list[int] = []
    for p in peaks:
        if best and np.sign(error[p]) == np.sign(error[best[-1]]):
            if abs(error[p]) > abs(error[best[-1]]):
                best[-1] = p
        else:
            best.append(p)
    while len(best) > count:
        if len(best) - count == 1:
            best.pop(0 if abs(error[best[0]]) < abs(error[best[-1]]) else -1)
        else:
            i = int(np.argmin(np.abs(error[best])))
            if 0 < i < len(best) - 1:
                keep = i - 1 if abs(error[best[i - 1]]) > abs(error[best[i + 1]]) else i + 1
                drop = {i, i - 1, i + 1} - {keep}
                best = [p for j, p in enumerate(best) if j not in drop]
            else:
                best.pop(i)
    if len(best) < count:
        raise RuntimeError("the exchange lost its alternation, choose a lower order")
    return np.array(best)
