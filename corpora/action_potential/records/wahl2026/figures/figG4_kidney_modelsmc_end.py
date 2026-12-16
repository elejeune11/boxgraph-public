"""Fig. G-4 (page 32): reading figG4_kidney_modelsmc_end; method in _figG4.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_figG4", Path(__file__).with_name("_figG4.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_end(image, at, 'kidney', 'modelsmc')
