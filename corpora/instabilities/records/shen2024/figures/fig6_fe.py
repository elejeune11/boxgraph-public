"""Fig. 6: the hollow black squares, 'FE (sinusoidal)': the FE supercritical/subcritical transition.
Reading in _shen.py (fig6_fe)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig6_fe(image)
