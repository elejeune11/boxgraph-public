# p_opt = argmax V(p); ties are resolved by the geometric mean of the tied plasticities.
import math


def run(inputs, settings):
    pts = [(x, y) for x, y in zip(inputs["C"]["x"], inputs["C"]["y"]) if y is not None and x > 0]
    vmax = max(y for _, y in pts)
    tied = [x for x, y in pts if abs(y - vmax) <= 1e-9 * max(abs(vmax), 1.0)]
    p_opt = math.exp(sum(math.log(x) for x in tied) / len(tied))
    return {"p_opt": p_opt, "V_max": vmax}
