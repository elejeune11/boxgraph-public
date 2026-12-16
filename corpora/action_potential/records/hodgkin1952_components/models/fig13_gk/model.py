# Fig. 13 legend: gK = IK/(V - VK), IK = Ii - gl (V + c), at each time of the current record.
# V = V1 for 0 < t < t_end, else 0. mmho/cm2 x mV = uA/cm2 = 1e-3 mA/cm2; mA/mV = 1e3 mmho.
def run(inputs, settings):
    xs, ys = [], []
    for t, i in zip(inputs["Ii"]["x"], inputs["Ii"]["y"]):
        v = inputs["V1"] if 0.0 < t < inputs["t_end"] else 0.0
        ik = i - inputs["gl"] * (v + inputs["c"]) * 1e-3
        xs.append(t)
        ys.append(ik / (v - inputs["VK"]) * 1e3)
    return {"gK": {"x": xs, "y": ys}}
