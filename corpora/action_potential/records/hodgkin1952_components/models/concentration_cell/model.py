# Concentration cell for potassium; potentials outside minus inside, so a rise in
# external [K] lowers E_K: dE = -(RT/F) ln(K_test/K_ref), in mV.
import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rtf_mV = 1000.0 * R * (inputs["T"] + 273.15) / F
    return {"dEK": -rtf_mV * math.log(inputs["K_test"] / inputs["K_ref"])}
