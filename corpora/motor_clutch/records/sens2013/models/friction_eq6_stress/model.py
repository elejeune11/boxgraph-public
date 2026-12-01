# Eq. 6 per unit area in dimensional variables: n_area f* times the normalized force of friction_eq6,
# with v~ = v/v_beta = v k_b/(k_off^0 f*) and r_on = k_on/k_off^0 (Eq. 3). pN/nm * nm/s / (1/s * pN) is
# dimensionless; n_area (1/um^2) * f* (pN) is pN/um^2.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "sens2013_friction_eq6", os.path.join(_HERE, "..", "friction_eq6", "model.py"))
E6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E6)


def run(inputs, settings):
    i = inputs
    vt = i["v"] * i["kb"] / (i["koff0"] * i["fstar"])
    ron = i["kon"] / i["koff0"]
    F = E6.run({"vt": vt, "ron": ron}, settings)["F"]
    return {"sigma": i["n_area"] * i["fstar"] * F}
