"""The table of statements: the numbers in the files are the numbers that the code gives now."""

import json
import re
from pathlib import Path

import pytest

from dsplab import claims

ROOT = Path(__file__).parents[1]
STORED = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def fresh():
    return claims.run_all()


def test_results_file_is_what_the_code_gives(fresh):
    assert list(STORED["claims"]) == [c.id for c in claims.CLAIMS]
    for number, stored in STORED["claims"].items():
        assert stored.keys() == fresh[number].keys()
        for name, value in stored.items():
            # the fourth digit may differ on another machine, a 0 has to stay a 0
            limit = (0.03 if value > 1e6 else 2e-3) * abs(value)
            assert abs(fresh[number][name] - value) <= limit, f"{number} {name}"


def test_tables_are_what_the_code_writes():
    for language, name in (("en", "claims.md"), ("pl", "claims.pl.md")):
        assert (ROOT / "docs" / name).read_text(encoding="utf-8") == claims.table(STORED["claims"], language)


def test_count_of_verdicts():
    assert STORED["count"] == claims.count()
    assert sum(claims.count().values()) == len(claims.CLAIMS) == len({c.id for c in claims.CLAIMS})


def test_both_languages_show_the_same_numbers(fresh):
    """Every number of the English text is in the Polish one, with a comma instead of the dot."""
    for c in claims.CLAIMS:
        english = re.findall(r"(?<![\w.])-?\d+(?:[.,]\d+)*", claims.found(c, fresh[c.id], "en"))
        polish = claims.found(c, fresh[c.id], "pl")
        for number in english:
            assert claims.polish(number) in polish, f"{c.id}: {number}"


# what can be read in the reports of 2024: printed values and the figures in coursework/
READINGS = [
    ("3.5", "energy", 10.67, 0.005),
    ("3.6", "power_2024", 0.14, 0.005),
    ("4.6", "lowest_bin", 220, 5),
    ("6.4", "phase_90", 0.71, 0.01),
    ("6.4", "phase_30", 0.97, 0.01),
    ("6.4", "five_and_five_90", 1.0, 0.01),
    ("6.4", "five_and_five_30", 1.87, 0.02),
    ("7a.2", "duty_20_first_harmonic", 0.375, 0.005),
    ("7a.2", "duty_70_first_harmonic", 0.515, 0.005),
    ("7b.4", "rectangular_50_width", 0.035156, 0.0005),
    ("7b.4", "rectangular_100_width", 0.017578, 0.0005),
    ("7b.4", "rectangular_200_width", 0.0087891, 0.0005),
    ("7b.4", "rectangular_50_side_lobe_db", -13.3, 0.11),
    ("8.3", "band_900_1100_gain", 317, 3),
    ("8.3", "band_1100_1300_gain", 290, 3),
    ("8.3", "band_900_1300_gain", 9.45e7, 2e6),
]


@pytest.mark.parametrize(("number", "name", "read", "limit"), READINGS)
def test_the_package_repeats_the_figures_of_2024(fresh, number, name, read, limit):
    assert abs(fresh[number][name] - read) <= limit
