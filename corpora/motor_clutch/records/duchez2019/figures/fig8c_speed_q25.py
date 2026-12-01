"""Fig. 8C (PDF p. 10): U87 speed, DMSO control (1) and CK-666 (2), lower quartile (bottom edge of each box) of each notched box. See _boxstats.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_boxstats", Path(__file__).with_name("_boxstats.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_stat(image, ['1.2', '1.0', '0.8', '0.6', '0.4', '0.2', None], 2, 'q25')
