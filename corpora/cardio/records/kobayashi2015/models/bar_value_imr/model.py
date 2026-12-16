# Picks the printed group value for bar position s (1 women, 2 men); units passed through.


def run(inputs, settings):
    k = int(round(inputs["s"]))
    return {"v": {1: inputs["women"], 2: inputs["men"]}[k]}
