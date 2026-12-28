import math


def run(inputs, settings):
    top = inputs["f_max"] + settings["slack"]
    p = [(x, math.log(y)) for x, y in zip(inputs["f"]["x"], inputs["f"]["y"]) if settings["f_min"] <= y <= top]
    mx, my = sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)
    return {"s": sum((a - mx) ** 2 for a, _ in p) / sum((a - mx) * (b - my) for a, b in p)}
