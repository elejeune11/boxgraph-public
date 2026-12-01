# Model 2 (Sections 2.4 and 2.5): fibres contract as in model 1 (Eq. 12) and disappear below l_min, without
# replacement; new fibres appear at the escape rate K = int_cell p_sf(E) dA (Eqs. 15-16), p_sf = k_ac / 2
# (Eqs. 13-14), each with its two adhesions placed in the disc of radius Rc around the cell centre with
# probability density proportional to k_ac(E) (Eq. 17). The cell centre is the mean of the fibres' midpoints;
# a cell with no fibres keeps its last centre. Protocol: Nsf fibres with endpoints uniform in the disc at the
# origin; 200 s equilibration; recentre; 50 s measurement.
# Numerics: steps as in model 1 (no fibre end moves more than step_um; at most dt_max); births in a step are
# Poisson with K frozen at the start of the step (Gillespie with a rate that changes only as the cell moves);
# K by the midpoint rule over n_quad strips of the disc.
import importlib.util
import os

import numpy as np
from scipy.special import expit

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_h11_{name}", os.path.join(_here, "..", name, "model.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_m1 = _load("cell_model1_sim")


def kac(inputs, E):
    return inputs["pmin"] + (inputs["pmax"] - inputs["pmin"]) * expit(inputs["gamma"] * (E - inputs["E0"]))


def run(inputs, settings):
    rng = np.random.default_rng(settings["seed"])
    N, M0, Rc = int(settings["n_cells"]), int(round(inputs["Nsf"])), inputs["Rc"]
    cap = max(int(settings.get("capacity", 64)), M0)
    P = np.zeros((N, cap, 2, 2))
    alive = np.zeros((N, cap), dtype=bool)
    P[:, :M0, 0] = _m1.disc(rng, N * M0, Rc).reshape(N, M0, 2)
    P[:, :M0, 1] = _m1.disc(rng, N * M0, Rc).reshape(N, M0, 2)
    alive[:, :M0] = True
    centre = np.zeros((N, 2))

    nq = int(settings["n_quad"])
    du = 2.0 * Rc / nq
    u = -Rc + du * (np.arange(nq) + 0.5)
    w = 2.0 * np.sqrt(np.maximum(Rc ** 2 - u ** 2, 0.0)) * du  # strip areas, um^2

    def escape_rate(xc):
        E = _m1.modulus(inputs, xc[:, None] + u[None, :], settings)
        return (0.5 * kac(inputs, E) * w[None, :]).sum(axis=1)  # 1/s

    def sample_adhesions(cells):
        """One adhesion per entry of `cells`, density proportional to k_ac(E) in the disc around the centre."""
        out = np.empty((len(cells), 2))
        todo = np.arange(len(cells))
        while todo.size:
            pts = centre[cells[todo]] + _m1.disc(rng, todo.size, Rc)
            E = _m1.modulus(inputs, pts[:, 0], settings)
            ok = rng.random(todo.size) < kac(inputs, E) / max(inputs["pmax"], inputs["pmin"])
            out[todo[ok]] = pts[ok]
            todo = todo[~ok]
        return out

    state = {"P": P, "alive": alive, "count_time": 0.0, "record": False}

    def update_centre():
        a = state["alive"]
        n = a.sum(axis=1)
        mids = state["P"].mean(axis=2)  # (N, cap, 2)
        s = (mids * a[..., None]).sum(axis=1)
        has = n > 0
        centre[has] = s[has] / n[has, None]

    def births(dt):
        nb = rng.poisson(escape_rate(centre[:, 0]) * dt)
        while nb.any():
            cells = np.nonzero(nb)[0]
            a = state["alive"]
            if (a[cells].all(axis=1)).any():
                raise RuntimeError("fibre capacity exhausted within one dt_max chunk; raise `capacity`")
            slot = np.argmax(~a[cells], axis=1)
            state["P"][cells, slot, 0] = sample_adhesions(cells)
            state["P"][cells, slot, 1] = sample_adhesions(cells)
            a[cells, slot] = True
            nb[cells] -= 1

    def hook(P, dt, dead):
        state["alive"][dead] = False
        update_centre()
        births(dt)
        update_centre()
        if state["record"]:
            state["count_time"] += state["alive"].sum() * dt

    def advance(T):
        t = 0.0
        while t < T - 1e-12:
            dt = min(settings["dt_max"], T - t)
            a = state["alive"]
            if a.sum(axis=1).max() > a.shape[1] - 32:  # keep free slots for this chunk's births
                c = a.shape[1]
                state["P"] = np.concatenate([state["P"], np.zeros((N, c, 2, 2))], axis=1)
                state["alive"] = np.concatenate([a, np.zeros((N, c), dtype=bool)], axis=1)
            # contract() steps by step_um within dt; births and deaths are handled after each of its steps
            _m1.contract(state["P"], inputs, settings, dt, alive=state["alive"], step_hook=hook)
            t += dt

    advance(settings["t_eq"])
    shift = centre.copy()
    state["P"] -= shift[:, None, None, :]
    centre -= shift
    state["record"] = True
    advance(settings["t_meas"])
    T = settings["t_meas"]
    return {"v": float(centre[:, 0].mean() / T), "vy": float(centre[:, 1].mean() / T),
            "Nsf_mean": float(state["count_time"] / (N * T))}
