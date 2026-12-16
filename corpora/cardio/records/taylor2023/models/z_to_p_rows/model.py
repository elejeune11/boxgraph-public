import math


# Row by row: p = erfc(|z| / sqrt 2).
def run(inputs, settings):
    z = inputs["z"]
    return {"p": {"x": list(z["x"]), "y": [math.erfc(abs(v) / math.sqrt(2.0)) for v in z["y"]]}}
