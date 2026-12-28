# pp. 538-540: the potassium terms of the linearized eqns. (35) and (36) for small displacements
# from rest. With deltaI_K = gK n0^4 dV - 4 gK n0^3 V_K dn and
#   (p + alpha_n + beta_n) dn = [(1 - n0) dalpha_n/dV - n0 dbeta_n/dV] dV        (36),
# the potassium current of 1 cm2 behaves as an instantaneous conductance g_i = gK n0^4 in parallel
# with a branch whose admittance is A c / (p + c), A = 4 gK n0^3 (-V_K) [(1 - n0) a' - n0 b'] / c,
# c = phi (alpha_n + beta_n). Written as the paper's circuit, "a resistance of R_s in series with an
# inductance which is shunted by a resistance of R_p" (p. 540), its impedance (p + c) / (g_i p +
# (g_i + A) c) gives R_s = 1/(g_i + A), R_s + R_p = 1/g_i and L = R_s R_p / ((R_s + R_p) c).
# The rate derivatives are those of eqns. (12) and (13) at V = 0; rates are scaled by
# phi = Q10^((T - T_ref)/10), T_ref being the temperature the rate constants are stated for
# (p. 519). Port units: gK mS/cm2, V_K mV, R ohm*cm2, L H*cm2, T and T_ref degC.
import math


def run(inputs, settings):
    gK, VK = inputs["gK"], inputs["VK"]

    def an(V):
        return 0.01 * (V + 10) / math.expm1((V + 10) / 10)

    def bn(V):
        return 0.125 * math.exp(V / 80)
    h = 1e-4
    da = (an(h) - an(-h)) / (2 * h)              # 1/(msec mV)
    db = (bn(h) - bn(-h)) / (2 * h)
    a0, b0 = an(0.0), bn(0.0)
    n0 = a0 / (a0 + b0)
    phi = inputs["Q10"] ** ((inputs["T"] - inputs["T_ref"]) / 10)
    c = phi * (a0 + b0)                          # 1/msec
    gi = gK * n0 ** 4                            # mS/cm2
    A = 4 * gK * n0 ** 3 * (-VK) * ((1 - n0) * da - n0 * db) / (a0 + b0)   # mS/cm2
    Rs = 1e3 / (gi + A)                          # ohm cm2
    Rtot = 1e3 / gi
    Rp = Rtot - Rs
    L = Rs * Rp / Rtot / (c * 1e3)               # ohm cm2 * s = H cm2
    return {"Rs": Rs, "Rp": Rp, "L": L}
