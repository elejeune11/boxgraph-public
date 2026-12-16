# Pressure drop along a vessel path from its pressure curve (mmHg in, mmHg out), the same reduction as
# coarct_drop_from_curve: the largest pressure on the path minus the smallest (q_drop_definition).


def run(inputs, settings):
    y = [v for v in inputs["p"]["y"] if v is not None]
    return {"dp": max(y) - min(y)}
