def run(inputs, settings):
    return {"pct": 100.0 * (inputs["MVR_bl"] - inputs["MVR_hyp"]) / inputs["MVR_bl"]}
