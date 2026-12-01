import math


def run(inputs, settings):
    d_max = float(settings.get("d_max", 30))
    pre = dict(zip(inputs["pre"]["x"], inputs["pre"]["y"]))
    post = dict(zip(inputs["post"]["x"], inputs["post"]["y"]))
    r = inputs["FOI_r"]
    xs = sorted(x for x in pre if x in post and x <= d_max + 1e-9)
    if not xs:
        return {"kappa": None}
    num = math.sqrt(sum((post[x] - r) ** 2 for x in xs) / len(xs))
    den = math.sqrt(sum((pre[x] - r) ** 2 for x in xs) / len(xs))
    return {"kappa": num / den}
