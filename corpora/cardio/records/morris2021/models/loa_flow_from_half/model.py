def run(inputs, settings):
    return {"lower": inputs["bias"] - inputs["half"], "upper": inputs["bias"] + inputs["half"]}
