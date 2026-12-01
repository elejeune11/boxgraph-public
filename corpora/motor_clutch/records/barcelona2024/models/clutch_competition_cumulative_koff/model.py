# Variant of clutch_competition_viscous: the HAVDI off-rate is koffHAVDI times the integrin off-rate, which is
# itself koffRGD times the ref. S3 curve (k_off,HAVDI = koffHAVDI x koffRGD x curve), instead of koffHAVDI times
# the curve. Everything else is the printed model's code, loaded unchanged.
import importlib.util
import os

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clutch_competition_viscous", "model.py")
_spec = importlib.util.spec_from_file_location("barcelona2024_clutch_competition_viscous", _path)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    p = dict(inputs)
    p["koffHAVDI"] = inputs["koffHAVDI"] * inputs["koffRGD"]
    return _base.run(p, settings)
