# How the regime of Eq. 9 (regime_eq9's rule) changes as I rises from I_lo to I_hi (Fig. 9, p. 16;
# Discussion, p. 19). I takes n_currents evenly spaced values, ends included; consecutive equal regimes
# are merged into one step of the sequence. Outputs:
#   range:    where limit-cycle oscillation occurs in [I_lo, I_hi] (the Fig. 9 caption's "goes in and out
#             of oscillation": present inside the range, absent at both ends)
#   sequence: whether the merged sequence is the one the Discussion prints: no oscillation, damped,
#             limit-cycle, damped, no oscillation
# Both are None if the rule cannot decide at any current of the sweep.
# lambdabar_N in s^-1 as listed, applied per ms (x 1e-3); the variant regime_sweep_eq9_ms applies it per ms.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("regime_eq9", os.path.join(_here, "..", "regime_eq9", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)

PRINTED_SEQUENCE = ["no oscillation", "damped oscillation", "limit-cycle oscillation", "damped oscillation",
                    "no oscillation"]


def sweep(inputs, factor, settings):
    p = {k: v for k, v in inputs.items() if k not in ("I_lo", "I_hi")}
    n = int(settings["n_currents"])
    lo, hi = inputs["I_lo"], inputs["I_hi"]
    labels = []
    for i in range(n):
        p["I"] = lo + (hi - lo) * i / (n - 1)
        labels.append(_base.regime(p, factor, settings))
    if any(x is None for x in labels):
        return {"range": None, "sequence": None}
    lc = [x == "limit-cycle oscillation" for x in labels]
    if not any(lc):
        rng = "no limit-cycle oscillation in the range"
    elif all(lc):
        rng = "limit-cycle oscillation throughout the range"
    elif not lc[0] and not lc[-1]:
        rng = "in and out of oscillation"
    elif lc[-1]:
        rng = "into oscillation only"
    else:
        rng = "out of oscillation only"
    merged = [x for i, x in enumerate(labels) if i == 0 or x != labels[i - 1]]
    seq = "as printed" if merged == PRINTED_SEQUENCE else "another sequence"
    return {"range": rng, "sequence": seq}


def run(inputs, settings):
    return sweep(inputs, 1e-3, settings)
