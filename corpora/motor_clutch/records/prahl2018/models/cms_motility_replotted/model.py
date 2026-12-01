# The points of curve U at the x values of curve V (matched to 0.1%); an x of V that U lacks is
# an error, so the two readings must share their positions.


def run(inputs, settings):
    U, V = inputs["U"], inputs["V"]
    xs, ys = [], []
    for xv in V["x"]:
        xv = float(xv)
        hit = [y for x, y in zip(U["x"], U["y"]) if abs(float(x) - xv) <= 1e-3 * abs(xv)]
        if not hit:
            raise ValueError(f"no point of U at x = {xv}")
        xs.append(xv)
        ys.append(hit[0])
    return {"y": {"x": xs, "y": ys}}
