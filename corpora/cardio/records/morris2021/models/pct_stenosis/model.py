def run(inputs, settings):
    return {"pct": 100.0 * (1.0 - inputs["D_s"] / inputs["D_in"])}
