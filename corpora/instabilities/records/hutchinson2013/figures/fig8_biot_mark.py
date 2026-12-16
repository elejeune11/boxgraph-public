"""Fig. 8 (p. 12): the horizontal mark labelled "Biot surface wrinkling condition".

The mark is drawn as two thin parallel lines; _marks.py reads the pair's midpoint with an interval
spanning both lines. Panel spec "fig8marks" in _panels.py; the pair is looked for within 0.08 of 3.33.
"""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_marks").read_mark(image, at, _load("_panels").spec("fig8marks"), 3.33)
