# Column sum (spontaneous type, 0 nA) and row sum (type under 3 nA) of the Fig. 7C table, at the
# currents of the curve `at`; no value at other currents.
def run(inputs, settings):
    col = sum(inputs["c%d" % k] for k in (1, 2, 3, 4))
    row = sum(inputs["r%d" % k] for k in (1, 2, 3, 4))
    xs = list(inputs["at"]["x"])
    ys = [col if abs(x) < 1e-9 else (row if abs(x - 3.0) < 1e-9 else None) for x in xs]   # no table for 6 nA
    return {"n": {"x": xs, "y": ys}}
