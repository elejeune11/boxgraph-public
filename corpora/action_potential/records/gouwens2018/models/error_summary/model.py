def _quantile(v, q):
    v = sorted(v)
    pos = q * (len(v) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def run(inputs, settings):
    e = list(inputs["E"]["y"])
    return {"E_min": min(e), "E_max": max(e), "E_median": _quantile(e, 0.5),
            "E_q1": _quantile(e, 0.25), "E_q3": _quantile(e, 0.75), "n": float(len(e))}
