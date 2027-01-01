"""Smoothing filters against scipy and against what they promise."""

import numpy as np
import pytest
from scipy import signal

from dsplab import smoothing as s

RNG = np.random.default_rng(7)


@pytest.mark.parametrize("n", [5, 20, 40, 41])
def test_kernels_agree_with_scipy(n):
    triangle = signal.windows.triang(n)
    gauss = signal.windows.gaussian(n, (n - 1) / 2 / 2.5)
    assert np.abs(s.triangular(n) - triangle / triangle.sum()).max() < 1e-12
    assert np.abs(s.gaussian(n) - gauss / gauss.sum()).max() < 1e-12


@pytest.mark.parametrize(("n", "degree"), [(5, 2), (67, 2), (67, 3), (67, 5)])
def test_savitzky_golay_agrees_with_scipy(n, degree):
    assert np.abs(s.savitzky_golay(n, degree) - signal.savgol_coeffs(n, degree)).max() < 1e-10


def test_savitzky_golay_keeps_its_polynomials():
    x = np.linspace(-1, 1, 200)
    cubic = 2 * x**3 - x**2 + 0.5
    inner = slice(20, -20)
    kept = s.filter_centred(s.savitzky_golay(21, 3), cubic)
    lost = s.filter_centred(s.savitzky_golay(21, 1), cubic)
    assert np.abs(kept - cubic)[inner].max() < 1e-12
    assert np.abs(lost - cubic)[inner].max() > 1e-3


@pytest.mark.parametrize(("n", "degree"), [(6, 2), (5, 5)])
def test_savitzky_golay_refuses(n, degree):
    with pytest.raises(ValueError, match="odd"):
        s.savitzky_golay(n, degree)


def test_causal_filter_and_exponential_agree_with_scipy():
    x = RNG.normal(size=300)
    h = s.gaussian(20)
    assert np.abs(s.filter_causal(h, x) - signal.lfilter(h, 1, x)).max() < 1e-12
    assert np.abs(s.exponential(x, 0.1) - signal.lfilter([0.1], [1, -0.9], x)).max() < 1e-12


def test_noise_gain_is_what_noise_shows():
    x = RNG.normal(size=200_000)
    h = s.rectangular(16)
    assert abs(s.noise_gain(h) - 0.25) < 1e-12
    assert abs(s.filter_causal(h, x)[16:].std() - 0.25) < 0.005
    assert abs(s.exponential(x, 0.3).std() - s.exponential_noise_gain(0.3)) < 0.005


def test_noise_after_filtering_there_and_back():
    """The kernel counts twice: what stays is the noise gain of the kernel convolved with its mirror image."""
    h = s.gaussian(20)
    x = np.random.default_rng(5).normal(size=200_000)
    y = s.there_and_back(lambda v: s.filter_causal(h, v), x)
    assert abs(y[100:-100].std() - s.noise_gain(np.convolve(h, h[::-1]))) < 0.005


def test_centred_filter_does_not_move_a_peak_and_a_causal_one_does():
    x = np.exp(-0.5 * ((np.arange(200) - 90) / 6) ** 2)
    h = s.triangular(21)
    assert s.filter_centred(h, x).argmax() == 90
    assert s.filter_causal(h, x).argmax() == 100
    there = s.there_and_back(lambda y: s.filter_causal(h, y), x)
    assert there.argmax() == 90


def test_median_agrees_with_scipy_and_removes_a_spike():
    x = RNG.normal(size=100)
    assert np.abs(s.median(x, 7) - signal.medfilt(x, 7))[3:-3].max() == 0
    step = np.r_[np.zeros(20), np.ones(20)]
    spoiled = step.copy()
    spoiled[10] = 100
    assert np.array_equal(s.median(spoiled, 5), step)


@pytest.mark.parametrize("a", [0, -1, 1.5])
def test_exponential_refuses(a):
    with pytest.raises(ValueError, match="between"):
        s.exponential(np.ones(3), a)
