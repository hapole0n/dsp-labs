"""Transforms against closed formulas and against numpy."""

import numpy as np
import pytest

from dsplab.fourier import bit_reversed, dft, fft, fft_radix2, ifft, keep_low, multiplications, spectrum

RNG = np.random.default_rng(5)


def close(a, b, limit=1e-10):
    """The largest difference, with a fixed limit: the tested values are of the order of 1."""
    assert np.abs(np.asarray(a) - np.asarray(b)).max() < limit


@pytest.mark.parametrize("n", [1, 2, 8, 64, 256])
def test_radix2_agrees_with_the_definition(n):
    x = RNG.normal(size=n) + 1j * RNG.normal(size=n)
    close(fft_radix2(x), dft(x))


@pytest.mark.parametrize("n", [3, 12, 100, 257, 500, 1000])
def test_any_length_agrees_with_numpy(n):
    x = RNG.normal(size=n) + 1j * RNG.normal(size=n)
    close(fft(x), np.fft.fft(x))
    close(dft(x), np.fft.fft(x))
    close(ifft(x), np.fft.ifft(x))


def test_there_and_back():
    x = RNG.normal(size=300)
    close(ifft(fft(x)), x)


def test_one_exponential_is_one_line():
    n = np.arange(48)
    lines = dft(np.exp(2j * np.pi * 5 * n / 48))
    expected = np.zeros(48)
    expected[5] = 48
    close(lines, expected)


def test_energy_is_the_same_on_both_sides():
    x = RNG.normal(size=360)
    assert abs(np.sum(np.abs(fft(x)) ** 2) / 360 - np.sum(x**2)) < 1e-9


def test_shift_turns_the_phase():
    x = RNG.normal(size=128)
    k = np.arange(128)
    close(fft(np.roll(x, 3)), fft(x) * np.exp(-2j * np.pi * 3 * k / 128))


def test_order_of_the_input():
    assert bit_reversed(8).tolist() == [0, 4, 2, 6, 1, 5, 3, 7]


@pytest.mark.parametrize("n", [0, 3, 12, 100])
def test_radix2_refuses_other_lengths(n):
    with pytest.raises(ValueError, match="power of two"):
        fft_radix2(np.ones(n))


def test_sine_of_amplitude_one_has_two_lines_of_a_half():
    lines = spectrum(np.sin(2 * np.pi * 7 * np.arange(200) / 200))
    assert abs(lines[7] - 0.5) < 1e-12
    assert abs(lines[193] - 0.5) < 1e-12
    assert np.delete(lines, [7, 193]).max() < 1e-12


def test_keep_low_leaves_what_is_below():
    n = np.arange(100)
    slow, fast = 3 + np.cos(2 * np.pi * 4 * n / 100), np.sin(2 * np.pi * 5 * n / 100)
    close(keep_low(slow + fast, 5), slow)
    close(keep_low(slow + fast, 6), slow + fast)


def test_number_of_multiplications():
    assert multiplications(8) == (64, 12)
    assert multiplications(1024) == (1048576, 5120)
