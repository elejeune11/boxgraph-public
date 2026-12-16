def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no row for axon {x}")


def run(inputs, settings):
    ax = float(settings["axon"])
    rs = _at(inputs["rs"], ax)
    ratio = _at(inputs["ratio"], ax)
    rs_c, ratio_c = inputs["rs_choline"], inputs["ratio_choline"]
    return {"ratio_reduction": 100.0 * (1.0 - ratio_c / ratio),
            "rcd_increase": 100.0 * ((rs_c / ratio_c) / (rs / ratio) - 1.0)}
