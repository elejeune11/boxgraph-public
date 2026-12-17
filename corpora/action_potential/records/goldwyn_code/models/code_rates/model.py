# Helper (our code): evaluates the released rate functions alpham ... betan of StochasticHH_ObjectOriented.py
# (lines 341-363) at V, by loading the released file with ../code_isi's loader (no fixes).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("code_isi_adapter", Path(__file__).resolve().parent.parent / "code_isi" / "model.py")
_isi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isi)

NAMES = {"alpha_m": "alpham", "beta_m": "betam", "alpha_h": "alphah", "beta_h": "betah",
         "alpha_n": "alphan", "beta_n": "betan"}


def run(inputs, settings):
    mod = _isi.load()
    V = float(inputs["V"])
    return {out: float(getattr(mod, fn)(V)) for out, fn in NAMES.items()}


def symbolic():
    import sympy as sp
    V = sp.symbols("V", real=True)
    return {"alpha_m": sp.Rational(1, 10) * (25 - V) / (sp.exp((25 - V) / 10) - 1),
            "beta_m": 4 * sp.exp(-V / 18),
            "alpha_h": sp.Rational(7, 100) * sp.exp(-V / 20),
            "beta_h": 1 / (sp.exp((30 - V) / 10) + 1),
            "alpha_n": sp.Rational(1, 100) * (10 - V) / (sp.exp((10 - V) / 10) - 1),
            "beta_n": sp.Rational(1, 8) * sp.exp(-V / 80)}
