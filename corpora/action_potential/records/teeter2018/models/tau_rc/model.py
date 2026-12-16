# tau = R C row by row. Mohm * pF = 1e6 * 1e-12 s = 1e-6 s = 1e-3 ms.


def run(inputs, settings):
    c_by_x = dict(zip(inputs["C"]["x"], inputs["C"]["y"]))
    xs, ys = [], []
    for x, r in zip(inputs["R"]["x"], inputs["R"]["y"]):
        if x in c_by_x:
            xs.append(x)
            ys.append(r * c_by_x[x] * 1e-3)
    return {"tau": {"x": xs, "y": ys}}
