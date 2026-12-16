def run(inputs, settings):
    y = inputs["values"]["y"]
    return {"mean": sum(y) / len(y)}
