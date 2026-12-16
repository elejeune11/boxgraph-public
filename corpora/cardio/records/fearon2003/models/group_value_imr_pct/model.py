# Picks the printed group value for bar position g (1, 2 or 3); percent in, percent out.


def run(inputs, settings):
    k = int(round(inputs["g"]))
    return {"pct": {1: inputs["m1"], 2: inputs["m2"], 3: inputs["m3"]}[k]}
