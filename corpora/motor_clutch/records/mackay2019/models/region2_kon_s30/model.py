def run(inputs, settings):
    b, dl, E, N2 = inputs["b"], inputs["delta"], inputs["E"], inputs["N2"]
    A1, Iin, Ai, Kin = inputs["A1"], inputs["Iin"], inputs["Ainf"], inputs["Kin"]
    KL = inputs["L_thr"] * inputs["ratio"]
    num = b * dl * (E * N2 - A1 * (E - 1) * Iin) ** 2
    den = Ai * Iin * (N2 * (b * E + Iin * Kin * (KL + 1)) - A1 * b * (E - 1) * Iin)
    return {"Kon": num / den}
