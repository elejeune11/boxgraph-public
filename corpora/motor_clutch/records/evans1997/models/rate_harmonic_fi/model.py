# Eq. 13 (p. 7) solved for the loading rate at a given strength f*:
#   rf = [nu/nu0]_f* / [d ln nu/df]_f*,
# with nu from Eq. 9 (model offrate_harmonic, constant-damping barrier width) at f* + fi.
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_harmonic", Path(__file__).resolve().parent.parent / "offrate_harmonic" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def _lnnu(f, Eb):
    return math.log(_law.run({"f": f, "Eb": Eb}, {})["nu_ratio"])


def run(inputs, settings):
    Eb, fi = inputs["Eb"], inputs["fi"]
    f = math.exp(inputs["ln_fstar"]) + fi
    h = 1e-5 * f
    dln = (_lnnu(f + h, Eb) - _lnnu(f - h, Eb)) / (2 * h)
    return {"ln_rf": _lnnu(f, Eb) - math.log(dln)}
