# gNa = INa / D at each time; mA/mV = 1e3 mmho.
def run(inputs, settings):
    xs = list(inputs["INa"]["x"])
    ys = [None if i is None else i / inputs["D"] * 1e3 for i in inputs["INa"]["y"]]
    return {"gNa": {"x": xs, "y": ys}}
