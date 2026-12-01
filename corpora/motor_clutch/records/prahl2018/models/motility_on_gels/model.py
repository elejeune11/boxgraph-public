# The points of curve U at the gel moduli of curve V (matched to 0.1%); a gel of V that U lacks is
# an error, so the two readings must share their gels.


def run(inputs, settings):
    U, V = inputs["U"], inputs["V"]
    xs, ys = [], []
    for xv in V["x"]:
        xv = float(xv)
        hit = [y for x, y in zip(U["x"], U["y"]) if abs(float(x) - xv) <= 1e-3 * xv]
        if not hit:
            raise ValueError(f"no point of U at modulus {xv}")
        xs.append(xv)
        ys.append(hit[0])
    return {"y": {"x": xs, "y": ys}}
