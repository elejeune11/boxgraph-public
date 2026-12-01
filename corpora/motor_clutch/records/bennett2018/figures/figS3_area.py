"""SI Fig. S3, the two bars: 1 DOPC (blue), 2 LysoPC (red), with SD bars. Method in _kit.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read(image, at):
    # the SI panels are drawn with lines about twice as thick as the article's (24 px at 1200 dpi): the
    # kit's size scale s is set to 8 so ticks and caps of that thickness are recognised
    ax = K.calibrate(image, [0, 100, 200, 300, 400, 500, 600], s=8.0)
    return K.read_bars(image, ax, s=8.0)
