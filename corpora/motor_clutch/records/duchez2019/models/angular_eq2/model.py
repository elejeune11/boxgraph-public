import math


def run(inputs, settings):
    # as printed: arccos gives 0..180 degrees, whatever the sign of Delta y
    return {"theta": math.degrees(math.acos(inputs["dx"] / inputs["D"]))}
