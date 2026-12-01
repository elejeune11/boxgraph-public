# y = U(i): the group mean at category position i.


def run(inputs, settings):
    m = {int(round(float(x))): y for x, y in zip(inputs["U"]["x"], inputs["U"]["y"])}
    return {"y": m[int(round(inputs["i"]))]}
