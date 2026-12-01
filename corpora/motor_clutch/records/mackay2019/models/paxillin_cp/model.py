N_A = 6.02214076e23


def run(inputs, settings):
    # uM = 1e-6 mol/L; um^3 = 1e-15 L
    n = inputs["conc"] * 1e-6 * inputs["V"] * 1e-15 * N_A
    return {"Npax": n, "CP": n / inputs["Acell"]}
