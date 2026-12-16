# Eq. 1 bending length, l = (B / (zeta_par U))^(1/3); frames are taken every dt_frame,
# so frame n after the first is at tU/l = tau0 + n U dt_frame / l.
def run(inputs, settings):
    ell = (inputs["B"] / (inputs["zeta"] * inputs["U"])) ** (1.0 / 3.0)  # m
    n = settings["n_intervals"]
    return {"tau": inputs["tau0"] + n * inputs["U"] * inputs["dt_frame"] / ell}
