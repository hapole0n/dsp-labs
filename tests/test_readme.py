"""The numbers of the README come from results.json, in both languages."""

import json
import re
from pathlib import Path

import pytest
from test_claims import READINGS

from dsplab import claims, fourier

ROOT = Path(__file__).parents[1]
RESULTS = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
VALUES = [abs(v) for numbers in RESULTS["claims"].values() for v in numbers.values()]
# settings of the tasks and values read from the old figures, not results
GIVEN = {"0.9", "0.1", "0.2", "0.3", "0.203", "0.01", "0.14", "94.5", "0.0352", "0.0176", "0.0088", "1.6"}


def prose(name: str) -> str:
    """The text without code, links and versions, with decimal points in both languages."""
    text = (ROOT / name).read_text(encoding="utf-8")
    text = re.sub(r"```.*?```|`[^`]*`|\]\([^)]*\)|dsplab [\d.]+|Python[- ][\d.]+\+?", " ", text, flags=re.S)
    return re.sub(r"(?<=\d),(?=\d)", ".", text) if name == "README.pl.md" else text


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_every_decimal_number_is_a_result(name):
    for number in re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])", prose(name)):
        digits = len(number.split(".")[1])
        assert number in GIVEN or any(f"{v:.{digits}f}" == number for v in VALUES), number


@pytest.mark.parametrize("name", ["README.md", "README.pl.md", "docs/claims.md", "docs/claims.pl.md"])
def test_links_inside_the_repository(name):
    page = ROOT / name
    for link in re.findall(r"\]\((?!http)([^)#]+)", page.read_text(encoding="utf-8")):
        assert (page.parent / link).exists(), link


def test_both_languages_have_the_same_numbers():
    english, polish = (sorted(re.findall(r"\d+(?:\.\d+)?", prose(n))) for n in ("README.md", "README.pl.md"))
    assert english == polish


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_whole_numbers(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    n = claims.count()
    c = RESULTS["claims"]
    slow, fast = fourier.multiplications(1024)
    expected = [
        len(claims.CLAIMS),
        n["right"],
        n["partly"],
        n["wrong"],
        len(READINGS),
        len(list((ROOT / "coursework").rglob("*.png"))),
        c["4.9"]["length"],
        round(c["8.3"]["band_900_1100_gain"]),
        round(c["8.3"]["band_1100_1300_gain"]),
        round(c["8.3"]["band_900_1300_gain_million"]),
        abs(c["8.3"]["all_bands_stop_db"]),
        c["8.4"]["shortest_filter"],
        c["8.4"]["longest_filter"],
        slow,
        fast,
    ]
    for value in expected:
        assert re.search(rf"(?<![\d.]){value}(?![\d.]*\d)", text), value
