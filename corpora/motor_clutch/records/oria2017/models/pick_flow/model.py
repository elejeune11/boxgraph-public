# Takes the curve `src` at the x values of the curve `at` (the printed curve it is compared with), so the two
# can be compared point by point. Every x of `at` is one of the rigidities `src` was computed at, so this is a
# selection, not an interpolation; an x that `src` lacks gives no value (None).


def run(inputs, settings):
    src = dict(zip(inputs["src"]["x"], inputs["src"]["y"]))
    xs = list(inputs["at"]["x"])
    ys = []
    for x in xs:
        hit = [y for sx, y in src.items() if abs(sx - x) <= 1e-9 * max(abs(sx), abs(x), 1e-300)]
        ys.append(hit[0] if hit else None)
    return {"out": {"x": xs, "y": ys}}
