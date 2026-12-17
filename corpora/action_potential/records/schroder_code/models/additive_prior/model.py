# Adapter (our code): the exact model prior of the released six-component additive model.
#
# It imports the released package from $BOXGRAPH_SOURCE (sbmi/graph_prior/additive_model/model_specs.py
# builds the object `additivemodel` with the code's graph, weights, couplings and priors) and walks the
# code's own graph: from each node, the next node is drawn with the row-normalised edge weights, and
# after each visited component the code's own ModelGraph.update_dynamic_properties (graph_model.py
# lines 175-219) updates the graph, exactly as get_random_walk (lines 92-173) does. Instead of drawing
# one walk, every branch is followed with its probability, which gives p(M) exactly.
#
# torch is not installed here; model_specs.py uses it only to hold two constant arrays
# (torch.tensor(...)), so a stand-in that makes them numpy arrays is put in place during the import.
import copy
import os
import sys
import types

import networkx as nx
import numpy as np

# Columns of Fig. 3b / S1b of schroder2024 as drawn by their binary image (read in that paper's record,
# models/component_marginal): which components each plotted model has.
COLUMNS = {
    1: "l1 n2", 2: "q n2", 3: "q n1", 4: "l1 n1", 5: "sin n2", 6: "sin n1", 7: "l2 n2", 8: "l2 n1",
    9: "l1 q n2", 10: "l1 q n1", 11: "l1 sin n1", 12: "q sin n2", 13: "l1 sin n2", 14: "q sin n1",
    15: "l2 q n2", 16: "l2 sin n1", 17: "l2 sin n2", 18: "l2 q n1", 19: "l1 l2 n2", 20: "l1 l2 n1",
    21: "l1 q sin n2", 22: "l1 q sin n1", 23: "l2 q sin n2", 24: "l2 q sin n1", 25: "l1 l2 q n1",
    26: "l1 l2 sin n1", 27: "l1 l2 q n2", 28: "l1 l2 sin n2", 29: "l1 l2 q sin n1", 30: "l1 l2 q sin n2",
}
# The code's node ids for the paper's tokens: model_dict (model_specs.py lines 14-23) and Table S1:
# 100 'observer_noise' is iid N(0, c_1) = n1; 103 'increasing_noise' is (t + 1) N(0, c_1) = n2.
TOKENS = {"l1": 1, "l2": 2, "q": 3, "sin": 4, "n1": 100, "n2": 103}
COMPONENTS = ["l1", "l2", "q", "sin", "n1", "n2"]


def load_specs():
    """Import the released model_specs module (the additive model as the code defines it)."""
    src = os.environ["BOXGRAPH_SOURCE"]
    if src not in sys.path:
        sys.path.insert(0, src)
    had = sys.modules.get("torch")
    if had is None:
        shim = types.ModuleType("torch")
        shim.tensor = lambda x, dtype=None: np.asarray(x)
        sys.modules["torch"] = shim
    try:
        from sbmi.graph_prior.additive_model import model_specs
    finally:
        if had is None:
            del sys.modules["torch"]
    return model_specs


def _transition(G1):
    # as get_random_walk / update_dynamic_properties: row-normalised adjacency, empty rows left at zero
    A = nx.to_numpy_array(G1, dtype=np.float64)
    d = A.sum(1)[:, None]
    d[d == 0] = 1
    return A / d


def exact_prior():
    """{frozenset of code node ids: probability} over every walk from the start node 0 to the end node -1."""
    mg = load_specs().additivemodel.model_graph
    names = list(mg.G)
    out = {}

    def walk(G1, cur, p, path):
        row = _transition(G1)[names.index(cur)]
        for j in np.nonzero(row > 0)[0]:
            nxt = names[j]
            q = p * row[j]
            if nxt == -1:
                key = frozenset(path)
                out[key] = out.get(key, 0.0) + q
                continue
            G2, _ = mg.update_dynamic_properties(copy.deepcopy(G1), nxt, None, None)
            walk(G2, nxt, q, path + [nxt])

    walk(copy.deepcopy(mg.G), 0, 1.0, [])
    return out


def column_prior(k):
    want = frozenset(TOKENS[t] for t in COLUMNS[int(round(k))].split())
    return exact_prior().get(want, 0.0)


def run(inputs, settings):
    return {"p": column_prior(inputs["k"])}
