# The constants P and r of Eq. 10 that the solid curve of Fig. 10 has: linear least squares of the read curve on
# Eq. 10 with s, Vhalf and S as printed (I = P r A(V) - P s B(V) is linear in P r and P).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_inap", Path(__file__).parent.parent / "inap_eq10" / "model.py")
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)


def run(inputs, settings):
    xs, ys = inputs["curve"]["x"], inputs["curve"]["y"]
    p = {**inputs, "P": 1.0}
    A = [E.value(V, {**p, "r": 1.0, "s": 0.0}) for V in xs]
    B = [E.value(V, {**p, "r": 0.0}) for V in xs]
    aa, ab, bb = sum(a * a for a in A), sum(a * b for a, b in zip(A, B)), sum(b * b for b in B)
    ay, by = sum(a * y for a, y in zip(A, ys)), sum(b * y for b, y in zip(B, ys))
    det = aa * bb - ab * ab
    Pr, P = (ay * bb - by * ab) / det, (aa * by - ab * ay) / det
    return {"P": P, "r": Pr / P}
