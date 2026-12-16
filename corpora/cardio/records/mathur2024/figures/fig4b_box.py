"""Fig 4B (PDF p. 11): 'Vascular Oxygen' box plot (whisker ends, quartiles, median). Read by _fig4.py; only tick labels typed in."""
import importlib.util
from pathlib import Path

XL = ["0.0", "0.5", "1.0"]
YL = ["0.00", "0.25", "0.50", "0.75", "1.00", "1.25", "1.50", "1.75"]


def read(image, at):
    spec = importlib.util.spec_from_file_location("mathur2024_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_box(image, XL, YL)
