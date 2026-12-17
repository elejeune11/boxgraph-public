"""Table D6 claims (p. 11): which model has the lowest error in a protocol column, and whether the
literature model with the highest error is one of the Hodgkin-Huxley-style models (p. 10)."""

NAMES = {
    "e_new": "New model",
    "e_wang": "Wang et al. (1997)",
    "e_diveroli": "Di Veroli et al. (2013)",
    "e_mazhari": "Mazhari et al. (2001)",
    "e_tentusscher": "Ten Tusscher et al. (2004)",
    "e_zeng": "Zeng et al. (1995)",
}


def run(inputs, settings):
    hh = set(settings.get("hh_style", ["Ten Tusscher et al. (2004)", "Zeng et al. (1995)"]))
    errs = {NAMES[k]: inputs[k] for k in NAMES}
    lo = min(errs.values())
    best = [n for n, e in errs.items() if e == lo]
    lit = {n: e for n, e in errs.items() if n != "New model"}
    hi = max(lit.values())
    worst = [n for n, e in lit.items() if e == hi]
    structures = {"Hodgkin-Huxley" if n in hh else "Markov" for n in worst}
    return {"best": best[0] if len(best) == 1 else None,
            "worst_structure": structures.pop() if len(structures) == 1 else None}
