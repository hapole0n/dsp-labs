"""Draws every picture of the README. All curves are computed by the package.

    pip install -e ".[pictures]"
    python tools/make_assets.py                # everything
    python tools/make_assets.py banner lab4    # some of them
    python tools/make_assets.py --films out    # the moving pictures also as mp4 (needs ffmpeg)

The drawing kit in tools/style draws windows of a 1995 desktop without antialiasing. The contents are smooth.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "style")]

import charts  # noqa: E402
import films  # noqa: E402
import wheel_film  # noqa: E402
from ostre import zapisz  # noqa: E402

OUT = ROOT / "docs" / "assets"
FILMS: list[Path] = []  # folder for the films in mp4, set by --films
RESULTS = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))


def save(name: str, frames: list, ms: int, quality: int = 80) -> None:
    """An animated WebP for the README and, with --films, the same film as mp4."""
    size = zapisz(frames, OUT / f"{name}.webp", ms, quality=quality)
    print(f"{name}.webp {len(frames)} frames, {len(frames) * ms / 1000:.0f} s, {size / 1e6:.2f} MB", flush=True)
    for folder in FILMS:
        h, w = frames[0].shape[:2]
        command = (
            f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {1000 / ms} -i - -an -c:v libx264 -crf 18"
        )
        command += f" -pix_fmt yuv420p -map_metadata -1 -movflags +faststart {folder / name}.mp4"
        subprocess.run(command.split(), input=b"".join(f.tobytes() for f in frames), check=True)


MOVING = {
    "banner": lambda: wheel_film.banner(RESULTS),
    "window": lambda: films.window(RESULTS),
    "filter": films.filters,
    "convolution": films.convolution,
    "harmonics": films.harmonics,
    "butterfly": films.butterfly,
}
STILL = {"lab3": charts.lab3, "lab4": charts.lab4, "lab5": charts.lab5, "lab6": charts.lab6, "lab7a": charts.lab7a}
STILL |= {"lab7b": charts.lab7b, "lab8": charts.lab8}


def main() -> None:
    words = sys.argv[1:]
    if "--films" in words:
        i = words.index("--films")
        FILMS.append(Path(words[i + 1]))
        FILMS[0].mkdir(parents=True, exist_ok=True)
        del words[i : i + 2]
    unknown = [w for w in words if w not in MOVING | STILL]
    if unknown:
        sys.exit(f"no picture {', '.join(unknown)}, there are {', '.join(MOVING | STILL)}")
    for name in words or MOVING | STILL:
        if name in MOVING:
            save(name, *MOVING[name]())
        else:
            STILL[name](OUT / f"{name}.png")
            print(f"{name}.png", flush=True)


if __name__ == "__main__":
    main()
