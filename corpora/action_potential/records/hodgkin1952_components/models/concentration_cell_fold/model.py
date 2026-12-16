# Concentration cell for potassium with the test concentration n times the reference;
# potentials outside minus inside: dE = -(RT/F) ln(n), in mV.
import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rtf_mV = 1000.0 * R * (inputs["T"] + 273.15) / F
    return {"dEK": -rtf_mV * math.log(inputs["n"])}
