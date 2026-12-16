# Pressure drop over a stenosis from a pressure curve along one vessel path (mmHg in, mmHg out).
# The paper names the drop (p. 13) but does not say how it is taken from the curve; the record takes
# the largest pressure on the path minus the smallest (question q_drop_definition).


def run(inputs, settings):
    y = [v for v in inputs["p"]["y"] if v is not None]
    return {"dp": max(y) - min(y)}
