# The paper gives the time constant of the response of Fig. 13A and not how it was found; the reader takes the time at which
# 1 - 1/e of the change from the level before the step to the last level is reached, by linear interpolation.
import math


def run(inputs, settings):
    x, y = inputs["V"]["x"], inputs["V"]["y"]
    before = [v for t, v in zip(x, y) if t < 0]
    goal = before[-1] + (1 - math.exp(-1)) * (y[-1] - before[-1])
    for i in range(len(x) - 1):
        if x[i] >= 0 and (y[i] - goal) * (y[i + 1] - goal) <= 0:
            return {"tau": x[i] + (goal - y[i]) * (x[i + 1] - x[i]) / (y[i + 1] - y[i])}
    return {"tau": None}
