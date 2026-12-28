"""Counts the cells of the released folder: the specimens of the manifest whose three files are present, and
the pickled single sweeps by their file names (the pickles are never opened)."""

import json
import os
import re


def run(inputs, settings):
    root = os.environ["BOXGRAPH_SOURCE"]
    full = os.path.join(root, "full_sweeps")
    with open(os.path.join(full, "manifest_summary.json")) as f:
        manifest = json.load(f)
    n_cells = sum(
        all(os.path.isfile(os.path.join(full, entry[key])) for key in ("nwb_file", "sweeps_file", "metadata_file"))
        for entry in manifest.values()
    )
    names = sorted(os.listdir(os.path.join(root, "goncalves_sweeps")))
    n_pickled = sum(bool(re.fullmatch(r"ephys_cell_\d+_sweep_number_\d+\.pkl", name)) for name in names)
    return {"n_cells": float(n_cells), "n_pickled": float(n_pickled)}
