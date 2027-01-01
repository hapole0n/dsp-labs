"""39 statements of the seven reports of 2024, each with a verdict and the numbers of its experiment.

A number can decide whether they are true. General sentences ("the method is useful") and some remarks on single
figures are left out. The words, the verdicts and the texts are in claims.json, the experiments in experiments.py.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from importlib.resources import files

from . import experiments

VERDICTS = {"right": "dobrze", "partly": "częściowo", "wrong": "źle"}
LABS = {
    "3": ("Basic signals", "Podstawowe sygnały", "25.03.2024"),
    "4": ("Autocorrelation and convolution", "Autokorelacja i splot", "07.04.2024"),
    "5": ("Smoothing filters", "Filtry wygładzające", "21.05.2024"),
    "6": ("Sampling", "Próbkowanie", "12.05.2024"),
    "7a": ("DFT, part 1", "DFT, część 1", "21.05.2024"),
    "7b": ("DFT, part 2", "DFT, część 2", "03.06.2024"),
    "8": ("FIR filters", "Filtry FIR", "10.06.2024"),
}


@dataclass(frozen=True)
class Claim:
    id: str
    verdict: str
    said: str  # words of the report, shortened with ..., additions in [ ]
    said_en: str
    found_en: str  # templates, the names in braces are numbers of the experiment
    found_pl: str
    experiment: str  # name of a function in experiments.py

    @property
    def lab(self) -> str:
        return self.id.split(".")[0]

    def run(self) -> dict:
        return getattr(experiments, self.experiment)()


def _load() -> list[Claim]:
    text = files("dsplab").joinpath("claims.json").read_text(encoding="utf-8")
    return [Claim(**row) for row in json.loads(text)]


CLAIMS = _load()


def _fill(template: str, numbers: dict) -> str:
    """Like str.format, which would read the dot in {a_0.01_noise_percent} as an attribute."""

    def value(match: re.Match) -> str:
        name, _, spec = match.group(1).partition(":")
        return format(numbers[name], spec)

    return re.sub(r"\{([^{}]+)\}", value, template)


def polish(text: str) -> str:
    """Decimal comma."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", text)


def found(claim: Claim, numbers: dict, language: str = "en") -> str:
    if language == "pl":
        return polish(_fill(claim.found_pl, numbers))
    return _fill(claim.found_en, numbers)


def run_all() -> dict[str, dict]:
    """The numbers of all experiments, in the order of the reports."""
    done = {name: getattr(experiments, name)() for name in dict.fromkeys(c.experiment for c in CLAIMS)}
    return {c.id: done[c.experiment] for c in CLAIMS}


def count() -> dict[str, int]:
    return {v: sum(c.verdict == v for c in CLAIMS) for v in VERDICTS}


def table(results: dict[str, dict], language: str = "en") -> str:
    """docs/claims.md or docs/claims.pl.md."""
    n = count()
    if language == "en":
        head = [
            f"# {len(CLAIMS)} statements of the reports, one by one",
            "",
            "[Polski](claims.pl.md), back to the [README](../README.md)",
            "",
            f"Each of them has an experiment: {n['right']} were right, {n['partly']} partly right, {n['wrong']} wrong. "
            "The words of the reports are translated, the original is in the Polish version. General sentences and "
            "some remarks on single figures are left out. A difference of 0 means below 1e-12. "
            "This file is written by `dsplab results`.",
            "",
            "**right**: the sentence is true, sometimes with a remark. **partly**: half of it is true, or it is true "
            "only under a condition that it does not name. **wrong**: the numbers say something else.",
        ]
        columns = "| | The report of 2024 | Verdict | The experiment |"
    else:
        head = [
            f"# {len(CLAIMS)} stwierdzeń ze sprawozdań, po kolei",
            "",
            "[English](claims.md), powrót do [README](../README.pl.md)",
            "",
            f"Każde ma swoje doświadczenie: {n['right']} było dobrych, {n['partly']} częściowo dobrych, a {n['wrong']} "
            "złych. Słowa ze sprawozdań są cytowane. Pominięto zdania ogólne i część uwag do pojedynczych wykresów. "
            "Różnica 0 oznacza wartość poniżej 1e-12. Ten plik zapisuje polecenie `dsplab results`.",
            "",
            "**dobrze**: zdanie jest prawdziwe, czasem z uwagą. **częściowo**: prawdziwa jest połowa zdania albo całe, "
            "ale tylko pod warunkiem, którego w nim nie ma. **źle**: liczby mówią co innego.",
        ]
        columns = "| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |"
    lines = head
    for lab, (en, pl, sent) in LABS.items():
        title, when = (en, "Report sent on") if language == "en" else (pl, "Sprawozdanie wysłane")
        lines += ["", f"## Lab {lab}: {title}", "", f"{when} {sent}.", ""]
        lines += [columns, "|---|---|---|---|"]
        for c in (c for c in CLAIMS if c.lab == lab):
            said = (c.said_en if language == "en" else c.said).replace("*", "\\*")
            verdict = c.verdict if language == "en" else VERDICTS[c.verdict]
            lines.append(f"| {c.id} | {said} | **{verdict}** | {found(c, results[c.id], language)} |")
    return "\n".join(lines) + "\n"
