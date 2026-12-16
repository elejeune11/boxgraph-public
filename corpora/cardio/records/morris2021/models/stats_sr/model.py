import statistics


def run(inputs, settings):
    y = inputs["v"]["y"]
    return {"mean": statistics.mean(y), "sd": statistics.stdev(y)}
