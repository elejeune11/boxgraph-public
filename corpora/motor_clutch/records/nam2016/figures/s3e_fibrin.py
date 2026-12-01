"""Supp. Fig. S3E, the solid purple line (fibrin gel creep data), mostly under the dashes.
Axis calibration: x from its tick marks, valued [0, 500, 1000] (the axis is labelled "Stress(Pa)" but
the curves are creep strain against time in s; see the record's question q_s3_xlabel); y from its tick
marks, valued [0.0, 0.5, 1.0]. The seed is a pixel on the chosen line, from which it is traced both
ways. See _kit.py for the method."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

PALETTE = {'axis': (0, 0, 0), 'data': (112, 0, 144), 'model': (0, 128, 0)}
SEED = (1000, 197)


def read(image, at):
    return K.curve_panel(image, PALETTE, 'data', [0, 500, 1000], [0.0, 0.5, 1.0], at, SEED, tol=60, occluders=('model',))
