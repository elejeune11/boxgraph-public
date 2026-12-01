def run(inputs, settings):
    N3, A1, E, A3 = inputs["N3"], inputs["A1"], inputs["E"], inputs["A3"]
    Iin, N2, dl, Ai = inputs["Iin"], inputs["N2"], inputs["delta"], inputs["Ainf"]
    Kin = N3 * ((A1 * (E - 1) + A3) * Iin - E * N2) / (A3 * (N3 - N2) * Iin)
    Kon = (dl * (E * N2 / Iin - A1 * (E - 1)) * (A3 * (A1 - Ai) * Iin + N3 * (Ai - A3))
           / ((Ai - A1) * (Ai - A3) * (N3 - A3 * Iin)))
    Kbind = ((A1 - A3) * (E - 1) * N3 * Iin + E * N2 * (A3 * Iin - N3)) / (N3 * (E * N2 - (A1 * (E - 1) + A3) * Iin))
    b = (A3 * Iin * (Ai - A1) + N3 * (A3 - Ai)) / ((A1 - A3) * A3)
    return {"Kin": Kin, "Kon": Kon, "Kbind": Kbind, "b": b}
