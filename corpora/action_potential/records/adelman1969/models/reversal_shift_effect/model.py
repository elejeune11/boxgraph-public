# Fractional change of an ohmic current when its driving force changes by dErev, in percent.


def run(inputs, settings):
    return {"reduction": 100.0 * inputs["dErev"] / abs(inputs["Ep"] - inputs["Erev"])}
