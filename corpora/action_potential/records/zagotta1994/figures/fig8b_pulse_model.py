"""Not used by figures.yaml. An attempt to read the lower (pulse) model curve of Fig. 8 B between
the data columns: there the curve is covered by the caps of the neighbouring open circles' error
bars (the circles sit on the curve 70 px apart and the caps are about 60 px wide), so the
bottom-most ink run was often a cap, not the curve. Kept only as the record of why the curve was
left out (figures.md)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig8b", Path(__file__).with_name("_fig8b.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.pulse_curve(image, at)
