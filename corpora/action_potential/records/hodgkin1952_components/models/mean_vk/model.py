# Arithmetic mean of the rows of a group (rows indexed by axon number).


def run(inputs, settings):
    y = inputs["VK"]["y"]
    return {"VK_mean": sum(y) / len(y)}
