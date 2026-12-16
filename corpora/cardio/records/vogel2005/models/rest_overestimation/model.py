# Overestimation of the group II resting MBF by MCE: ratio of the mean MCE value (y) to the mean
# PET value (x) of the plotted resting territories, minus one. The paper prints 11.8% without saying
# whether it is a ratio of means or a mean of ratios (question q_fig5_overestimation_definition).


def run(inputs, settings):
    x, y = inputs["M"]["x"], inputs["M"]["y"]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return {"over": (my - mx) / mx}
