# Eq. S5 as printed: kmod = k*mod (Afree/Atot), linear in the free actin fraction
# (bangasser2017's Eq. 7 has the fourth power; see the record's question q_s5_power).


def run(inputs, settings):
    return {"kmod": inputs["kmod_max"] * inputs["Afree"] / inputs["Atot"]}


def symbolic():
    import sympy as sp
    kmod_max, Afree, Atot = sp.symbols("kmod_max Afree Atot", positive=True)
    return {"kmod": kmod_max * Afree / Atot}
