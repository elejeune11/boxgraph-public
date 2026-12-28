# Straight line through two values of Ibar below V_Na; above V_Na the slope is f times as large.


def run(inputs, settings):
    G = (inputs["I2"] - inputs["I1"]) / (inputs["V2"] - inputs["V1"])
    V_Na = inputs["V1"] - inputs["I1"] / G
    drive = inputs["V"] - V_Na
    slope = G if drive <= 0 else inputs["f"] * G
    return {"Ibar": slope * drive, "V_Na": V_Na}
