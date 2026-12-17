"""Adapter: the Nernst potentials as the released notebook code/nernst_potentials.ipynb computes them.
The notebook's own code cells are executed from BOXGRAPH_SOURCE: cell 2 (numpy), cell 3 (R and F), then
the cells named in settings["cells"] in that order; each assigns E_Na, E_K or E_Ca in volts. Their
print() calls are silenced. Returns the potentials in mV."""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))


def _source():
    src = os.environ.get("BOXGRAPH_SOURCE")
    if src and os.path.isdir(src):
        return os.path.abspath(src)
    d = _HERE
    for _ in range(10):
        cand = os.path.join(d, "corpus", "action_potential", "code", "bernaerts_code")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise FileNotFoundError("bernaerts_code source folder")


def run(inputs, settings):
    nb = json.load(open(os.path.join(_source(), "code", "nernst_potentials.ipynb")))
    cells = nb["cells"]
    ns = {"print": lambda *a, **k: None}
    for i in [2, 3] + list(settings["cells"]):
        if cells[i]["cell_type"] != "code":
            raise ValueError(f"cell {i} is not a code cell")
        exec(compile("".join(cells[i]["source"]), f"nernst_potentials.ipynb[{i}]", "exec"), ns)
    return {"E_Na": ns["E_Na"] * 1e3, "E_K": ns["E_K"] * 1e3, "E_Ca": ns["E_Ca"] * 1e3}
