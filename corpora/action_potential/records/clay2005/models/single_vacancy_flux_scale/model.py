# The constant a of single_vacancy_flux that fits a current-voltage curve best (linear least squares, no intercept).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_single_vacancy_flux", Path(__file__).parent.parent / "single_vacancy_flux" / "model.py")
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def run(inputs, settings):
    xs, ys = inputs["curve"]["x"], inputs["curve"]["y"]
    f = [F.run({**inputs, "a": 1.0, "V": V}, {})["I"] for V in xs]
    return {"a": sum(u * y for u, y in zip(f, ys)) / sum(u * u for u in f)}
