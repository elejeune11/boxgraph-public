"""Fig. 2F (PDF p. 3): the nonbinding gel (black squares), plasticity against stress, with error bars."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_fig2f", Path(__file__).with_name("_fig2f.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, "black")
