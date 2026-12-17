# The flat 'gt-samples' line: additive_gt_rmse's mean RMSE, placed at a number of training samples that it
# does not depend on.
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "additive_gt_rmse", "model.py")
_spec = importlib.util.spec_from_file_location("additive_gt_rmse_model", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    base_inputs = {k: v for k, v in inputs.items() if k != "n_train"}
    return {"rmse_mean": _base.run(base_inputs, settings)["rmse_mean"]}
