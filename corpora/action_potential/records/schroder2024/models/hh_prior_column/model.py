# Prior of the HH model in column k of Fig. S11 a2/b2: exact enumeration of the random walk on the graph of
# Fig. S8 with the weights of A7.4 (all one except K -> Na, a setting). The graph is acyclic, so rule R1
# (edges into a visited node set to zero) never acts.

COLUMNS = {
    1: frozenset({"Il", "K", "Km", "Na", "Noise"}),
    2: frozenset({"Il", "K", "Km", "Na", "CaL", "Noise"}),
    3: frozenset({"Il", "K", "Na", "Noise"}),
}


def _edges(w_k_na):
    return {
        "S": {"Il": 1.0},
        "Il": {"K": 1.0},
        "K": {"Km": 1.0, "Na": w_k_na},
        "Km": {"Na": 1.0, "CaL": 1.0},
        "CaL": {"Na": 1.0},
        "Na": {"Noise": 1.0},
        "Noise": {"E": 1.0},
    }


def model_probabilities(w_k_na):
    edges = _edges(w_k_na)
    out = {}

    def walk(node, seen, prob):
        if node == "E":
            key = frozenset(seen - {"S", "E"})
            out[key] = out.get(key, 0.0) + prob
            return
        tot = sum(edges[node].values())
        for nxt in sorted(edges[node]):
            walk(nxt, seen | {nxt}, prob * edges[node][nxt] / tot)

    walk("S", {"S"}, 1.0)
    return out


def run(inputs, settings):
    p = model_probabilities(float(settings["w_K_Na"]))
    return {"p": p.get(COLUMNS[int(round(inputs["k"]))], 0.0)}
