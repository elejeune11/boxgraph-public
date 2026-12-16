import math


def run(inputs, settings):
    return {"loss": 100.0 * (1.0 - math.cos(math.radians(inputs["alpha"])) ** inputs["n"])}
