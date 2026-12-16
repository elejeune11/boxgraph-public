def run(inputs, settings):
    el_by_x = dict(zip(inputs["EL"]["x"], inputs["EL"]["y"]))
    xs, ys = [], []
    for x, th in zip(inputs["theta_inf"]["x"], inputs["theta_inf"]["y"]):
        if x in el_by_x:
            xs.append(x)
            ys.append(th - el_by_x[x])
    return {"dtheta": {"x": xs, "y": ys}}
