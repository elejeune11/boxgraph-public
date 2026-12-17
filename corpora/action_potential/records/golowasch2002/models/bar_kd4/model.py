# Four times the printed gmaxKd, placed at the position of the bar that should show it.
def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    return {"bar": {"x": xs, "y": [4.0 * float(inputs["g"])] * len(xs)}}
