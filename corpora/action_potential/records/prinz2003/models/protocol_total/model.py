# Total simulated time and total number of maxima of the Fig. 1 protocol (p. 4):
# the approach to steady state, then `passes` passes through the gray box.
def run(inputs, settings):
    n = inputs["passes"]
    return {
        "total_time": inputs["approach_time"] + n * inputs["pass_time"],
        "total_maxima": inputs["approach_maxima"] + n * inputs["pass_maxima"],
    }


def symbolic():
    import sympy as sp
    ta, tp, na, npass, n = sp.symbols("approach_time pass_time approach_maxima pass_maxima passes", positive=True)
    return {"total_time": ta + n * tp, "total_maxima": na + n * npass}
