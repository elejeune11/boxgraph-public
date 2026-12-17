# Model prior of the DDM (Fig. 5b, Appendix A7.3), computed exactly by enumerating every random walk.
# Graph as drawn in Fig. 5b: S -> dc, S -> dl; dc and dl -> bc and bexp; bc and bexp -> ndt; ndt -> E;
# all edges of weight 1 initially. Rule (A7.3): when the leaky drift dl is visited, the weights of the
# edges into the constant boundary bc are multiplied by c_leak_bc (the printed "factor of two" decrease
# is c = 1/2, a setting). Rule R1 of Appendix A3 (edges into a visited node are set to zero) never acts
# here, the graph being acyclic. A walk's probability is the product of its normalized edge weights.

EDGES = {
    "S": {"dc": 1.0, "dl": 1.0},
    "dc": {"bc": 1.0, "bexp": 1.0},
    "dl": {"bc": 1.0, "bexp": 1.0},
    "bc": {"ndt": 1.0},
    "bexp": {"ndt": 1.0},
    "ndt": {"E": 1.0},
}


def model_probabilities(c_leak_bc):
    """{frozenset(components): prior probability} over all walks from S to E."""
    out = {}

    def walk(node, seen, prob, w):
        if node == "E":
            key = frozenset(seen - {"S", "E"})
            out[key] = out.get(key, 0.0) + prob
            return
        edges = {k: x for k, x in w[node].items() if x > 0}
        tot = sum(edges.values())
        for nxt in sorted(edges):
            w2 = {a: dict(b) for a, b in w.items()}
            if nxt == "dl":
                for a in w2:
                    if "bc" in w2[a]:
                        w2[a]["bc"] *= c_leak_bc
            walk(nxt, seen | {nxt}, prob * edges[nxt] / tot, w2)

    walk("S", {"S"}, 1.0, EDGES)
    return out


def run(inputs, settings):
    p = model_probabilities(float(settings["c_leak_bc"]))
    return {
        "p_leaky_exp": p.get(frozenset({"dl", "bexp", "ndt"}), 0.0),
        "p_const_exp": p.get(frozenset({"dc", "bexp", "ndt"}), 0.0),
    }
