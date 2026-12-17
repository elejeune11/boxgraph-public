"""Our Python port of the released MATLAB/C code of Beattie et al. (2018) (mirams/sine-wave).

Nothing here is copied from the release: it re-implements, line by line, what these files do:

  Code/MexHH.c, lines 32-93 and 96-257   the four-state HH-style hERG model (CVODE, protocol 1 = the
                                          analytic sine-wave protocol with a 0.1 ms shift; other
                                          protocols read sample by sample, v = pr[floor(10 t) + 9])
  Code/SimulatingData.m, lines 1-277      initial conditions, protocol numbers, Nernst E_K, I = g O (V - E_K)
  Code/FindingBestFitsAfterMCMC.m 1-33,   the maximum-likelihood row of the MCMC chain(s) of a cell
  Code/GettingAllParameters.m 8-11
  Code/CalculatingGoodnessOfFit*.m        the error (eq. F.10) and the average model's conductance scaling
  Code/PlottingSteadyActivationPeakCurrentCurves4.m 182-202, 292-294   the Pr3 peak-tail I-V

The released data (protocols, recordings, chains) are read from the code folder, $BOXGRAPH_SOURCE.

The state equations are linear at a fixed voltage, so they are solved exactly over each interval
where the clamp is constant (matrix exponential), which is what CVODE (rtol = atol = 1e-8, max step
0.1 ms) approximates. Inside the analytic sine section of protocol 1 the voltage varies within a
0.1 ms sample; there each sample is split into `substeps` pieces, each advanced with the matrix
exponential at the piece's mid-point voltage (second-order Magnus), refined in refinements.yaml.
Units: ms, mV, rates 1/ms; currents in the recordings' unit (nA).
"""
import glob
import math
import os
import re

import numpy as np
from scipy.io import loadmat

DT = 0.1                    # ms: SimulatingData.m builds T = [0:0.1:ProtocolLength]
SHIFT = 0.1                 # ms: MexHH.c line 102, `double shift = 0.1;`
_CACHE = {}


def source():
    return os.environ["BOXGRAPH_SOURCE"]


def load_vector(rel):
    """A released .mat file holding one vector (MATLAB importdata of a one-variable file)."""
    key = ("vec", rel)
    if key not in _CACHE:
        d = loadmat(os.path.join(source(), rel))
        keys = [k for k in d if not k.startswith("__")]
        if len(keys) != 1:
            raise ValueError(f"{rel}: expected one variable, found {keys}")
        _CACHE[key] = np.asarray(d[keys[0]], dtype=float)
    return _CACHE[key]


def exp_ref_of(cell):
    """ExperimentalData/cell_index.txt: 'cell 5 = 16713110'. A cell number is a label: a value that is
    not a whole number names no cell."""
    whole(cell, "cell number")
    with open(os.path.join(source(), "ExperimentalData", "cell_index.txt")) as f:
        for line in f:
            m = re.match(r"\s*cell\s+(\d+)\s*=\s*(\S+)", line)
            if m and int(m.group(1)) == int(round(cell)):
                return m.group(2)
    raise ValueError(f"cell {cell} not in cell_index.txt")


def whole(x, what):
    """Labels and sample indices are whole numbers; anything else is refused."""
    if abs(x - round(x)) > 1e-9:
        raise ValueError(f"{what} must be a whole number, got {x}")
    return int(round(x))


def ml_params(exp_ref):
    """FindingBestFitsAfterMCMC.m: concatenate every MCMCLikelihood_<ref>_hh_sine_wave* file (in the
    order MATLAB's dir lists them, by name) and its MCMCChain_ twin; then `[i,v] = max(likelihood);
    P = chain(v,:)` (MATLAB's max returns the first maximum)."""
    key = ("ml", exp_ref)
    if key not in _CACHE:
        folder = os.path.join(source(), "MCMCResults")
        names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(folder, "*")))
        lik, chain = [], []
        for n in names:
            if re.search("MCMCLikelihood_" + exp_ref + "_hh_sine_wave", n):
                lik.append(load_vector(os.path.join("MCMCResults", n)).ravel())
                chain.append(load_vector(os.path.join("MCMCResults", n.replace("MCMCLikelihood", "MCMCChain"))))
        if not lik:
            raise ValueError(f"no MCMC chain for {exp_ref}")
        lik, chain = np.concatenate(lik), np.vstack(chain)
        _CACHE[key] = chain[int(np.argmax(lik))].copy()
    return _CACHE[key]


def generator(p, v):
    """MexHH.c lines 216-253: y1, y2, y3 and y4 = 1 - y1 - y2 - y3 (y3 is the open probability).
    p = [P0..P7] as the Mex file names them (the paper's P1..P8)."""
    k43 = p[0] * np.exp(p[1] * v)
    k34 = p[2] * np.exp(-p[3] * v)
    k32 = p[4] * np.exp(p[5] * v)
    k23 = p[6] * np.exp(-p[7] * v)
    k12, k21, k41, k14 = k43, k34, k32, k23
    z = np.zeros_like(np.asarray(v, dtype=float))
    q = np.array([
        [-(k12 + k14), k21, z, k41],
        [k12, -(k21 + k23), k32, z],
        [z, k23, -(k34 + k32), k43],
        [k14, z, k34, -(k41 + k43)],   # d y4/dt = -(dy1 + dy2 + dy3)
    ], dtype=float)
    return np.moveaxis(q, (0, 1), (-2, -1)) if q.ndim > 2 else q


def sine_voltage(t):
    """MexHH.c lines 108-155, protocol 1 (vectorised over t, ms)."""
    s = SHIFT
    c = [54.0, 26.0, 10.0, 0.007 / (2 * math.pi), 0.037 / (2 * math.pi), 0.19 / (2 * math.pi)]
    t = np.asarray(t, dtype=float)
    v = np.full(t.shape, np.nan)
    v[(t >= 0) & (t < 250 + s)] = -80
    v[(t >= 250 + s) & (t < 300 + s)] = -120
    v[(t >= 300 + s) & (t < 500 + s)] = -80
    v[(t >= 500 + s) & (t < 1500 + s)] = 40
    v[(t >= 1500 + s) & (t < 2000 + s)] = -120
    v[(t >= 2000 + s) & (t < 3000 + s)] = -80
    m = (t >= 3000 + s) & (t < 6500 + s)
    tt = t[m] - 2500 - s
    v[m] = (-30 + c[0] * np.sin(2 * math.pi * c[3] * tt) + c[1] * np.sin(2 * math.pi * c[4] * tt)
            + c[2] * np.sin(2 * math.pi * c[5] * tt))
    v[(t >= 6500 + s) & (t < 7000 + s)] = -120
    v[(t >= 7000 + s) & (t < 8000 + s)] = -80
    return v


def open_probability(p, protocol, n, substeps=1):
    """The Mex output X: n values; X[k] is y3 at t = k*0.1 ms for k >= 1 (MexHH.c line 85) and
    X[0] = 0, the element the Mex loop (k = 1 .. N-1) never writes. Initial state y1 = y2 = y3 = 0
    (SimulatingData.m line 16, model_type 35), so y4 = 1."""
    p = np.asarray(p, dtype=float)
    x = np.array([0.0, 0.0, 0.0, 1.0])
    out = np.zeros(n)
    if protocol == "sine_wave":
        # piece j of sample k spans [k*DT + j*h, k*DT + (j+1)*h]; its voltage is the mid-point's
        sub = int(substeps)
        h = DT / sub
        tmid = (np.arange(n - 1)[:, None] * DT + (np.arange(sub)[None, :] + 0.5) * h).ravel()
        volts = sine_voltage(tmid)
    else:
        # a protocol read from a file: v = pr[floor(10 t) + 9], sample k of the file on [k DT, (k+1) DT)
        sub, h = 1, DT
        volts = load_vector(os.path.join("Protocols", protocol + "_protocol.mat")).ravel()[: n - 1]
    # constant runs of the clamp, each solved in one go (eigen-decomposition of the generator);
    # the pieces of short runs are advanced one by one with their exact propagators
    change = np.flatnonzero(np.diff(volts)) + 1
    starts = np.r_[0, change]
    ends = np.r_[change, len(volts)]
    lengths = ends - starts
    short_v = np.unique(volts[starts[lengths < 16]])
    mats = _propagators(p, short_v, h)
    for a, b in zip(starts, ends):
        v = volts[a]
        m = b - a
        if m < 16:
            mat = mats[np.searchsorted(short_v, v)]
            for k in range(a, b):
                x = mat @ x
                if (k + 1) % sub == 0:
                    out[(k + 1) // sub] = x[2]
            continue
        w, vec = np.linalg.eig(generator(p, v))
        c = np.linalg.solve(vec, x.astype(complex))
        tt = np.arange(1, m + 1) * h
        states = ((np.exp(np.outer(tt, w)) * c) @ vec.T).real
        idx = np.arange(a + 1, b + 1)
        sel = idx % sub == 0
        out[idx[sel] // sub] = states[sel, 2]
        x = states[-1]
    return out


def _propagators(p, volts, h):
    """exp(Q(v) h) for many v at once, through the eigen-decomposition of Q (real distinct
    eigenvalues: the scheme obeys detailed balance, k12 k23 k34 k41 = k14 k43 k32 k21)."""
    if len(volts) == 0:
        return np.zeros((0, 4, 4))
    q = generator(p, np.asarray(volts, dtype=float))
    if q.ndim == 2:
        q = q[None]
    w, vec = np.linalg.eig(q)
    inv = np.linalg.inv(vec)
    return np.real(vec @ (np.exp(w * h)[..., None] * inv))


def reversal(temperature, r_gas, faraday, k_in, k_out):
    """SimulatingData.m lines 8 and 247-253: T = 273.15 + temperature; erev = (R T / F) log(k_o / K_i)."""
    return (r_gas * (273.15 + temperature) / faraday) * math.log(k_out / k_in)


def current(params, protocol, temperature, consts, substeps=1):
    """SimulatingData.m line 274: I = g X (V - Vr), g the last parameter, V the protocol vector read
    from Protocols/<protocol>_protocol.mat (for the sine wave too, as every calling script passes it)."""
    V = load_vector(os.path.join("Protocols", protocol + "_protocol.mat")).ravel()
    X = open_probability(params[:8], protocol, len(V), substeps)
    erev = reversal(temperature, *consts)
    return params[-1] * X * (V - erev)


def recording(protocol, exp_ref):
    sub = "average" if exp_ref == "average" else exp_ref
    return load_vector(os.path.join("ExperimentalData", sub,
                                    f"{protocol}_{exp_ref}_dofetilide_subtracted_leak_subtracted.mat")).ravel()


def drop_spikes(y):
    """objective_without_capacitance.m line 137 and CalculatingGoodnessOfFitSineWave.m lines 355-356:
    J = [I(1:2499); I(2549:2999); ...; I(70049:end)] (MATLAB 1-based, inclusive)."""
    keep = [(1, 2499), (2549, 2999), (3049, 4999), (5049, 14999), (15049, 19999), (20049, 29999),
            (30049, 64999), (65049, 69999), (70049, len(y))]
    return np.concatenate([y[a - 1:b] for a, b in keep])


def f10(sim, exp):
    """CalculatingGoodnessOfFit*.m: sum((sqrt((F-J).^2)))/length(J), eq. F.10."""
    return float(np.sum(np.sqrt((exp - sim) ** 2)) / len(sim))


def grid_scale(target, sim, a0, da, a1, index_offset):
    """CalculatingGoodnessOfFit*.m, e.g. ActionPotential.m lines 107-121:
    for a = a0:da:a1, Diff(c) = sum((D - a I).^2)/length(I); [i,v] = min(Diff); s = v*da + a0.
    MATLAB's v is 1-based, so s is the grid value one step above the minimiser (index_offset = 1, as
    coded); index_offset = 0 gives the minimiser itself."""
    n = int(math.floor((a1 - a0) / da + 1e-9)) + 1
    a = a0 + da * np.arange(n)
    # sum((D - a I)^2) for every a at once
    dd, di, ii = float(np.dot(target, target)), float(np.dot(target, sim)), float(np.dot(sim, sim))
    diff = (dd - 2 * a * di + a * a * ii) / len(sim)
    v = int(np.argmin(diff)) + 1            # MATLAB index
    return (v - 1 + index_offset) * da + a0
