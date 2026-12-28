"""Counts the sweeps listed in one specimen's released sweep table (a JSON list, one entry per sweep)."""

import json
import os


def run(inputs, settings):
    specimen = int(round(inputs["specimen"]))
    path = os.path.join(os.environ["BOXGRAPH_SOURCE"], "full_sweeps", f"specimen_{specimen}_sweeps.json")
    with open(path) as f:
        table = json.load(f)
    return {"n_sweeps": float(len(table))}
