# Q_j = delta I_j / k_j (SI p. 32): delta I_j = Q_j k_j. pC / ms = nA = 1000 pA.
# k_j = 1/tau_j: 1/ms -> 1/s is x1000. b_s = 1/(1/b_s). a_v = (a_v/b_v) b_v.


def run(inputs, settings):
    k1_per_ms = 1.0 / inputs["tau1"]
    k2_per_ms = 1.0 / inputs["tau2"]
    return {
        "dI1": 1000.0 * inputs["Q1"] * k1_per_ms,
        "k1": 1000.0 * k1_per_ms,
        "dI2": 1000.0 * inputs["Q2"] * k2_per_ms,
        "k2": 1000.0 * k2_per_ms,
        "b_s": 1.0 / inputs["inv_bs"],
        "a_v": inputs["av_over_bv"] * inputs["b_v"],
    }


def symbolic():
    import sympy as sp
    Q1, Q2, tau1, tau2, inv_bs, r, bv = sp.symbols("Q1 Q2 tau1 tau2 inv_bs av_over_bv b_v")
    return {"dI1": 1000 * Q1 / tau1, "k1": 1000 / tau1, "dI2": 1000 * Q2 / tau2, "k2": 1000 / tau2,
            "b_s": 1 / inv_bs, "a_v": r * bv}
