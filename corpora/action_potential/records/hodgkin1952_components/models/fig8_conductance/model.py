# Fig. 8 legend: gNa = I/(V + c) at each time; mA/mV = 1e3 mmho.
def run(inputs, settings):
    d = inputs["V"] + inputs["c"]
    xs = list(inputs["I"]["x"])
    ys = [None if i is None else i / d * 1e3 for i in inputs["I"]["y"]]
    return {"gNa": {"x": xs, "y": ys}}
