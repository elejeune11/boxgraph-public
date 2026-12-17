# Marginal probability of component k (1..6: l1, l2, q, sin, n1, n2) from a plotted distribution over the
# 30 additive models (a curve over column index 1..30).
# Columns of Fig. 3b / S1b as drawn by their binary image (every column's sum matches the printed Σ row).
COLUMNS = {
    1: "l1 n2", 2: "q n2", 3: "q n1", 4: "l1 n1", 5: "sin n2", 6: "sin n1", 7: "l2 n2", 8: "l2 n1",
    9: "l1 q n2", 10: "l1 q n1", 11: "l1 sin n1", 12: "q sin n2", 13: "l1 sin n2", 14: "q sin n1",
    15: "l2 q n2", 16: "l2 sin n1", 17: "l2 sin n2", 18: "l2 q n1", 19: "l1 l2 n2", 20: "l1 l2 n1",
    21: "l1 q sin n2", 22: "l1 q sin n1", 23: "l2 q sin n2", 24: "l2 q sin n1", 25: "l1 l2 q n1",
    26: "l1 l2 sin n1", 27: "l1 l2 q n2", 28: "l1 l2 sin n2", 29: "l1 l2 q sin n1", 30: "l1 l2 q sin n2",
}
COMPONENTS = ["l1", "l2", "q", "sin", "n1", "n2"]


def marginal(dist, k):
    comp = COMPONENTS[int(round(k)) - 1]
    tot = 0.0
    for x, y in zip(dist["x"], dist["y"]):
        if comp in COLUMNS[int(round(x))].split():
            tot += y
    return tot


def run(inputs, settings):
    return {"p": marginal(inputs["dist"], inputs["k"])}
