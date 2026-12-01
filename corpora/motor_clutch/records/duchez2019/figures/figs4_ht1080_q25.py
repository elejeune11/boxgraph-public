"""Fig. S4 (HT1080) (PDF p. 19): HT1080 speed on the soft, medium and stiff regions, lower quartile (bottom edge of each box) of each notched box. See _boxstats.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_boxstats", Path(__file__).with_name("_boxstats.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_stat(image, ['0.6', '0.5', '0.4', '0.3', '0.2', '0.1', '0'], 3, 'q25')
