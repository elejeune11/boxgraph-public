# A solution with fewer than nine time courses repeats one of its own in the spare slots; that changes nothing.


def run(inputs, settings):
    last = {}
    for k in range(1, 10):
        c = inputs["I%d" % k]
        last[round(inputs["E%d" % k], 6)] = max(zip(c["x"], c["y"]))[1]
    top = max(last.values())
    xs = list(inputs["at"]["x"])
    return {"h": {"x": xs, "y": [last[round(x, 6)] / top for x in xs]}}
