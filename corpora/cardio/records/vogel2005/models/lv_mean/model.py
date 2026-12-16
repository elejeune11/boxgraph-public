# A_LV of a Fig. 3 panel: the arithmetic mean of the plotted left ventricular intensities (all frames).


def run(inputs, settings):
    y = inputs["I"]["y"]
    return {"ALV": sum(y) / len(y)}
