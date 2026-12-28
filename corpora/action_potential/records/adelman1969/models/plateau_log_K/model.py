import math


def run(inputs, settings):
    def top(c):
        return min(zip(c["x"], c["y"]))[1]

    x = [math.log10(inputs["K%d" % k]) for k in range(1, 5)]
    y = [top(inputs["h%d" % k]) for k in range(1, 5)]
    mx, my = sum(x) / 4, sum(y) / 4
    b = sum((u - mx) * (v - my) for u, v in zip(x, y)) / sum((u - mx) ** 2 for u in x)
    return {"Ks": 10.0 ** (mx + (top(inputs["h0"]) - my) / b)}
