# The posterior mass of the k most likely models of a plotted model posterior (a curve over column index).


def run(inputs, settings):
    k = int(settings["k"])
    return {"mass": sum(sorted(inputs["dist"]["y"], reverse=True)[:k])}
