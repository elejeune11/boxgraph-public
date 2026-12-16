# RT/F at a temperature given in degC, in mV (CODATA R and F).
R = 8.314462618
F = 96485.33212


def run(inputs, settings):
    return {"RT_F": R * (inputs["T"] + 273.15) / F * 1e3}
