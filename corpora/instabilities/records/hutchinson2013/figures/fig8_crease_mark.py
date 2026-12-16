"""Fig. 8 (p. 12): the horizontal mark labelled "surface creasing condition".

Drawn as two thin parallel lines, read like fig8_biot_mark (_marks.py). The (r_S)_C curve crosses
the mark near 1/mu_R = 1.9, so it is read only left of that. The pair is looked for within 0.08 of 2.36.
"""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_marks").read_mark(image, at, _load("_panels").spec("fig8marks"), 2.36)
