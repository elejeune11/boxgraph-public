# The paper's printed MATLAB program (p. 3), translated to numpy.
# v in mV, t in ms; a, b, d and I are numbers on the paper's mV / ms scale.
# MATLAB's rand/randn streams cannot be reproduced: numpy's generator is
# seeded with `seed`, so a run is deterministic but not the paper's draw.
import numpy as np


def run(inputs, settings):
    rng = np.random.default_rng(int(settings["seed"]))
    ne, ni = int(round(inputs["Ne"])), int(round(inputs["Ni"]))
    n = ne + ni
    re = rng.random(ne)
    ri = rng.random(ni)
    a = np.concatenate([inputs["a_e"] * np.ones(ne), inputs["a_i"] + inputs["a_i_span"] * ri])
    b = np.concatenate([inputs["b_e"] * np.ones(ne), inputs["b_i"] + inputs["b_i_span"] * ri])
    c = np.concatenate([inputs["c_e"] + inputs["c_e_span"] * re**2, inputs["c_i"] * np.ones(ni)])
    d = np.concatenate([inputs["d_e"] + inputs["d_e_span"] * re**2, inputs["d_i"] * np.ones(ni)])
    # S=[0.5*rand(Ne+Ni,Ne), -rand(Ne+Ni,Ni)]
    S = np.concatenate([inputs["w_e"] * rng.random((n, ne)), -rng.random((n, ni))], axis=1)
    v = inputs["v0"] * np.ones(n)
    u = b * v
    vpeak = inputs["v_peak"]
    k1, k0 = inputs["k1"], inputs["k0"]  # the printed 5 and 140 of the program's v update
    dt_v, dt_u = float(settings["dt_v"]), float(settings["dt_u"])
    nu = int(round(1.0 / dt_u))           # u steps per 1 ms loop step
    nv = int(round(dt_u / dt_v))          # v steps before each u step
    n_spikes = 0
    t_max = int(round(settings["t_max"]))
    with np.errstate(over="ignore", invalid="ignore"):
        for _t in range(t_max):           # for t=1:1000, one loop step per ms
            I = np.concatenate([inputs["noise_e"] * rng.standard_normal(ne),
                                inputs["noise_i"] * rng.standard_normal(ni)])
            fired = np.flatnonzero(v >= vpeak)
            n_spikes += fired.size
            v[fired] = c[fired]
            u[fired] = u[fired] + d[fired]
            I = I + S[:, fired].sum(axis=1)
            for _k in range(nu):
                for _j in range(nv):
                    v = v + dt_v * (0.04 * v**2 + k1 * v + k0 - u + I)
                u = u + dt_u * a * (b * v - u)
    if not np.all(np.isfinite(v)) or not np.all(np.isfinite(u)):
        return {"rate": float("nan")}
    return {"rate": n_spikes / (n * t_max * 1e-3)}
