# A Bland-Altman limit of agreement, bias + side * k * SD: a horizontal line, the same at every average.


def run(inputs, settings):
    return {"L": inputs["bias"] + settings["side"] * inputs["k"] * inputs["sd"]}
