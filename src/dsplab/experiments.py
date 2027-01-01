"""The experiments for the 39 statements in claims.json, with the numbers that the reports used.

Each function returns plain numbers, the texts are in claims.json too. Everything is computed, nothing was measured on
hardware. The random signals have a fixed seed.
"""

from __future__ import annotations

import numpy as np

from . import fir, sampling, signals, smoothing, windows
from .convolution import autocorrelation, convolve_direct
from .fourier import keep_low, spectrum

Array = np.ndarray
Numbers = dict[str, float]


def tidy(value: float) -> float:
    """Four significant digits, and 0 for what is only rounding error.

    The digits behind them depend on the processor and stay out of results.json.
    """
    value = float(value)
    return 0.0 if abs(value) < 1e-12 else float(f"{value:.4g}")


def _tidied(numbers: dict) -> Numbers:
    return {k: v if isinstance(v, bool | int) else tidy(v) for k, v in numbers.items()}


def _beside(r: Array) -> Array:
    """Values of an autocorrelation at the shifts 1, 2, ... divided by the peak."""
    middle = len(r) // 2
    return r[middle + 1 :] / r[middle]


# lab 3 --------------------------------------------------------------------------------------------------------------


def shift_keeps_shape() -> Numbers:
    dt = 0.01
    t = np.arange(-5, 40, dt)
    moved_by_formula = signals.trapezoid(t - 10, 0, 1, 11, 12)
    moved_by_samples = np.roll(signals.trapezoid(t, 0, 1, 11, 12), round(10 / dt))
    return _tidied({"difference": np.abs(moved_by_formula - moved_by_samples).max()})


def slopes() -> Numbers:
    k2, k3 = -signals.ramp(np.array([5.0]), 2), -signals.ramp(np.array([5.0]), 4)
    t = np.array([0.5, 1.5, 2.5, 3.5, 5.0, 9.0])
    k = signals.ramp(t) - signals.ramp(t, 2) - signals.ramp(t, 4)
    rise = np.diff(k)[::2] / np.diff(t)[::2]
    return _tidied({"k2_at_5": k2[0], "k3_at_5": k3[0], "slope_1": rise[0], "slope_2": rise[1], "slope_3": rise[2]})


def pulse_position() -> Numbers:
    """rectpuls(t, 10) of the report: 10 is the width, the pulse stays around 0."""
    t = np.arange(-40, 40, 0.01)
    on = t[signals.ramp(t, -5) - signals.ramp(t, -5 + 1e-9) - signals.ramp(t, 5) + signals.ramp(t, 5 + 1e-9) > 0.5e-9]
    return _tidied({"from": round(on[0]), "to": round(on[-1])})


def derivative() -> Numbers:
    dt = 0.001
    t = np.arange(5, 25, dt)
    k = signals.trapezoid(t)
    d = np.diff(k) / dt
    middle = t[:-1] + dt / 2
    return _tidied(
        {
            "largest_step": np.abs(np.diff(k)).max(),
            "derivative_max": d.max(),
            "derivative_min": d.min(),
            "rises_from": round(middle[d > 0.5][0]),
            "rises_to": round(middle[d > 0.5][-1]),
            "falls_from": round(middle[d < -0.5][0]),
            "falls_to": round(middle[d < -0.5][-1]),
        }
    )


def energy_and_power() -> Numbers:
    dt = 0.0005
    t = np.arange(-15, 30, dt) + dt / 2
    k2 = signals.trapezoid(t) ** 2
    energy = k2.sum() * dt
    inside = k2[t < 15].sum() * dt
    return _tidied(
        {
            "energy": energy,
            "power_2024": inside / 30,
            "power_whole_signal": energy / 30,
            "energy_left_out_percent": 100 * (1 - inside / energy),
        }
    )


# lab 4 --------------------------------------------------------------------------------------------------------------


def constant_or_noise() -> Numbers:
    n = 567
    noisy = 10 + 0.056 * signals.noise(n, 1)
    r_noisy = autocorrelation(noisy)[1]
    r_constant = autocorrelation(np.full(n, 10.0))[1]
    r_noise = autocorrelation(signals.noise(n, 1))[1]
    return _tidied(
        {
            "samples": n,
            "difference_to_constant_percent": 100 * np.abs(r_noisy - r_constant).max() / r_constant.max(),
            "constant_at_shift_1": _beside(r_constant)[0],
            "noise_beside_peak_percent": 100 * np.abs(_beside(r_noise)).max(),
        }
    )


def histogram_of_constant() -> Numbers:
    x = 10 + 0.056 * signals.noise(567, 1)
    within = np.mean(np.abs(x - x.mean()) < x.std())
    return _tidied({"mean": x.mean(), "deviation": x.std(), "within_one_deviation_percent": 100 * within})


def triangle_autocorrelation() -> Numbers:
    up = np.arange(25) / 24
    x = 10 * np.concatenate([up, up[::-1]])
    beside = _beside(autocorrelation(x)[1])
    return _tidied({"at_shift_1": beside[0], "at_shift_5": beside[4], "at_shift_25": beside[24]})


def histogram_of_triangle() -> Numbers:
    up = np.arange(25) / 24
    x = 10 * np.concatenate([up, up[::-1]])
    times = np.unique(np.round(x, 9), return_counts=True)[1]
    middle = int(np.sum((x >= 2.5) & (x <= 7.5)))
    return {"samples": len(x), "fewest": int(times.min()), "most": int(times.max()), "in_the_middle_half": middle}


def gaussian_pulse() -> Numbers:
    sigma = 16
    x = signals.gaussian_pulse(np.arange(301), 150, sigma)
    beside = _beside(autocorrelation(x)[1])
    after = int(np.argmax(beside < 0.5))
    share = (beside[after - 1] - 0.5) / (beside[after - 1] - beside[after])
    return _tidied({"at_shift_1": beside[0], "half_at_shift": after + share, "sigma": sigma})


def histogram_of_gaussian_pulse() -> Numbers:
    x = signals.gaussian_pulse(np.arange(301), 150, 16)
    counts = np.histogram(x, 20)[0]
    return {"samples": len(x), "lowest_bin": int(counts[0]), "highest_bin": int(counts[-1])}


def white_noise() -> Numbers:
    n = 1000
    beside = _beside(autocorrelation(10 * signals.noise(n, 2))[1])[:100]
    limit = 2 / np.sqrt(n)
    return _tidied({"samples": n, "limit": limit, "shifts": len(beside), "inside": int(np.sum(np.abs(beside) < limit))})


def noise_with_mean() -> Numbers:
    x = 10 * signals.noise(1000, 3, "uniform")
    return _tidied(
        {
            "mean": x.mean(),
            "with_mean_at_shift_1": _beside(autocorrelation(x)[1])[0],
            "without_mean_at_shift_1": _beside(autocorrelation(x, remove_mean=True)[1])[0],
        }
    )


def two_rectangles() -> Numbers:
    y = convolve_direct(np.ones(21), np.ones(369))
    return {"length": len(y), "height": int(y.max()), "flat_samples": int(np.sum(y > y.max() - 1e-9))}


def two_exponentials() -> Numbers:
    n = np.arange(100)
    growing = convolve_direct(10.0 ** n[:40], 0.76 ** n[:40])[:40]
    falling = convolve_direct(0.9**n, 0.76**n)[:100]
    return _tidied(
        {
            "ratio_after_10_steps": growing[11] / growing[10],
            "falling_starts_at": falling[0],
            "falling_peak": falling.max(),
            "falling_peak_at": int(falling.argmax()),
        }
    )


def shifted_inputs() -> Numbers:
    n = np.arange(60)
    x, h = 0.9**n, 0.76**n
    y = convolve_direct(x, h)
    moved = convolve_direct(np.concatenate([np.zeros(7), x]), h)
    return _tidied({"shift": 7, "difference": np.abs(moved[7:] - y).max(), "before": np.abs(moved[:7]).max()})


# lab 5 --------------------------------------------------------------------------------------------------------------


def longer_kernels() -> Numbers:
    """The program of the report filtered there and back, so both numbers belong to the kernel used twice."""
    out: dict = {}
    x = signals.pulses()
    for n in (5, 20, 40):
        for name, make in (
            ("gaussian", smoothing.gaussian),
            ("triangular", smoothing.triangular),
            ("rectangular", smoothing.rectangular),
        ):
            h = make(n)
            y = smoothing.there_and_back(lambda s, h=h: smoothing.filter_causal(h, s), x)
            out[f"{name}_{n}_noise_percent"] = 100 * smoothing.noise_gain(np.convolve(h, h[::-1]))
            out[f"{name}_{n}_peak_percent"] = 100 * y.max() / x.max()
    return _tidied(out)


def polynomial_degree() -> Numbers:
    h = {d: smoothing.savitzky_golay(67, d) for d in (2, 3, 5)}
    return _tidied(
        {
            **{f"degree_{d}_noise_percent": 100 * smoothing.noise_gain(h[d]) for d in h},
            "difference_between_2_and_3": np.abs(h[2] - h[3]).max(),
        }
    )


def smoothing_factor() -> Numbers:
    impulse = np.zeros(4000)
    impulse[0] = 1
    gains = {a: smoothing.noise_gain(smoothing.exponential(impulse, a)) for a in (0.01, 0.1, 0.3)}
    return _tidied({f"a_{a}_noise_percent": 100 * g for a, g in gains.items()})


def delay_of_the_average() -> Numbers:
    h = smoothing.rectangular(40)
    impulse = np.zeros(401)
    impulse[200] = 1
    n = np.arange(401)

    def causal(s: Array) -> Array:
        return smoothing.filter_causal(h, s)

    once, twice = causal(impulse), smoothing.there_and_back(causal, impulse)
    return _tidied({"once": n @ once / once.sum() - 200, "there_and_back": n @ twice / twice.sum() - 200})


def median_and_impulse() -> Numbers:
    impulse = np.zeros(201)
    impulse[100] = 1000
    a, b = signals.pulses(600), 300 * np.sin(np.arange(600) / 9)
    whole = smoothing.median(a + b, 51)
    parts = smoothing.median(a, 51) + smoothing.median(b, 51)
    return _tidied(
        {
            "impulse_comes_out_as": np.abs(smoothing.median(impulse, 51)).max(),
            "sum_differs_by": np.abs(whole - parts).max(),
        }
    )


# lab 6 --------------------------------------------------------------------------------------------------------------


def folding() -> Numbers:
    fs, t = 10.0, sampling.sample_times(10, 50)
    pairs = [(1, 9), (2, 8), (3, 7), (4, 6)]
    same = max(np.abs(sampling.tone(a, t) - sampling.tone(b, t)).max() for a, b in pairs)
    lines = spectrum(sampling.tone(9, t))
    return _tidied(
        {
            "largest_difference_of_the_pairs": same,
            "lines_above_1_percent_up_to_half": int(np.sum(lines[:26] > 0.01 * lines.max())),
            "line_at_hz": int(np.argmax(lines[:26])) * fs / 50,
            **{f"seen_{f}": sampling.alias(f, fs) for f in (1, 5, 9, 10, 11)},
        }
    )


def faster_sampling() -> Numbers:
    n = 2000
    t = np.linspace(-1, 1, 801)
    out = {}
    for fs in (10, 15, 20, 40):
        times = (np.arange(n) - n // 2) / fs
        back = np.sinc(t[:, None] * fs - (np.arange(n) - n // 2)) @ sampling.tone(9, times, 0.3)
        out[f"fs_{fs}_seen_hz"] = sampling.folded(9, fs)
        out[f"fs_{fs}_error"] = round(float(np.abs(back - sampling.tone(9, t, 0.3)).max()), 2)
    return _tidied(out)


def phase() -> Numbers:
    t = sampling.sample_times(10, 10)
    angles = {"30": np.pi / 6, "36": np.pi / 5, "45": np.pi / 4, "60": np.pi / 3, "90": np.pi / 2}
    ordinary = [spectrum(sampling.tone(1, t, a))[1] for a in angles.values()]
    return _tidied(
        {
            "at_1_hz_lowest": min(ordinary),
            "at_1_hz_highest": max(ordinary),
            **{f"at_10_hz_phase_{name}": spectrum(sampling.tone(10, t, a))[0] for name, a in angles.items()},
        }
    )


def tone_and_its_alias() -> Numbers:
    t = sampling.sample_times(10, 20)

    def line(phase: float) -> float:
        return spectrum(sampling.tone(1, t) + sampling.tone(9, t, phase))[2]

    t4 = sampling.sample_times(10, 4)
    five = [spectrum(sampling.tone(5, t4) + sampling.tone(5, t4, a))[2] for a in (np.pi / 2, np.pi / 6)]
    silent = np.abs(sampling.tone(1, t) + sampling.tone(9, t, np.pi)).max()
    fine = np.linspace(0, 1, 5001)
    return _tidied(
        {
            "phase_90": line(np.pi / 2),
            "phase_30": line(np.pi / 6),
            "five_and_five_90": five[0],
            "five_and_five_30": five[1],
            "phase_180_samples": silent,
            "phase_180_signal": np.abs(sampling.tone(1, fine) + sampling.tone(9, fine, np.pi)).max(),
        }
    )


def too_few_samples() -> Numbers:
    t = sampling.sample_times(10, 50)
    return _tidied(
        {
            "difference_1_and_9_hz": np.abs(sampling.tone(1, t) - sampling.tone(9, t)).max(),
            "sine_of_5_hz": np.abs(np.sin(2 * np.pi * 5 * t)).max(),
            "cosine_of_5_hz": np.abs(sampling.tone(5, t)).max(),
        }
    )


# lab 7 --------------------------------------------------------------------------------------------------------------


def periods_of_a_square_wave() -> Numbers:
    n = np.arange(500)
    out = {"lines": len(n), "distance_hz": 10 / len(n)}
    for p in (1, 10):
        lines = spectrum(signals.square(p * n / 500))
        out[f"periods_{p}_not_zero"] = int(np.sum(lines > 1e-9))
        out[f"periods_{p}_first_harmonic"] = lines[p]
    return _tidied(out)


def duty_cycle() -> Numbers:
    n = np.arange(500)
    lines = {d: spectrum(signals.square(5 * n / 500, d / 100)) for d in (20, 70)}
    out = {}
    for d, s in lines.items():
        out[f"duty_{d}_mean"] = s[0]
        out[f"duty_{d}_first_harmonic"] = s[5]
        out[f"duty_{d}_power_without_mean"] = np.sum(s**2) - s[0] ** 2
    larger = [k for k in range(1, 11) if lines[20][5 * k] > lines[70][5 * k] + 1e-9]
    out["harmonics_up_to_10_larger_with_20"] = len(larger)
    return _tidied(out)


def triangle_and_sawtooth() -> Numbers:
    n = np.arange(500)
    out = {}
    for name, width in (("triangle", 0.5), ("sawtooth", 1.0)):
        s = spectrum(signals.triangle(5 * n / 500, width))
        out |= {f"{name}_{k}": s[5 * k] for k in (1, 2, 3)}
        out[f"{name}_power"] = np.sum(s**2) - s[0] ** 2
    return _tidied(out)


def harmonics_removed() -> Numbers:
    x = signals.square(2 * np.arange(100) / 100)
    return _tidied({f"a_{a}_top": np.abs(keep_low(x, a)).max() for a in (48, 30, 10, 6, 2)})


def fewer_samples() -> Numbers:
    out = {}
    for n in (1000, 500):
        s = spectrum(signals.square(3 * np.arange(n) / n))
        out |= {
            f"n_{n}_first_harmonic": s[3],
            f"n_{n}_beside_it": max(s[2], s[4]),
            f"n_{n}_line_distance_hz": 10 / n,
            f"n_{n}_first_harmonic_at_hz": 3 * 10 / n,
        }
    return _tidied(out)


def leakage() -> Numbers:
    t = sampling.sample_times(10, 1000)
    out: dict = {"line_distance_hz": 10 / 1000}
    for f in (0.2, 0.3, 0.203, 0.303):
        s = spectrum(np.sin(2 * np.pi * f * t))[:501]
        peak = int(s.argmax())
        others = np.delete(s, peak)
        out[f"f_{f}_largest_other"] = others.max()
        out[f"f_{f}_lines_above_1_percent"] = int(np.sum(others > 0.01 * s[peak]))
        out[f"f_{f}_peak"] = s[peak]
    return _tidied(out)


def weak_tone_beside_a_strong_one() -> Numbers:
    """A tone 100 times weaker, 8 lines away from one that falls between two lines."""
    t = sampling.sample_times(10, 1000)
    x = np.sin(2 * np.pi * 0.205 * t) + 0.01 * np.sin(2 * np.pi * 0.29 * t)
    out = {}
    for name in ("rectangular", "hann"):
        w = windows.window(name, 1000)
        s = spectrum(x * w) / w.mean()
        out[f"{name}_line"] = s[29]
        out[f"{name}_around"] = max(s[26], s[32])
    s = spectrum(np.sin(2 * np.pi * 0.8 * t) + np.sin(2 * np.pi * 0.403 * t))
    return _tidied({**out, "tones_of_2024_lines_apart": (0.8 - 0.403) * 100, "tone_0403": s[40], "between": s[60]})


def window_length() -> Numbers:
    out = {}
    for n in (50, 100, 200):
        for name in ("rectangular", "hann"):
            s = windows.shape(windows.window(name, n))
            out[f"{name}_{n}_width"] = s["width_3db"]
            out[f"{name}_{n}_side_lobe_db"] = round(s["side_lobe_db"], 2)
    return _tidied(out)


# lab 8 --------------------------------------------------------------------------------------------------------------

HALF_RATE = 2500  # Hz, half of the 5000 Hz in the report


def filter_length() -> Numbers:
    out = {}
    for order in (36, 120, 200):
        out[f"order_{order}_transition_hz"] = HALF_RATE * fir.transition(fir.lowpass(order, 0.36))
    return _tidied(out)


def window_type() -> Numbers:
    out = {}
    f = np.linspace(0, 1, 10_001)
    for name in windows.NAMES:
        h = fir.lowpass(120, 0.36, name)
        gain = np.abs(windows.response(h, f))
        # the stop band begins after the first zero behind the cut
        behind = np.nonzero(f > 0.36)[0]
        turn = behind[int(np.argmax(np.diff(gain[behind]) > 0))]
        out[f"{name}_stop_db"] = round(20 * float(np.log10(gain[turn:].max())), 1)
        out[f"{name}_transition_hz"] = HALF_RATE * fir.transition(h)
    return _tidied(out)


def equiripple(passband: tuple[float, float]) -> tuple[Array, float]:
    """The call in the report: firpm(200, [0 low high 1], [0 1 1 0])."""
    return fir.remez(200, [0, *passband, 1], [0, 1, 1, 0])


def equiripple_with_all_bands() -> tuple[Array, float]:
    """The same passband 900 to 1100 Hz, but every part except two narrow transitions has a wanted gain."""
    return fir.remez(200, [0, 0.3, 0.36, 0.44, 0.5, 1], [0, 0, 1, 1, 0, 0])


def amplifying_filters() -> Numbers:
    f = np.arange(200) / 200  # the points of freqz(b, 1, 200, fp) in the report
    out = {}
    for band in ((0.36, 0.44), (0.44, 0.52), (0.36, 0.52)):
        h, error = equiripple(band)
        gain = np.abs(windows.response(h, f))
        name = f"band_{round(band[0] * HALF_RATE)}_{round(band[1] * HALF_RATE)}"
        out[f"{name}_at_hz"] = f[gain.argmax()] * HALF_RATE
        out[f"{name}_error_in_the_bands"] = error
        out[f"{name}_gain"] = gain.max()
    h, _ = equiripple_with_all_bands()
    fine = np.linspace(0, 1, 5001)
    gain = np.abs(windows.response(h, fine))
    out["all_bands_gain"] = gain.max()
    out["all_bands_stop_db"] = round(20 * float(np.log10(gain[(fine < 0.3) | (fine > 0.5)].max())))
    out["band_900_1300_gain_million"] = out.pop("band_900_1300_gain") / 1e6
    return _tidied(out)


def picking_out() -> Numbers:
    """The components in the report: 900, 1100 and 1300 Hz."""
    out = {}
    for cut in (900, 1000):
        gain = np.abs(windows.response(fir.lowpass(120, cut / HALF_RATE), np.array([900, 1100]) / HALF_RATE))
        out |= {f"cut_{cut}_at_900": gain[0], f"cut_{cut}_at_1100": gain[1]}
    return _tidied(out) | amplifying_filters()


def number_of_samples() -> Numbers:
    return {"sampling_frequency_hz": 5000, "shortest_filter": 36 + 1, "longest_filter": 200 + 1}
