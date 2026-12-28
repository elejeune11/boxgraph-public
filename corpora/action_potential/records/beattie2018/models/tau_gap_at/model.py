"""How much 'too fast' a predicted time constant is at one potential: the experimental curve's value
minus the model curve's value at V. Both curves must hold a point at V (within 1e-6 mV); nothing is
interpolated."""


def _at(curve, v):
    for x, y in zip(curve["x"], curve["y"]):
        if abs(x - v) < 1e-6:
            return y
    raise ValueError(f"the curve has no point at {v} mV")


def run(inputs, settings):
    v = inputs["V"]
    return {"gap": _at(inputs["tau_exp"], v) - _at(inputs["tau_model"], v)}
