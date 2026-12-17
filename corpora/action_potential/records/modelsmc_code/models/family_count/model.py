"""Adapter: the family distribution of App. F.5 from the release's classification,
main_results/allen_posterior_mass_analysis/allen_classified.csv (one row per classified particle,
written by analysis/allen_cr/02_classify_particles.ipynb). The release prints the distribution in
no script; this counts the rows whose family_id equals settings["family"] (all rows when it is
null) and gives the share of all rows in percent. Read with the csv module."""
import csv
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_FILE = "main_results/allen_posterior_mass_analysis/allen_classified.csv"


def _source():
    src = os.environ.get("BOXGRAPH_SOURCE")
    if src and os.path.isdir(src):
        return os.path.abspath(src)
    d = _HERE
    for _ in range(10):
        cand = os.path.join(d, "corpus", "action_potential", "code", "modelsmc_code")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise FileNotFoundError("modelsmc_code source folder")


def run(inputs, settings):
    with open(os.path.join(_source(), _FILE), newline="") as fh:
        fams = [r["family_id"].strip() for r in csv.DictReader(fh)]
    fam = settings.get("family")
    n = len(fams) if fam is None else sum(f == fam for f in fams)
    return {"count": float(n), "total": float(len(fams)), "share": 100.0 * n / len(fams)}
