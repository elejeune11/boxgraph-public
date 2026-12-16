# Arithmetic mean of the rows of a group (rows indexed by axon number; repeats allowed).


def run(inputs, settings):
    y = inputs["b"]["y"]
    return {"b_mean": sum(y) / len(y)}
