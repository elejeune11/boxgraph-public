# <dy>(t) = <FMI>(t) * v * t ; t in h converted to min (x 60), v in um/min, dy in um.


def run(inputs, settings):
    xs = list(inputs["FMI"]["x"])
    fmi = list(inputs["FMI"]["y"])
    v = inputs["v"]
    return {"dy": {"x": xs, "y": [f * v * 60.0 * t for f, t in zip(fmi, xs)]}}
