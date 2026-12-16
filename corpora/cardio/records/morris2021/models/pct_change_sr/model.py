def run(inputs, settings):
    return {"pct": 100.0 * (inputs["SR_hyp"] - inputs["SR_bl"]) / inputs["SR_bl"]}
