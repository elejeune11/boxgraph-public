# Adapter (our code): returns the code's own example pressure pulse wave, the signal that
# PulseAnalyse.m's basic_example_S('pressure') returns (lines 157-160), read from the released file
# in $BOXGRAPH_SOURCE. Nothing is computed: the values are the code's, the time axis is (i-1)/S.fs.
import os
import re
from pathlib import Path

MARK = "simulated carotid pressure pulse wave"


def _values(path):
    lines = path.read_text(encoding="latin-1").splitlines()
    for i, line in enumerate(lines):
        if MARK in line:
            m = re.search(r"S\.v\s*=\s*\[(.*)\]", lines[i + 1])
            return [float(x) for x in m.group(1).split(";") if x.strip()]
    raise ValueError("example pressure wave not found in PulseAnalyse.m")


def run(inputs, settings):
    v = _values(Path(os.environ["BOXGRAPH_SOURCE"]) / "PulseAnalyse.m")
    fs = inputs["fs"]
    return {"P": {"x": [i / fs for i in range(len(v))], "y": v}}
