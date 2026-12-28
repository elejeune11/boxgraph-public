# The posterior mass covered by a set of models: the sum of their posterior probabilities.


def run(inputs, settings):
    return {"mass": sum(inputs["v"]["y"])}
