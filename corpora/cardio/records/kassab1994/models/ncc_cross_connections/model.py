import math


def run(inputs, settings):
    Lav, Lcc = inputs["Lav"], inputs["Lcc"]
    # the paper names standard errors dL; it prints SD and n, so dL = SD / sqrt(n)
    dLav = inputs["sd_Lav"] / math.sqrt(inputs["n_Lav"])
    dLcc = inputs["sd_Lcc"] / math.sqrt(inputs["n_Lcc"])
    Ncc = Lav / Lcc - 1
    return {"Ncc": Ncc, "dNcc": Ncc * (dLav / Lav + dLcc / Lcc)}
