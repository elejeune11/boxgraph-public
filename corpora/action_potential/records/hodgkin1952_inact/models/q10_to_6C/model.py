def run(inputs, settings):
    # rates scale by Q10 per 10 degC, so time constants by its inverse; temperatures in degC
    f = inputs["Q10"] ** ((inputs["T"] - inputs["T_ref"]) / 10.0)
    c = inputs["tau"]
    return {"tau_ref": {"x": list(c["x"]), "y": [v * f for v in c["y"]]}}
