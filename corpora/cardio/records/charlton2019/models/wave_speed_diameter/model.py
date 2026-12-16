import importlib.util
from pathlib import Path


def _eq3():
    spec = importlib.util.spec_from_file_location(
        "charlton2019_wave_speed_eq3", Path(__file__).resolve().parent.parent / "wave_speed_eq3" / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    args = {k: inputs[k] for k in ("k1", "k2", "c0", "c1", "c2", "rho", "age")}
    args["Rd"] = inputs["D"] / 20.0  # mm diameter -> cm radius
    return {"cd": _eq3().run(args, settings)["cd"]}


def symbolic():
    import sympy as sp
    k1, rho, D = sp.symbols("k1 rho D", positive=True)
    k2, c0, c1, c2, age = sp.symbols("k2 c0 c1 c2 age")
    Rd = D / 20
    k3 = c0 + c1 * age + c2 * age ** 2
    eh = Rd * (k1 * sp.exp(k2 * Rd) + k3)
    return {"cd": sp.sqrt(2 * eh / (3 * rho * Rd))}
