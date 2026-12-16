# Ordinary least squares of IMR (mmHg s) on TMR (mmHg min/mL) over the paired points, evaluated at TMR = T.


def run(inputs, settings):
    x, y = inputs["P"]["x"], inputs["P"]["y"]
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    b = sxy / sxx
    return {"IMR": my + b * (inputs["T"] - mx)}
