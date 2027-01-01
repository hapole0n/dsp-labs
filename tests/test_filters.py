"""Windows and FIR filters against scipy, and the property that proves the equiripple filter to be the best one."""

import numpy as np
import pytest
from scipy import signal

from dsplab import fir
from dsplab.windows import NAMES, response, shape, window


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("n", [1, 2, 37, 50])
def test_windows_agree_with_scipy(name, n):
    reference = signal.get_window("boxcar" if name == "rectangular" else name, n, fftbins=False)
    assert np.abs(window(name, n) - reference).max() < 1e-12


def test_unknown_window():
    with pytest.raises(ValueError, match="choose from"):
        window("kaiser", 5)


@pytest.mark.parametrize("n", [50, 100, 200])
def test_main_lobe_of_the_rectangle(n):
    found = shape(window("rectangular", n))
    assert abs(found["width_zeros"] - 4 / n) < 2e-5  # first zeros at 2/n on both sides
    assert abs(found["width_3db"] - 1.772 / n) < 1e-5
    assert abs(found["side_lobe_db"] + 13.26) < 0.02


@pytest.mark.parametrize(("name", "level"), [("hann", -31.47), ("hamming", -42.7), ("blackman", -58.1)])
def test_side_lobes_of_the_others(name, level):
    assert abs(shape(window(name, 200))["side_lobe_db"] - level) < 0.1


@pytest.mark.parametrize("name", NAMES)
def test_filters_agree_with_firwin(name):
    w = "boxcar" if name == "rectangular" else name
    pairs = [
        (fir.lowpass(120, 0.36, name), signal.firwin(121, 0.36, window=w)),
        (fir.highpass(36, 0.52, name), signal.firwin(37, 0.52, window=w, pass_zero=False)),
        (fir.bandpass(37, 0.36, 0.44, name), signal.firwin(38, [0.36, 0.44], window=w, pass_zero=False)),
        (fir.bandstop(76, 0.36, 0.44, name), signal.firwin(77, [0.36, 0.44], window=w)),
    ]
    for ours, reference in pairs:
        assert np.abs(ours - reference).max() < 1e-12


def test_odd_orders_are_refused_where_they_cannot_work():
    with pytest.raises(ValueError, match="odd"):
        fir.highpass(37, 0.5)
    with pytest.raises(ValueError, match="even"):
        fir.remez(31, [0, 0.4, 0.5, 1], [1, 1, 0, 0])


def test_response_agrees_with_freqz():
    h = fir.lowpass(30, 0.4)
    f = np.linspace(0, 1, 50)
    assert np.abs(response(h, f) - signal.freqz(h, 1, np.pi * f)[1]).max() < 1e-12


def ripples(h, edges, gains, points=4000):
    """Error of the amplitude on a fine grid of each band."""
    out = []
    for i in range(0, len(edges), 2):
        f = np.linspace(edges[i], edges[i + 1], points)
        amplitude = (response(h, f) * np.exp(1j * np.pi * f * (len(h) - 1) / 2)).real
        out.append(amplitude - np.interp(f, edges[i : i + 2], gains[i : i + 2]))
    return out


@pytest.mark.parametrize(
    ("order", "edges", "gains"),
    [
        (30, [0, 0.36, 0.44, 1], [1, 1, 0, 0]),
        (60, [0, 0.36, 0.44, 1], [1, 1, 0, 0]),
        (60, [0, 0.3, 0.36, 0.44, 0.5, 1], [0, 0, 1, 1, 0, 0]),
        (40, [0, 0.36, 0.44, 1], [0, 1, 1, 0]),
    ],
)
def test_equiripple_filter_is_the_best_one(order, edges, gains):
    """Theorem of Chebyshev: a filter is the best one when its largest error returns order/2 + 2 times, up and down."""
    h, largest = fir.remez(order, edges, gains, density=64)
    assert np.abs(h - h[::-1]).max() < 1e-12
    signs = []
    for error in ripples(h, edges, gains):
        assert np.abs(error).max() < 1.01 * largest
        signs += [np.sign(e) for e in error if abs(e) > 0.99 * largest]
    changes = np.sum(np.diff(signs) != 0)
    assert changes + 1 >= order // 2 + 2


@pytest.mark.parametrize(("density", "limit"), [(16, 1.05), (64, 1.01)])  # 16 is the default
def test_extreme_filter_is_still_exact_inside_its_bands(density, limit):
    """The gain between the bands is 95 million here. With a barycentric quotient the bands were wrong by 2700."""
    edges, gains = [0, 0.36, 0.52, 1], [0, 1, 1, 0]
    h, largest = fir.remez(200, edges, gains, density=density)
    assert abs(largest - 0.00238) < 0.00001
    assert max(np.abs(e).max() for e in ripples(h, edges, gains)) < limit * largest
    assert abs(response(h, 0.44))[0] > 9e7


def test_largest_gain_has_all_its_digits():
    """The same extreme points give 94750570.9688 at 1100 Hz when everything is computed with 70 digits.

    With the quotient it was 94746293 or 94752099, which of them depended on the processor.
    """
    h, _ = fir.remez(200, [0, 0.36, 0.52, 1], [0, 1, 1, 0])
    assert abs(abs(response(h, 0.44))[0] / 94750570.9688 - 1) < 1e-9


def test_equiripple_agrees_with_scipy():
    h, _ = fir.remez(60, [0, 0.36, 0.44, 1], [1, 1, 0, 0])
    reference = signal.remez(61, [0, 0.36, 0.44, 1], [1, 0], fs=2, grid_density=16)
    assert np.abs(h - reference).max() < 1e-4
    assert np.abs(reference).max() > 0.3


def test_longer_filter_has_a_narrower_transition():
    widths = [fir.transition(fir.lowpass(n, 0.36)) for n in (36, 120, 200)]
    assert widths[0] > 3 * widths[1] > 4.5 * widths[2]
