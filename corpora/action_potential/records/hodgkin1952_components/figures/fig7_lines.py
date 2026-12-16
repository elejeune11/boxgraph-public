"""Fig. 7, the drawn lines and curves, read at the same printed V positions:
A and D are straight lines fitted through the centre of their ink; B, C and alpha are
traced from a seed on each where it stands apart from the others (near -62 mV for B and C)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

LINES = {"A": ((162, 2312), (1581, 19)), "D": ((175, 1932), (1100, 1866))}
# curve -> [(seed, lowest x, highest x)]: B is traced from two seeds, because a trace carried
# through its crossing with the V axis and line D near -50 mV runs on along them
TRACE_SEEDS = {"B": [((800, 1906), -200, -55), ((1447, 1684), -45, 100)],
               "C": [((800, 1977), -200, 100)]}


def reader(which):
    def read(image, at):
        fr, cal = F.setup(image)
        xs = [float(a) for a in at]
        if which in LINES:
            p0, p1 = LINES[which]
            line = H.fit_line(fr, p0, p1, band=10, max_run=20)
            return H.finish(fr, H.line_reading(cal, line, xs, "line " + which))
        out = []
        for seed, lo, hi in TRACE_SEEDS[which]:
            out += H.trace_reading(cal, fr, seed, [x for x in xs if lo <= x <= hi], "curve " + which, max_gap=12)
        return H.finish(fr, sorted(out, key=lambda o: o["x"]))
    return read
