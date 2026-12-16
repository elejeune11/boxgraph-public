# Row `row` of the similarity matrix: for each column j (x of `at`), the number of identical maximal
# conductances of models row and j; IH and Ileak are single values shared by all 9 models (+2).
G6 = ["Na", "CaT", "CaS", "A", "KCa", "Kd"]


def run(inputs, settings):
    i = int(settings.get("row", 1))
    xs = list(inputs["at"]["x"])
    ys = []
    for x in xs:
        j = int(round(x))
        same = sum(1 for g in G6 if abs(inputs["%s%d" % (g, i)] - inputs["%s%d" % (g, j)]) < 1e-9)
        ys.append(float(2 + same))
    return {"s": {"x": xs, "y": ys}}
