# frames: x = frame length (s), y = number of frames of that length; total in minutes.
def run(inputs, settings):
    fr = inputs["frames"]
    return {"total": sum(n * t for t, n in zip(fr["x"], fr["y"])) / 60.0}
