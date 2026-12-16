"""Fig. 5: the circles of the upper curve after repolarization at 0.32 msec (the circles of
fig5_upper that lie right of the highest one, i.e. on the falling side)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    pts = [p for p in F.read_branch(image, "upper") if p.get("y") is not None]
    top = max(pts, key=lambda p: p["y"])
    return [p for p in pts if p["x"] > top["x"]]
