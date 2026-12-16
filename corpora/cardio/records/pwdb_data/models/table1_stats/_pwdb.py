# Our own reader for the released PWDB tables, shared by the adapters of this record. Nothing of the
# release is copied: the adapters read the CSV files from $BOXGRAPH_SOURCE every time they run.
#
#   pwdb_model_configs.csv     one row per subject: model inputs (header row 1, 'Subject Number', ...)
#   pwdb_model_variations.csv  one row per subject: SUBJECT NUMBER, AGE, then the variation (-1, 0, +1 SD)
#                              of DIA, HR, LVET, MBP, PWV, SV from the age group's mean
#   pwdb_haemod_params.csv     one row per subject: haemodynamic parameters of the simulated waves
#   pwdb_pw_indices.csv        one row per subject: pulse wave indexes per site (e.g. 'Digital_RI')
#   geo/pwdb_geo_NNNN.csv      one file per subject: 116 segments with length (m), inlet and outlet radius (m),
#                              and the terminal windkessel compliance 'peripheral_c' and resistance
#                              'peripheral_r' (0 where a segment has no windkessel)
# Column names are matched after stripping spaces; empty cells and 'NaN' read as nan.
import csv
import math
import os
import pathlib

AGES = (25, 35, 45, 55, 65, 75)


def root():
    return pathlib.Path(os.environ["BOXGRAPH_SOURCE"])


def _num(text):
    t = text.strip()
    if t == "" or t.lower() == "nan":
        return math.nan
    return float(t)


def table(name, columns=None):
    """{column name: [value per row]} of a released CSV table, rows in file order."""
    with open(root() / name, newline="") as f:
        reader = csv.reader(f)
        head = [h.strip() for h in next(reader)]
        want = list(range(len(head))) if columns is None else [head.index(c) for c in columns]
        out = {head[i]: [] for i in want}
        for row in reader:
            for i in want:
                out[head[i]].append(_num(row[i]))
    return out


def geo(subject):
    """Rows of the geometry file of one subject, as dicts keyed by the stripped header."""
    with open(root() / "geo" / f"pwdb_geo_{subject:04d}.csv", newline="") as f:
        reader = csv.reader(f)
        head = [h.strip() for h in next(reader)]
        return [{h: _num(v) for h, v in zip(head, row)} for row in reader]


def geo_files():
    return sorted((root() / "geo").glob("pwdb_geo_*.csv"))


VARIED = ("DIA", "HR", "LVET", "MBP", "PWV", "SV")


def variations():
    """(subject numbers, ages, {property: [variation per subject]}) from pwdb_model_variations.csv."""
    t = table("pwdb_model_variations.csv")
    return [int(s) for s in t["SUBJECT NUMBER"]], t["AGE"], {k: t[k] for k in VARIED}


def find(var, age_of, age, **levels):
    """Index of the one subject of this age whose variations are the given levels (0 where not given)."""
    hits = [i for i in range(len(age_of))
            if age_of[i] == age and all(var[k][i] == levels.get(k, 0) for k in VARIED)]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} subjects at age {age} with variations {levels}")
    return hits[0]


def mean(v):
    v = [x for x in v if not math.isnan(x)]
    return sum(v) / len(v) if v else math.nan


def sd(v):
    """Sample standard deviation (n - 1), as MATLAB's std."""
    v = [x for x in v if not math.isnan(x)]
    if len(v) < 2:
        return math.nan
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def polyfit(x, y, degree):
    """Least-squares polynomial coefficients [c0, c1, ...] (c0 + c1 x + ...), by the normal equations."""
    n = degree + 1
    A = [[sum(xi ** (i + j) for xi in x) for j in range(n)] for i in range(n)]
    b = [sum(yi * xi ** i for xi, yi in zip(x, y)) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p], b[c], b[p] = A[p], A[c], b[p], b[c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            A[r] = [a - f * ac for a, ac in zip(A[r], A[c])]
            b[r] -= f * b[c]
    out = [0.0] * n
    for r in reversed(range(n)):
        out[r] = (b[r] - sum(A[r][k] * out[k] for k in range(r + 1, n))) / A[r][r]
    return out
