# Force balance of Supplementary Note 1 (p. 28): Fsub = vu / (1/(neng mu) + vu/(nm Fm)); v = vu (1 - Fsub/(nm Fm));
# each engaged clutch carries Fsub/neng (= v mu, from Fsub = neng v mu).
# Port units: vu nm/s, mu N s/m, Fm pN; outputs pN and nm/s.


def run(inputs, settings):
    vu = inputs["vu"] * 1e-9          # m/s
    mu = inputs["mu"]                 # N s/m
    nmFm = inputs["nm"] * inputs["Fm"] * 1e-12  # N
    n = inputs["neng"]
    Fsub = vu / (1.0 / (n * mu) + vu / nmFm)
    v = vu * (1.0 - Fsub / nmFm)
    return {"Fsub": Fsub * 1e12, "f_clutch": Fsub / n * 1e12, "v": v * 1e9}


def symbolic():
    import sympy as sp
    vu, mu, nm, Fm, neng = sp.symbols("vu mu nm Fm neng", positive=True)
    vu_si, nmFm = vu * sp.Rational(1, 10**9), nm * Fm * sp.Rational(1, 10**12)
    Fsub = vu_si / (1 / (neng * mu) + vu_si / nmFm)
    return {"Fsub": Fsub * 10**12, "f_clutch": Fsub / neng * 10**12, "v": vu_si * (1 - Fsub / nmFm) * 10**9}
