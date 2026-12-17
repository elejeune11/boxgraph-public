import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    k_ours = R * inputs["T_ours"] / F * 1e3  # mV
    k_v1 = R * inputs["T_v1"] / F * 1e3
    na_i = inputs["Na_o"] * math.exp(-inputs["E_ours"] / k_ours)
    na_i_v1 = na_i + inputs["s"] * (inputs["c_v1"] - inputs["c_ours"])
    return {"E_v1": k_v1 * math.log(inputs["Na_o"] / na_i_v1)}


def symbolic():
    import sympy as sp
    E, T0, T1, c0, c1, s, No = sp.symbols("E_ours T_ours T_v1 c_ours c_v1 s Na_o", positive=True)
    k0 = 8.314462618 * T0 / 96485.33212 * 1000
    k1 = 8.314462618 * T1 / 96485.33212 * 1000
    nai = No * sp.exp(-E / k0) + s * (c1 - c0)
    return {"E_v1": k1 * sp.log(No / nai)}
