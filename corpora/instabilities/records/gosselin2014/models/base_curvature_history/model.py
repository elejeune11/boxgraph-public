# The dimensionless curvature at the base kappa(s = 0) l against tU/l (Fig. 6), from the simulation
# of extrusion_elastica_rft as wrapped by extrusion_curves (same scheme and settings).
import importlib.util
from pathlib import Path


def _load():
    p = Path(__file__).parent.parent / "extrusion_curves" / "model.py"
    spec = importlib.util.spec_from_file_location("gosselin2014_extrusion_curves", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    return _load().run({"kappa0": inputs["kappa0"], "zeta_ratio": inputs["zeta_ratio"],
                        "at_kappa": inputs["at_kappa"]}, settings)
