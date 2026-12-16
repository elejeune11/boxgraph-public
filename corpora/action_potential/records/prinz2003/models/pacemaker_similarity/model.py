# Similarity statements about the 9 pyloric pacemaker models of Fig. 10 (p. 15), from the
# conductance table: (1) the number of distinct values each of the 6 listed conductances takes
# among the 9 models ("the remaining conductances cover ranges of 2 to 4 of their 6 possible
# values"); (2) for the first and the last model in the list, the number of conductances in which
# each differs from its nearest other pacemaker model ("differ in 2 or 3 conductances").
# IH and Ileak are identical in all 9 (Fig. 10 caption) and cannot add a difference.
CH = ["Na", "CaT", "CaS", "A", "KCa", "Kd"]


def run(inputs, settings):
    models = [[inputs[f"{c}{i}"] for c in CH] for i in range(1, 10)]

    def same(x, y):
        return abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))

    def ndiff(a, b):
        return sum(1 for k in range(6) if not same(a[k], b[k]))

    distinct = []
    for k in range(6):
        vals = []
        for m in models:
            if not any(same(m[k], v) for v in vals):
                vals.append(m[k])
        distinct.append(len(vals))

    def nearest(i):
        return min(ndiff(models[i], models[j]) for j in range(9) if j != i)

    return {"distinct_min": float(min(distinct)),
            "distinct_max": float(max(distinct)),
            "first_nearest_diff": float(nearest(0)),
            "last_nearest_diff": float(nearest(8))}
