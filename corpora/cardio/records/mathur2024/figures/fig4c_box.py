"""Fig 4C (PDF p. 11): 'Oxygen Delivery' box plot (whisker ends, quartiles, median). Read by _fig4.py; only tick labels typed in."""
import importlib.util
from pathlib import Path

XL = ["-0.25", "0.00", "0.25", "0.50", "0.75", "1.00"]
YL = ["0.0", "0.5", "1.0", "1.5", "2.0", "2.5", "3.0"]


def read(image, at):
    spec = importlib.util.spec_from_file_location("mathur2024_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_box(image, XL, YL)
