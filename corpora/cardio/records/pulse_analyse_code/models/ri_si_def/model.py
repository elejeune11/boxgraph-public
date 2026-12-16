# Port (our code) of the reflection and stiffness indices of archive/PulseAnalyse10.m,
# calc_stiffness_inds: delta_t = t(dia) - t(s) (line 1742), SI = ht / delta_t (line 1745),
# RI = (x(dia) - x(f1)) / (x(s) - x(f1)) (line 1759), x being the analysed wave.


def run(inputs, settings):
    return {"RI": (inputs["xdia"] - inputs["xf1"]) / (inputs["xs"] - inputs["xf1"]),
            "SI": inputs["ht"] / (inputs["tdia"] - inputs["ts"])}


def symbolic():
    import sympy as sp
    xdia, xf1, xs, ht, tdia, ts = sp.symbols("xdia xf1 xs ht tdia ts", real=True)
    return {"RI": (xdia - xf1) / (xs - xf1), "SI": ht / (tdia - ts)}
