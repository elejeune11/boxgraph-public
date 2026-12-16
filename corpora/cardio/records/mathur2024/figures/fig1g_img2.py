"""Fig 1G (PDF p. 4): violin of Image # 2 (orange, middle): its left end and median line. Read by _fig1g.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("mathur2024_fig1g", Path(__file__).with_name("_fig1g.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_violin(image, 1)
