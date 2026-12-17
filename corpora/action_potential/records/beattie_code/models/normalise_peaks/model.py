"""PlottingSteadyActivationPeakCurrentCurves4.m line 292: SExp./max(SExp) (our port)."""


def run(inputs, settings):
    x = [float(v) for v in inputs["S"]["x"]]
    y = [float(v) for v in inputs["S"]["y"]]
    m = max(y)
    return {"I_norm": {"x": x, "y": [v / m for v in y]}}
