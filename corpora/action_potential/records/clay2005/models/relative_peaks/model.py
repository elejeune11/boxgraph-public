# Do the points of the middle panel of Fig. 11 follow from the records above them? The peak without a prepulse, to which the
# points are normalized, is not drawn; the shortest prepulse is used instead. The points lie about a tenth to the right of the
# labels of the records (q_fig11_times): with that shift taken out, a record belongs to the nearest point within the factor
# settings.same. A point without a record, and the reference point itself, give None.
import math


def run(inputs, settings):
    I, R = inputs["I"], inputs["R"]
    i0 = min(range(len(I["x"])), key=lambda i: I["x"][i])
    j0 = min(range(len(R["x"])), key=lambda j: R["x"][j])
    out = []
    for j, x in enumerate(R["x"]):
        t = x / settings["shift"]
        i = min(range(len(I["x"])), key=lambda i: abs(math.log(I["x"][i] / t)))
        near = max(I["x"][i] / t, t / I["x"][i]) <= settings["same"]
        out.append(I["y"][i] / I["y"][i0] * R["y"][j0] if near and j != j0 else None)
    return {"rel": {"x": list(R["x"]), "y": out}}
