"""Test signals. Time is given in seconds, phase in radians, nothing here draws or prints."""

from __future__ import annotations

import numpy as np

Array = np.ndarray


def ramp(t: Array, start: float = 0.0) -> Array:
    """(t - start) for t > start, otherwise 0: the block from which lab 3 builds its signals."""
    return np.maximum(np.asarray(t, float) - start, 0.0)


def trapezoid(t: Array, a: float = 10.0, b: float = 11.0, c: float = 21.0, d: float = 22.0) -> Array:
    """0 until a, a straight line up to 1 at b, flat until c, down to 0 at d."""
    return ramp(t, a) / (b - a) - ramp(t, b) / (b - a) - ramp(t, c) / (d - c) + ramp(t, d) / (d - c)


def _turns(x: Array) -> Array:
    """Fraction of the period. Values within rounding of a whole period count as its beginning."""
    x = np.asarray(x, float)
    return np.clip(x - np.floor(x + 1e-9), 0.0, None)


def square(turns: Array, duty: float = 0.5) -> Array:
    """+1 for the first part of every period, -1 for the rest. turns = frequency * time."""
    return np.where(_turns(turns) < duty - 1e-9, 1.0, -1.0)


def triangle(turns: Array, width: float = 0.5) -> Array:
    """From -1 up to +1 at width, back to -1 at the end of the period. width = 1 is a sawtooth."""
    u = _turns(turns)
    up = 2 * u / width - 1
    return up if width >= 1 else np.where(u < width, up, 1 - 2 * (u - width) / (1 - width))


def gaussian_pulse(n: Array, centre: float, sigma: float, height: float = 1.0) -> Array:
    return height * np.exp(-0.5 * ((np.asarray(n, float) - centre) / sigma) ** 2)


def noise(n: int, seed: int, kind: str = "gaussian") -> Array:
    """Independent samples: gaussian (mean 0, deviation 1) or uniform between 0 and 1."""
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n) if kind == "gaussian" else rng.random(n)


def pulses(n: int = 3600, period: int = 300) -> Array:
    """A clean pulse train with narrow peaks and a slow swing after each one.

    It replaces the recorded signal of lab 5, which belongs to the course and is not in this repository.
    """
    t = np.arange(n)
    out = 60 * np.sin(2 * np.pi * t / n)
    for c in range(period // 2, n, period):
        out += gaussian_pulse(t, c, 9, 1500) - gaussian_pulse(t, c + 40, 18, 450)
    return out
