# eta = cs / L. 1 pN*s/nm = 1e-3 N*s/m; divided by L in um (1e-6 m) gives 1e3 Pa*s per (pN*s/nm / um),
# i.e. eta in kPa*s = cs [pN*s/nm] / L [um].


def run(inputs, settings):
    return {"eta": inputs["cs"] / inputs["L"]}


def symbolic():
    import sympy as sp
    cs, L = sp.symbols("cs L", positive=True)
    return {"eta": cs / L}
