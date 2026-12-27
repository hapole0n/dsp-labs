"""Folding and reconstruction."""

import numpy as np
import pytest

from dsplab import sampling as s
from dsplab.fourier import fft


@pytest.mark.parametrize(
    ("f", "seen"), [(0, 0), (1, 1), (4, 4), (6, -4), (9, -1), (10, 0), (11, 1), (19, -1), (-1, -1), (-9, 1)]
)
def test_alias(f, seen):
    assert s.alias(f, 10) == seen
    assert s.folded(f, 10) == abs(seen)


@pytest.mark.parametrize("f", [1.0, 3.5, 6.0, 9.0, 13.0, 27.5])
def test_the_samples_of_a_turning_pointer_are_those_of_its_alias(f):
    t = s.sample_times(10, 40)
    pointer, slow = np.exp(2j * np.pi * f * t), np.exp(2j * np.pi * s.alias(f, 10) * t)
    assert np.abs(pointer - slow).max() < 1e-12


@pytest.mark.parametrize("f", [1, 3, 7, 9, 12, 18])
def test_the_line_of_the_spectrum_is_at_the_alias(f):
    t = s.sample_times(10, 100)
    lines = np.abs(fft(np.exp(2j * np.pi * f * t)))
    assert np.fft.fftfreq(100, 0.1)[lines.argmax()] == pytest.approx(s.alias(f, 10), abs=1e-9)


def test_reconstruction_needs_enough_samples():
    n = 4000
    t = np.linspace(n / 2, n / 2 + 5, 300) / 10
    good = s.reconstruct(s.tone(4, s.sample_times(10, n), 0.4), 10, t)
    bad = s.reconstruct(s.tone(6, s.sample_times(10, n), 0.4), 10, t)
    assert np.abs(good - s.tone(4, t, 0.4)).max() < 1e-3
    assert np.abs(bad - s.tone(6, t, 0.4)).max() > 1
    assert np.abs(bad - s.tone(4, t, -0.4)).max() < 1e-3


def test_reconstruction_goes_through_the_samples():
    x = np.array([1.0, -2.0, 0.5, 4.0])
    assert np.abs(s.reconstruct(x, 8, s.sample_times(8, 4)) - x).max() < 1e-12
