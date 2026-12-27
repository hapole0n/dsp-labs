"""Convolution and autocorrelation."""

import numpy as np
import pytest

from dsplab.convolution import autocorrelation, convolve_direct, convolve_fft

RNG = np.random.default_rng(6)


@pytest.mark.parametrize(("n", "m"), [(1, 1), (5, 3), (21, 369), (100, 100)])
def test_both_ways_agree_with_numpy(n, m):
    x, h = RNG.normal(size=n), RNG.normal(size=m)
    assert np.abs(convolve_direct(x, h) - np.convolve(x, h)).max() < 1e-12
    assert np.abs(convolve_fft(x, h) - np.convolve(x, h)).max() < 1e-11


def test_known_small_example():
    assert convolve_direct([1, 2, 3], [1, 1]).tolist() == [1, 3, 5, 3]


def test_two_rectangles_give_a_trapezoid():
    y = convolve_direct(np.ones(4), np.ones(6))
    assert y.tolist() == [1, 2, 3, 4, 4, 4, 3, 2, 1]


def test_exponentials_follow_the_closed_formula():
    n = np.arange(50)
    y = convolve_direct(0.9**n, 0.76**n)[:50]
    assert np.abs(y - (0.9 ** (n + 1) - 0.76 ** (n + 1)) / (0.9 - 0.76)).max() < 1e-12


def test_autocorrelation_of_a_constant_is_a_triangle():
    lags, r = autocorrelation(np.full(40, 3.0))
    assert lags[0] == -39
    assert lags[-1] == 39
    assert np.abs(r - 9 * (40 - np.abs(lags))).max() < 1e-9
    assert np.abs(autocorrelation(np.full(40, 3.0), unbiased=True)[1] - 9).max() < 1e-9


def test_autocorrelation_finds_an_echo():
    x = RNG.normal(size=2000)
    echo = x + 0.8 * np.roll(x, 37)
    lags, r = autocorrelation(echo)
    beside = np.abs(lags) > 0
    assert abs(lags[beside][r[beside].argmax()]) == 37


def test_removing_the_mean():
    x = RNG.normal(size=100) + 50
    a = autocorrelation(x, remove_mean=True)[1]
    b = autocorrelation(x - x.mean())[1]
    assert np.abs(a - b).max() < 1e-9
    assert autocorrelation(x)[1].max() > 100 * a.max()
