# v_bc = (rs/rcd) v_cd + (1/(rcd c)) * integral_0^t v_cd dt   (p. 444, unnumbered)
# Units: v in mV, t in ms, rcd in ohm, c in uF. mV*ms/(ohm*uF) = 1e-3 V*s / (1e-6 s) * 1e-3 = 1e3 mV.
# The integral is taken by the trapezoid rule over the recorded points, from the first point (t = 0).


def run(inputs, settings):
    t = [float(x) for x in inputs["v_cd"]["x"]]
    v = [float(y) for y in inputs["v_cd"]["y"]]
    ratio, rcd, c = inputs["ratio"], inputs["rcd"], inputs["c"]
    out, integral = [], 0.0
    for i, (ti, vi) in enumerate(zip(t, v)):
        if i > 0:
            integral += 0.5 * (vi + v[i - 1]) * (ti - t[i - 1])
        out.append(ratio * vi + 1e3 * integral / (rcd * c))
    return {"v_bc": {"x": t, "y": out}}
