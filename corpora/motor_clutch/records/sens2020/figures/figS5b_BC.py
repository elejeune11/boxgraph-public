"""Fig. S5(b): the long-dashed black curve from v_stick (steady crawling of type B-C). Calibration in figS5b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS5b", os.path.join(os.path.dirname(__file__), "figS5b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, [(175.0, 120.0)], dashed=True)
