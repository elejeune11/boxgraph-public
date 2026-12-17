"""How much larger the literature models' prediction errors are than the new model's, as a percentage:
100 (e_lit / e_new - 1), smallest and largest over the literature models."""


def run(inputs, settings):
    e = inputs["e_new"]
    rel = [100.0 * (inputs[k] / e - 1.0) for k in ("e_lit1", "e_lit2", "e_lit3", "e_lit4", "e_lit5")]
    return {"excess_min": min(rel), "excess_max": max(rel)}
