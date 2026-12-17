# The value of a flat plotted line: the mean of its readings.


def run(inputs, settings):
    ys = inputs["line"]["y"]
    return {"value": sum(ys) / len(ys)}
