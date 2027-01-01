"""The page in docs uses the same formula as the package. Needs node, otherwise it is skipped."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from dsplab.sampling import alias

APP = Path(__file__).parents[1] / "docs" / "app.js"
CASES = [(f / 10, fs) for f in range(0, 301, 7) for fs in (2, 7, 10, 24, 30)]


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_page_computes_the_same_alias():
    program = f"""
        const page = require({json.dumps(str(APP))});
        const cases = {json.dumps(CASES)};
        console.log(JSON.stringify({{
            wheel: cases.map(([f, fs]) => page.alias(f, fs)),
            spokes: cases.map(([f, fs]) => page.seenTurns(f, fs, 5)),
            words: ["1", "2", "5", "12", "22", "0.2"].map(page.polishTurns),
        }}));
    """
    seen = json.loads(subprocess.run(["node", "-e", program], capture_output=True, text=True, check=True).stdout)
    for (f, fs), wheel, spokes in zip(CASES, seen["wheel"], seen["spokes"], strict=True):
        assert abs(wheel - alias(f, fs)) < 1e-9
        assert abs(spokes - alias(5 * f, fs) / 5) < 1e-9
    assert seen["words"] == ["obrót", "obroty", "obrotów", "obrotów", "obroty", "obrotu"]


def test_the_page_loads_nothing_from_elsewhere():
    page = (APP.parent / "index.html").read_text(encoding="utf-8")
    assert '<script src="app.js">' in page
    assert "http" not in page.replace("http://www.w3.org/2000/svg", "").replace(
        "https://github.com/hapole0n/dsp-labs", ""
    )
