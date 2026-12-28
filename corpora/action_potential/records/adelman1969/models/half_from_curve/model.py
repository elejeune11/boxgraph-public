def run(inputs, settings):
    p = sorted(zip(inputs["h"]["x"], inputs["h"]["y"]))
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if y0 >= 0.5 > y1:
            return {"E_half": x0 + (y0 - 0.5) * (x1 - x0) / (y0 - y1)}
    raise ValueError("the curve does not cross one half")
