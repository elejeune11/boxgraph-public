# Model 1 (Sections 2.3 and 2.5): a cell is Nsf straight stress fibres; each end of a fibre slides toward the
# other end at speed F / b(E(end)) (Eq. 12 with b from Eq. 5); a fibre shorter than l_min is replaced by a new
# one with both endpoints uniform in the disc of radius Rc around the cell centre (the mean of the fibres'
# midpoints). Protocol: endpoints uniform in the disc at the origin; 200 s equilibration; recentre; 50 s
# measurement; <v> = ensemble mean of the centre's x displacement / 50 s.
# Numerics: explicit steps in which no fibre end moves more than step_um; E floored at E_floor_frac * beta
# where a fibre end would sit on E <= 0 (only for gradients too steep for the modulus).
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_h11_{name}", os.path.join(_here, "..", name, "model.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_fric = _load("adhesion_friction_eq5")
FRICTION_KEYS = ("Nac", "kbar", "R", "ka", "kd0")


def end_speed(inputs, E):
    """Sliding speed of an adhesion (um/s) on modulus E (Pa): F / b(E)."""
    b = _fric.run({**{k: inputs[k] for k in FRICTION_KEYS}, "E": E}, {})["b"]  # pN s / nm
    return inputs["F"] / b * 1e-3


def disc(rng, n, R):
    r = R * np.sqrt(rng.random(n))
    th = 2.0 * np.pi * rng.random(n)
    return np.stack([r * np.cos(th), r * np.sin(th)], axis=-1)


def modulus(inputs, x, settings):
    return np.maximum(inputs["alpha"] * x + inputs["beta"], settings.get("E_floor_frac", 1e-3) * inputs["beta"])


def contract(P, inputs, settings, T, alive=None, step_hook=None):
    """Advance fibres P (cells, fibres, 2 ends, xy) by time T. Returns nothing; P is changed in place.
    step_hook(P, dt, dead) handles fibres shorter than l_min after each step."""
    t, step = 0.0, settings["step_um"]
    while t < T - 1e-12:
        E = modulus(inputs, P[..., 0], settings)
        s = end_speed(inputs, E)
        if alive is not None:
            s = np.where(alive[..., None], s, 0.0)
        smax = float(s.max()) if s.size else 0.0
        dt = T - t if smax <= 0 else min(step / smax, T - t)
        d = P[:, :, 1] - P[:, :, 0]
        L = np.sqrt((d ** 2).sum(-1))
        u = d / np.where(L > 0, L, 1.0)[..., None]
        P[:, :, 0] += u * (s[:, :, 0] * dt)[..., None]
        P[:, :, 1] -= u * (s[:, :, 1] * dt)[..., None]
        Lnew = L - (s[:, :, 0] + s[:, :, 1]) * dt
        dead = Lnew < inputs["ell_min"]
        if alive is not None:
            dead &= alive
        step_hook(P, dt, dead)
        t += dt


def run(inputs, settings):
    rng = np.random.default_rng(settings["seed"])
    N, M, Rc = int(settings["n_cells"]), int(round(inputs["Nsf"])), inputs["Rc"]
    P = np.empty((N, M, 2, 2))
    P[:, :, 0] = disc(rng, N * M, Rc).reshape(N, M, 2)
    P[:, :, 1] = disc(rng, N * M, Rc).reshape(N, M, 2)

    def replace(P, dt, dead):
        if dead.any():
            cm = P.mean(axis=(1, 2))
            ci, fi = np.nonzero(dead)
            P[ci, fi, 0] = cm[ci] + disc(rng, len(ci), Rc)
            P[ci, fi, 1] = cm[ci] + disc(rng, len(ci), Rc)

    contract(P, inputs, settings, settings["t_eq"], step_hook=replace)
    P -= P.mean(axis=(1, 2))[:, None, None, :]
    contract(P, inputs, settings, settings["t_meas"], step_hook=replace)
    cm = P.mean(axis=(1, 2))
    return {"v": float(cm[:, 0].mean() / settings["t_meas"]), "vy": float(cm[:, 1].mean() / settings["t_meas"])}
