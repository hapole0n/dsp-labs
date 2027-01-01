"""Commands of the README."""

import pytest

from dsplab.cli import main


@pytest.mark.parametrize(
    ("f", "fs", "words"),
    [
        ("9", "10", "looks like 1 Hz, backwards"),
        ("10", "10", "stands still"),
        ("11", "10", "looks like 1 Hz, forwards"),
        ("5", "10", "cannot be seen"),
    ],
)
def test_alias(capsys, f, fs, words):
    main(["alias", f, fs])
    assert words in capsys.readouterr().out


def test_claims_of_one_lab(capsys):
    main(["claims", "7b.4"])
    out = capsys.readouterr().out
    assert "7b.4  WRONG" in out
    assert "0.0354" in out
    main(["claims", "7b.4", "--pl"])
    assert "0,0354" in capsys.readouterr().out


def test_unknown_claim():
    with pytest.raises(SystemExit, match=r"no statement 9\.9"):
        main(["claims", "9.9"])


def test_filter(capsys):
    main(["filter", "bandpass", "900", "1100", "--order", "200"])
    rows = [line.split() for line in capsys.readouterr().out.splitlines()]
    gain = {float(r[0]): float(r[3]) for r in rows}
    assert abs(gain[1000.0] - 1) < 0.001
    assert gain[500.0] < 0.01


@pytest.mark.parametrize("words", [["lowpass", "900", "1100"], ["highpass", "900", "--order", "37"]])
def test_filter_refuses(words):
    with pytest.raises(SystemExit):
        main(["filter", *words])


def test_results(tmp_path):
    main(["results", "--folder", str(tmp_path)])
    assert (tmp_path / "results.json").exists()
    assert (tmp_path / "docs" / "claims.pl.md").read_text(encoding="utf-8").startswith("# 39 stwierdzeń")
