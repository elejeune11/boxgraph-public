# The level of a horizontal line: the mean of the values read along it, as a percentage.


def run(inputs, settings):
    y = inputs["m"]["y"]
    if not y:
        return {"level": None}
    return {"level": 100.0 * sum(y) / len(y)}
