import math

F = 96485.33212        # C/mol
J_PER_KCAL = 4184.0


def run(inputs, settings):
    RT = F * inputs["VT"] * 1e-3 / J_PER_KCAL      # kcal/mol
    dG = -RT * (math.log(inputs["k1"] / inputs["km1"]) + math.log(inputs["k2"] / inputs["km2"]))
    return {"dG": dG, "stab": -dG}
