"""Smooth drawings for the inside of the windows, and the parts that several films share: a wheel, a gauge, a scope."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "style"))

import numpy as np
from okna import FONTS
from PIL import Image, ImageDraw, ImageFont

Color = tuple[int, int, int]
SCOPE, GRID = (8, 20, 28), (30, 62, 72)
GREEN, GOLD, RED, BLUE = (70, 226, 130), (250, 186, 56), (238, 74, 66), (112, 176, 255)
PAPER, INK, PALE = (247, 246, 240), (24, 28, 40), (150, 156, 168)
FINE = 2  # drawn this many times larger, then made smaller: smooth edges


class Canvas:
    """A picture of w x h units. One unit is two pixels of the finished film, as in tools/style/okna.py."""

    def __init__(self, w: float, h: float, back: Color = SCOPE):
        self.w, self.h = w, h
        self.k = 2 * FINE
        self.im = Image.new("RGB", (round(w * self.k), round(h * self.k)), back)
        self.d = ImageDraw.Draw(self.im)

    def _p(self, points) -> list[tuple[float, float]]:
        return [(float(x) * self.k, float(y) * self.k) for x, y in points]

    def line(self, points, color: Color, width: float = 1) -> None:
        self.d.line(self._p(points), fill=color, width=max(1, round(width * self.k)), joint="curve")

    def glow(self, points, color: Color, width: float = 1.2) -> None:
        dark = tuple(int(0.35 * c + 0.65 * b) for c, b in zip(color, SCOPE, strict=True))
        self.line(points, dark, width * 2.6)
        self.line(points, color, width)

    def dashed(self, a, b, color: Color, width: float = 0.6, step: float = 3) -> None:
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.hypot(*(b - a)) / step))
        for i in range(0, n, 2):
            self.line([a + (b - a) * i / n, a + (b - a) * min(i + 1, n) / n], color, width)

    def disc(
        self, x: float, y: float, r: float, fill: Color | None, edge: Color | None = None, width: float = 1
    ) -> None:
        box = self._p([(x - r, y - r), (x + r, y + r)])
        self.d.ellipse([*box[0], *box[1]], fill=fill, outline=edge, width=round(width * self.k))

    def box(
        self, x: float, y: float, w: float, h: float, fill: Color | None, edge: Color | None = None, r: float = 0
    ) -> None:
        a, b = self._p([(x, y), (x + w, y + h)])
        self.d.rounded_rectangle([*a, *b], radius=r * self.k, fill=fill, outline=edge, width=self.k)

    def polygon(self, points, fill: Color) -> None:
        self.d.polygon(self._p(points), fill=fill)

    def text(
        self, x: float, y: float, words: str, size: float = 9, color: Color = PAPER, anchor: str = "la", bold=False
    ):
        self.d.text((x * self.k, y * self.k), words, font=face(round(size * self.k), bold), fill=color, anchor=anchor)

    def width_of(self, words: str, size: float, bold=False) -> float:
        return face(round(size * self.k), bold).getlength(words) / self.k

    def paste(self, picture: Image.Image, x: float, y: float) -> None:
        """A picture with transparency, its middle at (x, y), drawn at the same fine scale."""
        at = (round(x * self.k - picture.width / 2), round(y * self.k - picture.height / 2))
        self.im.paste(picture, at, picture)

    def done(self) -> Image.Image:
        return self.im.resize((round(2 * self.w), round(2 * self.h)), Image.LANCZOS)


_faces: dict = {}


def face(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if (size, bold) not in _faces:
        name = f"LiberationSans-{'Bold' if bold else 'Regular'}.ttf"
        _faces[size, bold] = ImageFont.truetype(str(FONTS / name), size)
    return _faces[size, bold]


class Axes:
    """Turns numbers into places on a canvas."""

    def __init__(self, c: Canvas, x: float, y: float, w: float, h: float, xs: tuple, ys: tuple):
        self.c, self.x, self.y, self.w, self.h, self.xs, self.ys = c, x, y, w, h, xs, ys

    def at(self, u, v):
        px = self.x + (np.asarray(u, float) - self.xs[0]) / (self.xs[1] - self.xs[0]) * self.w
        py = self.y + self.h - (np.asarray(v, float) - self.ys[0]) / (self.ys[1] - self.ys[0]) * self.h
        return px, np.clip(py, self.y, self.y + self.h)

    def points(self, u, v) -> list[tuple[float, float]]:
        return list(zip(*(np.broadcast_arrays(*self.at(u, v))), strict=True))

    def grid(self, us, vs, color: Color = GRID) -> None:
        for u in us:
            x, _ = self.at(u, self.ys[0])
            self.c.line([(x, self.y), (x, self.y + self.h)], color, 0.4)
        for v in vs:
            _, y = self.at(self.xs[0], v)
            self.c.line([(self.x, y), (self.x + self.w, y)], color, 0.4)


def wheel(radius: float) -> Image.Image:
    """A tyre with a cebularz, the onion flatbread of Lublin, as the hub cap, and one red mark.

    Nothing on it repeats: with five equal spokes the picture would already be the same after a fifth of a turn.
    """
    scale = 2 * 2 * FINE
    n = round(2 * radius * scale)
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = n / 2
    rng = np.random.default_rng(7)

    def ring(r: float, color, edge=None, width=0) -> None:
        r *= m
        d.ellipse([m - r, m - r, m + r, m + r], fill=color, outline=edge, width=width)

    ring(0.995, (24, 26, 32))
    ring(0.97, (44, 47, 56))
    ring(0.90, (30, 32, 39))
    ring(0.745, (208, 212, 220))
    ring(0.70, (150, 156, 168))
    # baked dough: brown at the edge, lighter in the middle
    for i in range(24):
        q = i / 23
        ring(0.68 - 0.30 * q, tuple(int(a + (b - a) * q) for a, b in zip((186, 108, 34), (240, 190, 96), strict=True)))
    for _ in range(95):  # onion
        r, a = 0.52 * np.sqrt(rng.random()), 2 * np.pi * rng.random()
        x, y, s = m + r * m * np.cos(a), m + r * m * np.sin(a), m * rng.uniform(0.035, 0.085)
        turn = rng.uniform(0, 360)
        color = [(255, 246, 214), (250, 226, 160), (226, 168, 84), (255, 238, 196)][rng.integers(4)]
        d.arc(
            [x - s, y - s, x + s, y + s], turn, turn + rng.uniform(90, 200), fill=color, width=max(2, round(0.022 * m))
        )
    for _ in range(170):  # poppy seeds
        r, a = 0.58 * np.sqrt(rng.random()), 2 * np.pi * rng.random()
        x, y, s = m + r * m * np.cos(a), m + r * m * np.sin(a), 0.0085 * m
        d.ellipse([x - s, y - s, x + s, y + s], fill=(52, 40, 52))
    # the mark: from the tyre to the middle, pointing up at angle 0
    d.polygon(
        [(m - 0.075 * m, 0.045 * m), (m + 0.075 * m, 0.045 * m), (m + 0.03 * m, 0.72 * m), (m - 0.03 * m, 0.72 * m)],
        fill=(230, 34, 34),
    )
    ring(0.075, (196, 200, 208))
    ring(0.045, (110, 114, 124))
    return im.resize((n // 2, n // 2), Image.LANCZOS)


def turned(picture: Image.Image, turns: float) -> Image.Image:
    """Clockwise by a number of turns."""
    return picture.rotate(-360 * turns, Image.BICUBIC)


def gauge(
    c: Canvas, x: float, y: float, r: float, value: float, scale: tuple, color: Color, label: str, number: str
) -> None:
    """A round instrument with a needle, 270 degrees. scale: lowest value, highest value, step of the numbers."""
    lo, hi, step = scale
    c.disc(x, y, r, (70, 74, 86))
    c.disc(x, y, r * 0.95, (252, 252, 248))

    def spot(v: float, q: float) -> tuple[float, float]:
        a = np.radians(-225 + 270 * (v - lo) / (hi - lo))
        return x + q * r * np.cos(a), y + q * r * np.sin(a)

    for v in range(lo, hi + 1):
        printed = v % step == 0
        c.line([spot(v, 0.9), spot(v, 0.74 if printed else 0.8)], INK, 0.9 if printed else 0.5)
        if printed:
            c.text(*spot(v, 0.57), f"{v}", r * 0.2, INK, "mm")
    c.text(x, y - r * 0.27, label, r * 0.19, (96, 100, 112), "mm")
    c.line([spot(value, -0.16), spot(value, 0.82)], color, 1.8)
    c.disc(x, y, r * 0.085, INK)
    c.text(x, y + r * 0.66, number, r * 0.38, color, "mm", bold=True)
