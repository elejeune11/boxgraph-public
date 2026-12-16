def run(inputs, settings):
    h = inputs["k"] * inputs["sd"]
    return {"lower": inputs["bias"] - h, "upper": inputs["bias"] + h, "half": h}
