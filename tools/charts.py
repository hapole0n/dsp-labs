"""One chart for every laboratory, drawn with matplotlib and put into a window."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from wykres import GOLD, GRAY, GREEN, NAVY, RED, TEAL, okno, plt

from dsplab import experiments, sampling, signals, smoothing, windows
from dsplab.convolution import autocorrelation
from dsplab.fourier import spectrum


def lab3(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 3.1))
    t = np.linspace(-16, 26, 4000)
    k = signals.trapezoid(t)
    ax.axvspan(-15, 15, color="#dfe9f7")
    ax.fill_between(t, k**2, where=t > 15, color="#f4c9c4")
    ax.fill_between(t, k**2, where=t <= 15, color="#b9d8b9")
    ax.plot(t, k, color=NAVY)
    ax.text(-14.5, 1.1, "2024: mean over this part, power 0.14", color=NAVY)
    ax.text(15.3, 0.36, "59% of the\nenergy was\nleft out", color=RED, fontweight="bold")
    ax.set(xlabel="t, s", ylabel="signal k", ylim=(0, 1.32), xlim=(-16, 26))
    okno(
        fig,
        path,
        "lab 3: power of a pulse",
        "wave",
        status=["energy 10.67", "power over 30 s that hold the whole signal: 0.36"],
    )


def lab4(path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(8.2, 2.9), sharey=True)
    n = 567
    noise, uniform = signals.noise(n, 1), 10 * signals.noise(n, 3, "uniform")
    cases = [
        ("constant 10, no noise", np.full(n, 10.0), NAVY),
        ("white noise", noise, GREEN),
        ("uniform noise 0 to 10", uniform, RED),
    ]
    for ax, (name, x, color) in zip(axes, cases, strict=True):
        lags, r = autocorrelation(x)
        ax.plot(lags, r / r.max(), color=color, lw=1.2)
        ax.set(title=name, xlabel="shift", ylim=(-0.25, 1.08))
    axes[2].plot(*(lambda q: (q[0], q[1] / q[1].max()))(autocorrelation(uniform, remove_mean=True)), color=GRAY, lw=1)
    axes[2].text(-545, 0.9, "with\nits mean", color=RED, va="top")
    axes[2].text(-545, -0.19, "mean removed", color="#505050")
    axes[0].set_ylabel("autocorrelation")
    okno(
        fig,
        path,
        "lab 4: which one is the noise",
        "chart",
        status=["2024: 'the triangle is typical for white noise'", "the triangle comes from the constant"],
    )


def lab5(path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0), width_ratios=(1.35, 1))
    x = signals.pulses(900)
    noisy = x + 90 * signals.noise(len(x), 4)
    part = slice(80, 330)
    n = np.arange(len(x))[part]
    axes[0].plot(n, noisy[part], color="#b9bfc9", lw=0.9, label="with noise")
    for degree, color in ((2, NAVY), (5, RED)):
        y = smoothing.filter_centred(smoothing.savitzky_golay(67, degree), noisy)
        axes[0].plot(n, y[part], color=color, label=f"degree {degree}")
    axes[0].legend(fontsize=9)
    axes[0].set(title="Savitzky-Golay, 67 points", xlabel="sample")
    r = experiments.polynomial_degree() | experiments.smoothing_factor()
    names = ["degree 2", "degree 3", "degree 5", "a = 0.01", "a = 0.1", "a = 0.3"]
    keys = ["degree_2", "degree_3", "degree_5", "a_0.01", "a_0.1", "a_0.3"]
    values = [r[f"{k}_noise_percent"] for k in keys]
    bars = axes[1].barh(names[::-1], values[::-1], color=[TEAL] * 3 + [RED, NAVY, NAVY])
    axes[1].bar_label(bars, fmt="%.0f%%", padding=3, fontsize=9)
    axes[1].set(title="noise that stays", xlim=(0, 52))
    axes[1].grid(axis="y", visible=False)
    okno(
        fig,
        path,
        "lab 5: smoothing",
        "wave",
        status=["2024: 'a higher degree and a larger factor smooth better'", "they smooth less"],
    )


def lab6(path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0))
    degrees = np.linspace(0, 180, 181)
    t10, t20 = sampling.sample_times(10, 10), sampling.sample_times(10, 20)
    turn = np.radians(degrees)
    axes[0].plot(degrees, [2 * spectrum(sampling.tone(1, t10, a))[1] for a in turn], color=NAVY, label="1 Hz")
    axes[0].plot(
        degrees, [spectrum(sampling.tone(10, t10, a))[0] for a in turn], color=RED, label="10 Hz, equal to the rate"
    )
    axes[0].plot([30, 36, 45, 60, 90], [1, 1, 1, 1, 0], "o", mfc="white", color=GOLD, label="figures of 2024")
    axes[0].set(
        title="one tone, 10 samples a second", xlabel="phase, degrees", ylabel="amplitude seen", ylim=(-0.06, 1.62)
    )
    axes[0].legend(fontsize=9, loc="upper center", ncols=2)
    both = [2 * spectrum(sampling.tone(1, t20) + sampling.tone(9, t20, a))[2] for a in turn]
    axes[1].plot(degrees, both, color=TEAL)
    axes[1].plot([30, 90], [2 * 0.966, 2 * 0.707], "o", mfc="white", color=GOLD, label="figures of 2024")
    axes[1].annotate("two full tones,\nall samples are 0", (180, 0), (92, 0.25), arrowprops={"arrowstyle": "->"})
    axes[1].set(title="1 Hz plus 9 Hz", xlabel="phase between them, degrees", ylim=(-0.08, 2.2))
    axes[1].legend(fontsize=9)
    for ax in axes:
        ax.set_xticks(range(0, 181, 30))
    okno(
        fig,
        path,
        "lab 6: phase and amplitude",
        "scope",
        status=["10 samples a second", "9 Hz and 1 Hz are the same tone in the samples"],
    )


def lab7a(path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0), width_ratios=(1.25, 1))
    n = np.arange(500)
    k = np.arange(11)
    for d, color, shift in ((20, GOLD, -0.2), (70, NAVY, 0.2)):
        s = spectrum(signals.square(5 * n / 500, d / 100))
        axes[0].bar(k + shift, s[5 * k], 0.4, color=color, label=f"duty cycle {d}%")
    axes[0].set(title="square wave", xlabel="harmonic, 0 is the mean", ylabel="|X| / N", xticks=k)
    for width, name, color, shift in ((1.0, "sawtooth", RED, -0.2), (0.5, "triangle", TEAL, 0.2)):
        s = spectrum(signals.triangle(5 * n / 500, width))
        axes[1].bar(k[1:8] + shift, s[5 * k[1:8]], 0.4, color=color, label=name)
    axes[1].set(title="triangle and sawtooth", xlabel="harmonic", xticks=k[1:8])
    for ax in axes:
        ax.legend(fontsize=9)
        ax.grid(axis="x", visible=False)
    okno(
        fig,
        path,
        "lab 7: harmonics",
        "chart",
        status=["2024: 'larger with 20%'", "power without the mean: 0.64 with 20%, 0.84 with 70%"],
    )


def lab7b(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 3.1))
    t = sampling.sample_times(10, 1000)
    f = np.arange(101) / 100
    for hz, color in ((0.203, RED), (0.2, NAVY)):
        s = np.maximum(spectrum(np.sin(2 * np.pi * hz * t))[:101], 1e-18)
        ax.semilogy(f, s, ".-", color=color, lw=1, ms=5, label=f"{hz:g} Hz = {hz * 100:g} lines")
    w = windows.window("hann", 1000)
    s = spectrum(np.sin(2 * np.pi * 0.203 * t) * w) / w.mean()
    ax.semilogy(f, s[:101], ".-", color=GREEN, lw=1, ms=5, label="0.203 Hz with a Hann window")
    ax.set(xlabel="frequency, Hz", ylabel="|X| / N", ylim=(1e-18, 8), xlim=(0, 1))
    ax.legend(fontsize=9, loc="center right", bbox_to_anchor=(1, 0.38))
    okno(
        fig,
        path,
        "lab 7: leakage",
        "chart",
        status=["10 samples a second, 1000 samples, lines every 0.01 Hz", "neither tone is a multiple of 10 Hz"],
    )


def lab8(path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.1), width_ratios=(1, 1.1))
    f = np.linspace(0, 1, 4001)
    hz = f * experiments.HALF_RATE
    lines = [
        (experiments.equiripple((0.36, 0.44))[0], RED, "2024: two bands and a gap"),
        (experiments.equiripple_with_all_bands()[0], GREEN, "all bands described"),
    ]
    for h, color, name in lines:
        axes[0].plot(hz, np.abs(windows.response(h, f)), color=color, label=name)
        axes[1].semilogy(hz, np.maximum(np.abs(windows.response(h, f)), 1e-7), color=color, label=name, lw=1.3)
    axes[0].set(title="gain", xlabel="Hz", xlim=(600, 1400), ylim=(0, 340))
    axes[1].set(title="the same, logarithmic", xlabel="Hz", xlim=(0, 2500), ylim=(1e-7, 5e5))
    axes[1].legend(fontsize=9, loc="upper right")
    okno(
        fig,
        path,
        "lab 8: order 200, 900 to 1100 Hz",
        "chart",
        status=["largest gain 317 and 1.00", "same method, same order, but every band is described"],
    )
