"""The film at the top of the README: a wheel in front of a camera with 10 pictures a second.

The film itself has 10 pictures a second, so nothing in it is faked: each picture shows the wheel where it really is.
"""

from __future__ import annotations

import numpy as np
from draw import BLUE, GOLD, GREEN, INK, PALE, PAPER, RED, SCOPE, Axes, Canvas, gauge, turned, wheel
from okna import NAVY, Box
from ostre import Ostry
from PIL import Image

from dsplab import sampling

RATE = 10  # pictures a second of the film, and samples a second of the experiment


def speeds() -> np.ndarray:
    """Turns a second for every picture: 1, up to 9, 10 and 11, with pauses, and back to 1."""
    parts = [(1, 1, 18), (1, 9, 26), (9, 9, 34), (9, 10, 6), (10, 10, 26), (10, 11, 6), (11, 11, 26), (11, 1, 12)]
    f = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b, n in parts])
    # whole turns in total, so that the film starts again without a jump
    missing = np.ceil(f.sum() / RATE) * RATE - f.sum()
    bump = np.sin(np.linspace(0, np.pi, 26))
    f[18:44] += missing * bump / bump.sum()
    return f


def way(seen: float) -> tuple[str, tuple]:
    if abs(seen) < 0.05:
        return "stands still", GOLD
    if abs(abs(seen) - RATE / 2) < 0.3:
        return "jumps", GOLD
    return ("forwards", GREEN) if seen > 0 else ("backwards", RED)


def wheel_window(picture: Image.Image, turns: float, f: float, w: float, h: float) -> Image.Image:
    c = Canvas(w, h, PAPER)
    r = h / 2 - 5
    c.paste(turned(picture, turns), r + 7, h / 2)
    seen = sampling.alias(f, RATE)
    word, color = way(seen)
    x, g = w - 58, (h - 26) / 4
    dark = {GREEN: (20, 140, 70), RED: (206, 34, 34), GOLD: (176, 112, 0)}[color]
    gauge(c, x, g + 3, g, f, (0, 12, 5), INK, "real turns/s", f"{f:.1f}")
    gauge(c, x, 3 * g + 6, g, seen, (-5, 5, 5), dark, "looks like", f"{abs(seen):.1f}")
    c.text(x, h - 11, word, 17, dark, "mm", bold=True)
    return c.done()


def scope_window(turns: np.ndarray, f: np.ndarray, i: int, w: float, h: float) -> Image.Image:
    """Height of the red mark: the last 12 pictures as dots, the real turning and what the dots suggest."""
    c = Canvas(w, h, SCOPE)
    n = 12
    a = Axes(c, 6, 17, w - 12, h - 24, (0, n), (-1.12, 1.12))
    a.grid(range(n + 1), (-1, 0, 1))
    past = np.arange(i - n, i + 1)
    speed = f[past[:-1] % len(f)]
    real = turns[past[0] % len(f)] + np.concatenate([[0], np.cumsum(speed)]) / RATE
    fine = np.linspace(0, n, 900)
    c.line(a.points(fine, np.cos(2 * np.pi * np.interp(fine, np.arange(n + 1), real))), (62, 108, 142), 0.9)
    slow = real[0] + np.concatenate([[0], np.cumsum([sampling.alias(x, RATE) for x in speed])]) / RATE
    c.glow(a.points(fine, np.cos(2 * np.pi * np.interp(fine, np.arange(n + 1), slow))), GOLD, 1.3)
    for k, v in enumerate(np.cos(2 * np.pi * real)):
        c.disc(*a.at(k, v), 2.6, (255, 255, 255), GOLD, 0.7)
    c.text(7, 3, "height of the red mark: real", 9, BLUE)
    c.text(7 + c.width_of("height of the red mark: real  ", 9), 3, "and what 10 pictures a second show", 9, GOLD)
    return c.done()


def line_window(f: float, w: float, h: float) -> Image.Image:
    """The same as lines of a spectrum: the real one leaves the visible part, the seen one turns back at the edge."""
    c = Canvas(w, h, SCOPE)
    a = Axes(c, 8, 16, w - 16, h - 31, (0, 12), (0, 1))
    left, _ = a.at(5, 0)
    c.box(left, 16, a.x + a.w - left, a.h, (30, 26, 34))
    a.grid(range(13), ())
    for u in range(13):
        c.text(a.at(u, 0)[0], h - 8, str(u), 8.5, PALE, "mm")
    c.line([(left, 13), (left, 16 + a.h)], RED, 1.2)
    seen = abs(sampling.alias(f, RATE))
    x = a.at(f, 0)[0]
    c.line([(x, 16 + a.h), (x, 30)], (92, 150, 210), 1.4)
    c.disc(x, 28, 2.6, SCOPE, (112, 176, 255), 0.9)
    x = a.at(seen, 0)[0]
    c.glow([(x, 16 + a.h), (x, 23)], GOLD, 2)
    c.disc(x, 21, 3.2, GOLD)
    c.text(8, 3, "Hz: real", 9, BLUE)
    c.text(8 + c.width_of("Hz: real  ", 9), 3, "seen", 9, GOLD)
    c.text(left + 4, 3, "above 5: cannot be seen", 9, (244, 130, 124))
    return c.done()


def banner(results: dict) -> tuple[list, int]:
    f = speeds()
    turns = np.concatenate([[0], np.cumsum(f)[:-1]]) / RATE
    n = results["count"]
    base = Ostry(840, 280)
    tasks = [("notepad", "readme"), ("wave", "wheel.avi"), ("scope", "scope.exe"), ("chart", "spectrum")]
    base.taskbar(tasks, "10 fps", active=1)
    c = base.window(
        8, 10, 178, 236, "readme", "notepad", menu=["File", "Edit", "Help"], status="simulation, dsplab 1.0.0"
    )
    base.text(c.x + 8, c.y + 2, "DSP labs", "h1s", NAVY)
    base.lines(
        c.x + 9,
        c.y + 42,
        ["7 lab reports of 2024,", "checked in 2026:", f"{sum(n.values())} statements"],
        "lead",
        step=19,
    )
    for i, (word, color) in enumerate((("right", (0, 112, 48)), ("partly", (150, 92, 0)), ("wrong", (184, 16, 16)))):
        base.text(c.x + 9, c.y + 106 + 21 * i, f"{n[word]} {word}", "h2", color, size=18)
    mid = base.window(
        194, 6, 330, 242, "wheel.avi", "wave", status=["real time", "10 pictures a second, the same as this film"]
    )
    top = base.window(532, 6, 302, 124, "scope.exe", "scope", active=False)
    low = base.window(532, 134, 302, 114, "spectrum", "chart", active=False)
    picture = wheel(mid.h / 2 - 6)
    frames = []
    for i in range(len(f)):
        s = base.copy()
        for b, im in (
            (mid, wheel_window(picture, turns[i], f[i], mid.w, mid.h)),
            (top, scope_window(turns, f, i, top.w, top.h)),
            (low, line_window(f[i], low.w, low.h)),
        ):
            s.foto(Box(b.x, b.y, b.w, b.h), im)
        frames.append(s.gotowa())
    return frames, 1000 // RATE
