"""Diagnostic only, not used by any reading in figures.yaml: a reading that raises with the frame,
the tick marks and the main colours it finds in a crop (see _draux.probe), so that a new crop can
be checked through the validator's error message."""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("draux2026_shared", Path(__file__).with_name("_draux.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    _mod().probe(image)
