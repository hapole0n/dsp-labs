"""Test signals."""

import numpy as np

from dsplab import signals as s
from dsplab.fourier import spectrum


def test_trapezoid_is_the_sum_of_four_ramps():
    t = np.array([0, 10, 10.25, 11, 15, 21, 21.5, 22, 30])
    assert np.abs(s.trapezoid(t) - [0, 0, 0.25, 1, 1, 1, 0.5, 0, 0]).max() < 1e-12


def test_square_wave_spends_the_duty_cycle_on_top():
    n = np.arange(500)
    for duty in (0.2, 0.5, 0.7):
        x = s.square(5 * n / 500, duty)
        assert np.sum(x == 1) == round(500 * duty)
        assert set(x) == {-1.0, 1.0}


def test_harmonics_of_a_square_wave():
    """Closed formula for a sampled square wave of 50 samples per period: 2 / (50 sin(pi k / 50)) at odd k, else 0."""
    lines = spectrum(s.square(10 * np.arange(500) / 500))
    for k in range(1, 25):
        expected = 2 / (50 * np.sin(np.pi * k / 50)) if k % 2 else 0
        assert abs(lines[10 * k] - expected) < 1e-12


def test_triangle_and_sawtooth():
    u = np.array([0, 0.25, 0.5, 0.75])
    assert np.abs(s.triangle(u) - [-1, 0, 1, 0]).max() < 1e-12
    assert np.abs(s.triangle(u, 1) - [-1, -0.5, 0, 0.5]).max() < 1e-12
    assert np.abs(s.triangle(u + 3) - s.triangle(u)).max() < 1e-12


def test_noise_is_repeatable():
    assert np.array_equal(s.noise(10, 1), s.noise(10, 1))
    assert not np.array_equal(s.noise(10, 1), s.noise(10, 2))
    uniform = s.noise(10_000, 1, "uniform")
    assert uniform.min() >= 0
    assert abs(uniform.mean() - 0.5) < 0.02
