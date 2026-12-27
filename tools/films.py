"""The other films: longer windows, filters that amplify, convolution, harmonics, the fast Fourier transform."""

from __future__ import annotations

import numpy as np
from draw import BLUE, GOLD, GREEN, GRID, PALE, PAPER, RED, SCOPE, Axes, Canvas
from okna import Box
from ostre import Ostry
from PIL import Image

from dsplab import experiments, fourier, signals, windows
from dsplab.convolution import convolve_direct

MS = 100
Film = tuple[list, int]


def glide(a: float, b: float, n: int) -> np.ndarray:
    """From a to b, slow at both ends."""
    return a + (b - a) * (1 - np.cos(np.linspace(0, np.pi, n))) / 2


def put(s: Ostry, parts: list[tuple[Box, Image.Image]]) -> np.ndarray:
    for box, picture in parts:
        s.foto(Box(box.x, box.y, box.w, box.h), picture)
    return s.gotowa()


# lab 7b: the length of a window -------------------------------------------------------------------------------------


def window(results: dict) -> Film:
    """Two tones close together under a rectangular window of 30 to 200 samples."""
    tones, longest = (0.200, 0.225), 200
    n = np.arange(longest)
    x = sum(np.cos(np.pi * f * (n - 0.5 * longest)) for f in tones) / 2
    lengths = np.concatenate([np.full(12, 50), np.geomspace(50, 200, 46), np.full(26, 200), np.geomspace(200, 50, 16)])
    grid = np.linspace(0.12, 0.305, 700)
    old = {50: "0.0352", 100: "0.0176", 200: "0.0088"}
    frames = []
    for length in np.round(lengths).astype(int):
        w = windows.window("rectangular", length)
        width = (
            1.772 / length if length not in (50, 100, 200) else results["claims"]["7b.4"][f"rectangular_{length}_width"]
        )
        s = Ostry(840, 262)
        left = s.window(
            8, 8, 306, 246, "signal.wav", "wave", active=False, status=["two tones", f"window of {length} samples"]
        )
        note = f"MATLAB in 2024: {old[length]}" if length in old else "the 2024 report: 'widens the main lobe'"
        right = s.window(322, 8, 510, 246, "spectrum", "chart", status=[f"main lobe {width:.4f} wide", note])

        a = Canvas(left.w, left.h, SCOPE)
        ax = Axes(a, 8, 12, left.w - 16, left.h - 24, (0, longest), (-1.15, 1.15))
        edge = ax.at(length, 0)[0]
        a.box(ax.x, ax.y, edge - ax.x, ax.h, (20, 44, 52))
        ax.grid(range(0, 201, 25), (-1, 0, 1))
        a.line(ax.points(n, x), (60, 84, 96), 0.8)
        a.glow(ax.points(n[:length], x[:length]), GREEN, 1.2)
        a.line([(edge, ax.y), (edge, ax.y + ax.h)], GOLD, 1.2)

        b = Canvas(right.w, right.h, SCOPE)
        bx = Axes(b, 10, 22, right.w - 20, right.h - 40, (grid[0], grid[-1]), (0, 1.18))
        bx.grid(np.arange(0.125, 0.301, 0.025), (0, 0.5, 1))
        alone = np.abs(windows.response(w, grid - tones[0])) / length
        both = np.abs(windows.response(x[:length] * w * 2, grid)) / length
        b.line(bx.points(grid, alone), (92, 128, 176), 0.9)
        b.glow(bx.points(grid, np.minimum(both, 1.17)), GOLD, 1.5)
        for f in tones:
            px = bx.at(f, 0)[0]
            b.dashed((px, bx.y), (px, bx.y + bx.h), RED, 0.7)
            b.text(px, right.h - 9, f"{f:.3f}", 9, PALE, "mm")
        y = bx.at(0, np.sqrt(0.5))[1]
        ends = [bx.at(tones[0] + side * width / 2, 0)[0] for side in (-1, 1)]
        b.line([(ends[0], y), (ends[1], y)], BLUE, 1.6)
        for px in ends:
            b.line([(px, y - 4), (px, y + 4)], BLUE, 1.6)
        b.text(8, 5, "two tones", 10, GOLD)
        b.text(62, 5, "one tone and the width of its main lobe", 10, BLUE)
        between = both[(grid > tones[0]) & (grid < tones[1])].min()
        depth = between / min(both[np.abs(grid - f).argmin()] for f in tones)
        word, color = (
            ("two peaks", GREEN) if depth < 0.7 else ("hard to tell", GOLD) if depth < 0.99 else ("one peak", RED)
        )
        b.text(right.w - 10, 5, word, 12, color, "ra", bold=True)
        frames.append(put(s, [(left, a.done()), (right, b.done())]))
    return frames, MS


# lab 8: filters that amplify ----------------------------------------------------------------------------------------


def meter(c: Canvas, x: float, y: float, w: float, name: str, volts: float, color: tuple) -> None:
    """A display of a multimeter."""
    c.box(x, y, w, 34, (52, 56, 66), r=3)
    c.box(x + 4, y + 13, w - 8, 18, (172, 190, 160), r=1.5)
    c.text(x + 6, y + 2, name, 8.5, color)
    text = f"{volts:.2f}" if volts < 100 else f"{volts:,.0f}".replace(",", " ")
    c.text(x + w - 8, y + 14.5, f"{text} V", 13, (24, 30, 22), "ra", bold=True)


def filters() -> Film:
    """A tone of 1 V runs through the frequencies, the three filters of the last task of lab 8 answer."""
    bands = [(0.36, 0.44), (0.44, 0.52), (0.36, 0.52)]
    colors, half = [GOLD, BLUE, RED], experiments.HALF_RATE
    f = np.linspace(0, 1, 1251)
    gains = [np.abs(windows.response(experiments.equiripple(b)[0], f)) for b in bands]
    hz = np.concatenate(
        [glide(300, 1000, 34), np.full(12, 1000), glide(1000, 1100, 12), np.full(20, 1100), glide(1100, 1200, 12)]
    )
    hz = np.concatenate([hz, np.full(12, 1200), glide(1200, 2100, 26)])
    frames, phase = [], 0.0
    for now in hz:
        s = Ostry(840, 284)
        left = s.window(8, 8, 214, 268, "generator", "scope", active=False, status=["simulation", "in: 1 V"])
        note = [
            "firpm(200, [0 low high 1], [0 1 1 0])",
            "asked for: at most 1 V, and nothing at all for the shaded part",
        ]
        right = s.window(230, 8, 602, 268, "lab 8, last task: three filters", "chart", status=note)

        a = Canvas(left.w, left.h, SCOPE)
        ax = Axes(a, 8, 60, left.w - 16, left.h - 76, (0, 1), (-1.15, 1.15))
        ax.grid(np.linspace(0, 1, 9), (-1, 0, 1))
        u = np.linspace(0, 1, 700)
        a.glow(ax.points(u, np.sin(2 * np.pi * (now / 200 * u + phase))), GREEN, 1.4)
        phase += 0.07
        a.text(left.w / 2, 26, f"{now:.0f} Hz", 27, GREEN, "mm", bold=True)
        a.text(left.w / 2, 48, "a tone of 1 V goes in", 10, PALE, "mm")

        b = Canvas(right.w, right.h, SCOPE)
        bx = Axes(b, 40, 44, right.w - 50, right.h - 60, (0, half), (-1.3, 8.6))
        gap = [bx.at(v * half, 0)[0] for v in (0.36, 0.52)]
        b.box(gap[0], bx.y, gap[1] - gap[0], bx.h, (44, 32, 40))
        bx.grid(range(0, 2501, 500), range(-1, 9))
        for v, name in ((0, "1 V"), (2, "100 V"), (4, "10 kV"), (6, "1 MV"), (8, "100 MV")):
            b.text(36, bx.at(0, v)[1], name, 8.5, PALE, "rm")
        for v in range(0, 2501, 500):
            b.text(bx.at(v, 0)[0], right.h - 7, f"{v}", 8.5, PALE, "mm")
        k = int(np.argmin(np.abs(f * half - now)))
        for g, color in zip(reversed(gains), reversed(colors), strict=True):
            level = np.log10(np.maximum(g, 1e-9))
            b.line(bx.points(f * half, np.maximum(level, -1.3)), tuple(v // 3 for v in color), 0.9)
            b.glow(bx.points(f[: k + 1] * half, np.maximum(level[: k + 1], -1.3)), color, 1.4)
        px = bx.at(now, 0)[0]
        b.line([(px, bx.y), (px, bx.y + bx.h)], PAPER, 0.8)
        for j, (g, color, band) in enumerate(zip(gains, colors, bands, strict=True)):
            b.disc(px, bx.at(now, max(-1.3, np.log10(g[k])))[1], 3, PAPER, color, 1)
            name = f"out, {band[0] * half:.0f} to {band[1] * half:.0f} Hz"
            meter(b, 6 + j * (right.w - 8) / 3, 5, (right.w - 8) / 3 - 5, name, g[k], color)
        frames.append(put(s, [(left, a.done()), (right, b.done())]))
    return frames, MS


# lab 4: convolution -------------------------------------------------------------------------------------------------


def convolution() -> Film:
    """Task 10 of lab 4 made shorter: 0.9^n and a rectangle of 6 samples that slides over it, turned round."""
    m = np.arange(24)
    x, h = 0.9**m, np.ones(6)
    y = convolve_direct(x, h)
    places = np.concatenate([np.repeat(np.arange(-2, 30), 3) + np.tile([0, 0, 0.5], 32), np.full(8, 30)])
    frames = []
    for place in places:
        s = Ostry(840, 300)
        k = int(np.floor(place))
        now = y[k] if 0 <= k < len(y) else 0
        top = s.window(8, 8, 824, 134, "x[m] and the turned h[n - m]", "wave", active=False)
        low = s.window(
            8, 148, 824, 144, "y[n], the sum of the products", "chart", status=[f"n = {k}", f"y[n] = {now:.3f}"]
        )
        a = Canvas(top.w, top.h, SCOPE)
        ax = Axes(a, 10, 8, top.w - 20, top.h - 18, (-7.5, 31), (0, 1.12))
        edge = [ax.at(place + v, 0)[0] for v in (-5.5, 0.5)]
        a.box(edge[0], ax.at(0, 1)[1], edge[1] - edge[0], ax.at(0, 0)[1] - ax.at(0, 1)[1], (60, 48, 22), GOLD)
        ax.grid((), (0, 1))
        for i, v in zip(m, x, strict=True):
            inside = place - 5.5 < i < place + 0.5
            px, py = ax.at(i, v)
            a.line([(px, ax.at(0, 0)[1]), (px, py)], GOLD if inside else (54, 130, 92), 5 if inside else 2)
            a.disc(px, py, 3, GREEN)
        b = Canvas(low.w, low.h, SCOPE)
        bx = Axes(b, 10, 8, low.w - 20, low.h - 18, (-7.5, 31), (0, 5.2))
        bx.grid((), range(6))
        for i, v in enumerate(y):
            px, py = bx.at(i, v)
            done = i <= k
            b.line([(px, bx.at(0, 0)[1]), (px, py)], (96, 78, 40) if done else (26, 40, 48), 2)
            b.disc(px, py, 4.4 if i == k else 3, GOLD if done else (40, 60, 70))
        frames.append(put(s, [(top, a.done()), (low, b.done())]))
    return frames, MS


# lab 7a: harmonics --------------------------------------------------------------------------------------------------


def harmonics() -> Film:
    """Turning circles add up to a square wave. Each of them is one line of the spectrum."""
    stages, per = [1, 2, 4, 8, 16], 26
    frames = []
    fine = np.linspace(0, 0.5, 4001)
    for step in range(per * len(stages) + 14):
        stage = min(step // per, len(stages) - 1)
        count, turn = stages[stage], step / per
        odd = 2 * np.arange(count) + 1
        top = max(np.sum(4 / np.pi / odd[:, None] * np.sin(2 * np.pi * odd[:, None] * fine), axis=0))
        s = Ostry(840, 280)
        words = [f"harmonics up to {odd[-1]}", f"highest point {top:.3f}, the square wave has 1"]
        left = s.window(
            8, 8, 306, 264, "circles", "clock", active=False, status=f"{count} circles" if count > 1 else "1 circle"
        )
        right = s.window(322, 8, 510, 264, "square wave", "scope", status=words)
        a = Canvas(left.w, left.h, SCOPE)
        unit = 62
        x, y0 = left.w / 2, left.h / 2
        px, py = x, y0
        for k in odd:
            r = 4 / np.pi / k * unit
            a.disc(px, py, r, None, (52, 92, 118), 0.6)
            angle = 2 * np.pi * k * turn
            nx, ny = px + r * np.cos(angle), py - r * np.sin(angle)
            a.line([(px, py), (nx, ny)], GREEN if k == 1 else BLUE, 1.6 if k == 1 else 1.1)
            px, py = nx, ny
        a.line([(px, py), (left.w, py)], GOLD, 0.7)
        a.disc(px, py, 3.2, GOLD)
        b = Canvas(right.w, right.h, SCOPE)
        bx = Axes(b, 0, y0 - 1.45 * unit, right.w, 2.9 * unit, (0, 3), (-1.45, 1.45))
        bx.grid(np.arange(0, 3.1, 0.5), ())
        for level in (-1, 0, 1):
            ly = bx.at(0, level)[1]
            b.line([(0, ly), (right.w, ly)], GRID, 0.5)
        back = np.linspace(0, min(turn, 3), 900)
        times = turn - back
        ends = np.minimum((times * per).astype(int) // per, len(stages) - 1)
        value = np.zeros(len(times))
        for q in np.unique(ends):
            o = 2 * np.arange(stages[q]) + 1
            part = ends == q
            value[part] = np.sum(4 / np.pi / o[:, None] * np.sin(2 * np.pi * o[:, None] * times[part]), axis=0)
        b.line(bx.points(back, signals.square(times)), (92, 100, 118), 0.8)
        b.glow(bx.points(back, value), GOLD, 1.5)
        b.dashed((0, bx.at(0, top)[1]), (right.w, bx.at(0, top)[1]), RED, 0.8)
        b.text(right.w - 8, bx.at(0, top)[1] - 13, f"{top:.2f}", 11, RED, "ra", bold=True)
        frames.append(put(s, [(left, a.done()), (right, b.done())]))
    return frames, MS


# lab 7a: the fast transform -----------------------------------------------------------------------------------------


def butterfly() -> Film:
    """Radix 2 for 8 samples, 12 multiplications one after another."""
    n = 8
    x = np.cos(2 * np.pi * np.arange(n) / n) + 0.5 * np.cos(2 * np.pi * 3 * np.arange(n) / n)
    order = fourier.bit_reversed(n)
    columns = [x[order].astype(complex)]
    steps = []
    half = 1
    while half < n:
        before, after = columns[-1], columns[-1].copy()
        for start in range(0, n, 2 * half):
            for j in range(half):
                a, b = start + j, start + j + half
                w = np.exp(-1j * np.pi * j / half) * before[b]
                after[a], after[b] = before[a] + w, before[a] - w
                steps.append((len(columns) - 1, a, b, j * (n // (2 * half))))
        columns.append(after)
        half *= 2
    assert np.abs(columns[-1] - fourier.dft(x)).max() < 1e-12
    slow, fast = fourier.multiplications(n)
    biggest = max(np.abs(c).max() for c in columns)
    frames = []
    for t in range(4 * len(steps) + 30):
        done = min(t // 4 + 1, len(steps)) if t >= 4 else 0
        busy = done > 0 and t < 4 * len(steps) + 4
        now = (
            f"turn by {45 * steps[done - 1][3]} degrees, add, subtract"
            if busy
            else "eight samples"
            if not done
            else "done"
        )
        s = Ostry(840, 330)
        big = s.window(
            8,
            8,
            640,
            314,
            "fft.exe, 8 samples",
            "wave",
            status=[f"{done} of {fast} multiplications", now, "the size of a dot is |value|"],
        )
        side = s.window(656, 8, 176, 314, "count", "chart", active=False, status="complex multiplications")
        c = Canvas(big.w, big.h, SCOPE)
        xs = np.linspace(66, big.w - 70, len(columns))
        ys = np.linspace(26, big.h - 18, n)
        for i, name in enumerate(("samples", "pairs", "fours", "spectrum")):
            c.text(xs[i], 9, name, 10, PALE, "mm")
        for i, (col, a, b, _) in enumerate(steps):
            state = 2 if busy and i == done - 1 else 1 if i < done else 0
            color = [(34, 52, 62), (66, 122, 110), GOLD][state]
            for p, q in ((a, a), (b, b), (a, b), (b, a)):
                c.line([(xs[col], ys[p]), (xs[col + 1], ys[q])], color, 1.6 if state == 2 else 0.8)
        for col, values in enumerate(columns):
            for i, v in enumerate(values):
                known = col == 0 or any(st[0] == col - 1 and i in st[1:3] for st in steps[:done])
                c.disc(xs[col], ys[i], 3, (54, 76, 88))
                if known:
                    c.disc(xs[col], ys[i], 3 + 8 * np.abs(v) / biggest, GREEN if col < 3 else GOLD)
        for i in range(n):
            c.text(xs[0] - 18, ys[i], f"x[{order[i]}]", 10, PALE, "rm")
            c.text(xs[-1] + 18, ys[i], f"X[{i}]", 10, PALE, "lm")
        d = Canvas(side.w, side.h, SCOPE)
        base, room = side.h - 34, side.h - 74
        for k, (name, value, total, color) in enumerate(
            (("definition", slow, slow, RED), ("radix 2", done, fast, GREEN))
        ):
            px = 44 + 80 * k
            d.box(px - 18, base - room * total / slow, 36, room * total / slow, (34, 48, 56))
            d.box(px - 18, base - room * value / slow, 36, max(0.5, room * value / slow), color)
            d.text(px, base - room * total / slow - 13, str(value), 17, color, "mm", bold=True)
            d.text(px, base + 13, name, 10, PALE, "mm")
        frames.append(put(s, [(big, c.done()), (side, d.done())]))
    return frames, 110
