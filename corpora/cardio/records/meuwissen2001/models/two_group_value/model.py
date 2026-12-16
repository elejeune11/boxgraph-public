def run(inputs, settings):
    return {"v": inputs["vA"] if round(inputs["g"]) == 1 else inputs["vB"]}
