# SI Eqs. 1-4: the stiffness seen by the right microsphere with two vinculins bound (kxb = 2 kV)
# and with one (kxb = kV); Delta F / F = 1 - k'/k (Eq. 2), in percent.


def _kR(k_trap, k_con, kxb):
    kX = k_trap * k_con / (k_trap + k_con) + kxb          # Eq. 4
    return k_con * kX / (k_con + kX) + k_trap             # Eq. 3


def run(inputs, settings):
    kt, kc, kv = inputs["k_trap"], inputs["k_con"], inputs["k_V"]
    k = _kR(kt, kc, 2.0 * kv)
    k1 = _kR(kt, kc, kv)
    return {"dF_rel": 100.0 * (1.0 - k1 / k)}


def symbolic():
    import sympy as sp
    kt, kc, kv = sp.symbols("k_trap k_con k_V", positive=True)

    def kR(kxb):
        kX = kt * kc / (kt + kc) + kxb
        return kc * kX / (kc + kX) + kt

    return {"dF_rel": 100 * (1 - kR(kv) / kR(2 * kv))}
