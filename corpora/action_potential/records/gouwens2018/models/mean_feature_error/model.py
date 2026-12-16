def run(inputs, settings):
    e = list(inputs["e"]["y"])
    return {"E": sum(e) / len(e)}
