# The lowest plotted point of each curve.


def run(inputs, settings):
    return {"I_min": float(min(inputs["INa"]["y"])), "Q_min": float(min(inputs["Q"]["y"]))}
