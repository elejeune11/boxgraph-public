# gNa = INa/(EM - ENa) at each point with EM below ENa; mA/cm^2 per mV is mho/cm^2, so x 1000
# for mmho/cm^2. The maximum over the points is returned.


def run(inputs, settings):
    ena = inputs["ENa"]
    g = [1000.0 * y / (x - ena) for x, y in zip(inputs["INa"]["x"], inputs["INa"]["y"]) if x < ena]
    return {"gNa": max(g)}
