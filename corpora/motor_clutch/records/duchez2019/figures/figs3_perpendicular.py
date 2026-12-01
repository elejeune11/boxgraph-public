"""Fig. S3 (PDF p. 18): BJ-5ta FMI perpendicular to the gradient (stippled bars). See _figs3.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_figs3", Path(__file__).with_name("_figs3.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_series(image, 1)
