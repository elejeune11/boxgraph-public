# Adapter (our code): counts and factors of the released additive model, read from the objects the
# code builds (model_specs.additivemodel) and from one run of a compiled model:
#   n_models      number of component sets with non-zero prior (exact walk, models/additive_prior)
#   n_params      additivemodel.total_params (graph_model.py line 316: node_prior_bounds.shape[1])
#   n_components  additivemodel.n_components (graph_model.py line 317: len(theta_partition))
#   p_n1          prior probability that the noise component is n1 (node 100)
#   c_pos, c_neg  the model graph's pos_coupling_factor and neg_coupling_factor (graph_model.py 47-48)
#   n_grid        number of t points of a compiled model's run_model (additive_model_compiler.py line 98)
#   n_noise       number of components of model_dict that are not additive_model_ids (model_specs.py lines
#                 14-26): the noise components (added by the audit of 2026-12-22)
import importlib.util
import os

import numpy as np

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "additive_prior", "model.py")
_spec = importlib.util.spec_from_file_location("schroder_code_additive_prior", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    ms = _base.load_specs()
    am = ms.additivemodel
    prior = _base.exact_prior()
    np.random.seed(int(settings["seed"]))
    t, _ = am.sample_model(max_len_token=int(settings["max_len_token"])).run_model()
    return {
        "n_models": float(sum(1 for p in prior.values() if p > 0)),
        "n_params": float(am.total_params),
        "n_components": float(am.n_components),
        "p_n1": float(sum(p for m, p in prior.items() if 100 in m)),
        "c_pos": float(am.model_graph.pos_coupling_factor),
        "c_neg": float(am.model_graph.neg_coupling_factor),
        "n_grid": float(len(t)),
        "n_noise": float(len(am.model_dict) - len(am.additive_model_ids)),
    }
