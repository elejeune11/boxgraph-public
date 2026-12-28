"""Root-mean-square difference between a simulated current and one cell's recording under one
protocol, for the cell-specific and for the averaged-data hERG model. Our code (audit of
2026-12-22): the released scripts compute only the eq. F.10 error (see ../trace_error); the caption
written by Figures/table_f_12/results_to_latex_tables.m (line 42) says the matrix it holds is a
'square root of mean square difference'. Simulation, parameters and scaling as in trace_error
(../trace_error/_hh.py). Reads the released protocols, recordings and chains from $BOXGRAPH_SOURCE."""
import importlib.util
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("beattie_code_hh", os.path.join(_HERE, "..", "trace_error", "_hh.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at {x}")


def _keep(y, starts, ends):
    """[y(s1:e1); ...; y(s9:end)] with 1-based inclusive bounds (the last section runs to the end)."""
    ends = list(ends) + [len(y)]
    return np.concatenate([y[H.whole(a, "sample index") - 1:H.whole(b, "sample index")] for a, b in zip(starts, ends)])


def _rms(sim, exp):
    return float(np.sqrt(np.sum((exp - sim) ** 2) / len(sim)))


def run(inputs, settings):
    protocol = settings["protocol"]
    cell = H.whole(inputs["cell"], "cell number")
    ref = H.exp_ref_of(cell)
    temp = _at(inputs["T"], cell)
    consts = (inputs["R"], inputs["F"], inputs["K_i"], inputs["K_o"])
    sub = int(settings.get("substeps", 1))
    starts = [y for _, y in sorted(zip(inputs["keep_start"]["x"], inputs["keep_start"]["y"]))]
    ends = [y for _, y in sorted(zip(inputs["keep_end"]["x"], inputs["keep_end"]["y"]))]

    p_cell = H.ml_params(ref)
    p_avg = H.ml_params("average")
    E = H.recording(protocol, ref)
    I = H.current(p_cell, protocol, temp, consts, sub)
    I_av = H.current(p_avg, protocol, temp, consts, sub)
    D_sine = H.recording("sine_wave", ref)
    I_av_sine = I_av if protocol == "sine_wave" else H.current(p_avg, "sine_wave", temp, consts, sub)
    s = H.grid_scale(D_sine, I_av_sine, inputs["a_start"], inputs["a_step"], inputs["a_end"],
                     int(settings.get("index_offset", 1)))
    I_av = s * I_av
    if protocol == "sine_wave" and settings.get("drop_spikes", True):
        E, I, I_av = (_keep(v, starts, ends) for v in (E, I, I_av))
    return {"rms_specific": _rms(I, E), "rms_average": _rms(I_av, E)}
