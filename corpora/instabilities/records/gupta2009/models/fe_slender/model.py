# Rigorous FE formulation of Gupta et al. (2009), Sections 2, 2.1 and 5.
# Slender column: Eqs. (1)-(13), [ke]NL of Eq. 6, [ge] from Eq. 7, iterative solution of Section 2.1.
# Shear flexible column (used by the fe_shear* models): Eqs. (20)-(25), [ke]NL of Eq. 21.
# Nondimensional: L = 1, EI = 1, so lambda = P L^2 / EI = P (Eq. 13); r = L / beta, EA = EI / r^2.
# The run of this file is the slender column at one central deflection ratio a/r.
import os

# small dense matrices: one BLAS thread is much faster than many
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402
from scipy.linalg import eigh  # noqa: E402

# boundary conditions on w (and theta), Tables 1 and 9; u(0) = u(L) = 0 always
BC_SLENDER = {
    "H-H": [("w", 0), ("w", 1)],
    "C-C": [("w", 0), ("dw", 0), ("w", 1), ("dw", 1)],
    "C-H": [("w", 0), ("dw", 0), ("w", 1)],
    "H-G1": [("w", 0)],
    "H-G2": [("w", 0), ("dw", 1)],
    "C-G1": [("w", 0), ("dw", 0)],
    "C-G2": [("w", 0), ("dw", 0), ("dw", 1)],
}
BC_SHEAR = {
    "H-H": [("w", 0), ("w", 1)],
    "C-C": [("w", 0), ("dw", 0), ("w", 1), ("dw", 1), ("t", 0), ("t", 1)],
    "C-H": [("w", 0), ("dw", 0), ("t", 0), ("w", 1)],
    "H-G1": [("w", 0)],
    "H-G2": [("w", 0), ("dw", 1), ("t", 1)],
    "C-G1": [("w", 0), ("dw", 0)],
    "C-G2": [("w", 0), ("dw", 0), ("t", 0), ("dw", 1), ("t", 1)],
}

_GX, _GW = np.polynomial.legendre.leggauss(6)
_GX = 0.5 * (_GX + 1.0)
_GW = 0.5 * _GW


def _herm(s, h):
    """Cubic (Eq. 8, 9) in Hermite form: values, d/dx, d2/dx2 for nodal dofs (f1, f1', f2, f2')."""
    N = np.array([1 - 3 * s**2 + 2 * s**3, h * (s - 2 * s**2 + s**3), 3 * s**2 - 2 * s**3, h * (-(s**2) + s**3)])
    dN = np.array([-6 * s + 6 * s**2, h * (1 - 4 * s + 3 * s**2), 6 * s - 6 * s**2, h * (-2 * s + 3 * s**2)]) / h
    d2N = np.array([-6 + 12 * s, h * (-4 + 6 * s), 6 - 12 * s, h * (-2 + 6 * s)]) / h**2
    return N, dN, d2N


class Mesh:
    def __init__(self, n_el, fields):
        # fields: list of (name, kind), kind 'herm' (nodal f, f') or 'lin' (nodal f)
        self.n_el = n_el
        self.h = 1.0 / n_el
        self.fields = dict(fields)
        self.order = [f for f, _ in fields]
        names = []
        for f, kind in fields:
            names.append(f)
            if kind == "herm":
                names.append("d" + f)
        self.node_names = names
        self.nd = len(names)
        self.ndof = self.nd * (n_el + 1)
        # local numbering: the fields one after another
        self.slices, start = {}, 0
        for f in self.order:
            n = 4 if self.fields[f] == "herm" else 2
            self.slices[f] = slice(start, start + n)
            start += n
        self.nloc = start
        self.loc = np.array([np.concatenate([self.elem_dofs(f, e) for f in self.order]) for e in range(n_el)])

    def dof(self, name, node):
        return node * self.nd + self.node_names.index(name)

    def elem_dofs(self, f, e):
        if self.fields[f] == "herm":
            return [self.dof(f, e), self.dof("d" + f, e), self.dof(f, e + 1), self.dof("d" + f, e + 1)]
        return [self.dof(f, e), self.dof(f, e + 1)]

    def basis(self, f, s):
        if self.fields[f] == "herm":
            return _herm(s, self.h)
        return np.array([1 - s, s]), np.array([-1.0, 1.0]) / self.h, np.zeros(2)

    def lrow(self, f, deriv, s):
        v = np.zeros(self.nloc)
        v[self.slices[f]] = self.basis(f, s)[deriv]
        return v


def assemble(mesh, r, d=None, shear=None):
    """[K]NL (Eq. 6, or Eq. 21 with shear = (k, nu)) at the state d (None: linear [K]L) and [G] (Eq. 7)."""
    ne = mesh.n_el
    dl = d[mesh.loc] if d is not None else np.zeros((ne, mesh.nloc))
    Ke = np.zeros((ne, mesh.nloc, mesh.nloc))
    Ge = np.zeros((mesh.nloc, mesh.nloc))
    for s, wg in zip(_GX, _GW):
        wt = wg * mesh.h
        du = mesh.lrow("u", 1, s)
        dw = mesh.lrow("w", 1, s)
        up = dl @ du
        wp = dl @ dw
        if shear is None:
            # Eq. 6: vector (u', w', w'')
            B = np.array([du, dw, mesh.lrow("w", 2, s)])
            M = np.zeros((ne, 3, 3))
            M[:, 0, 0] = 1 / r**2
            M[:, 0, 1] = M[:, 1, 0] = wp / (2 * r**2)
            M[:, 1, 1] = up / (2 * r**2) + wp**2 / (2 * r**2)
            M[:, 2, 2] = 1.0
        else:
            kap, nu = shear
            c = kap / ((1 + nu) * r**2)
            # Eq. 21: vector (theta, theta', u', w'), with the factor EI/2
            B = np.array([mesh.lrow("t", 0, s), mesh.lrow("t", 1, s), du, dw])
            M = np.zeros((ne, 4, 4))
            M[:, 0, 0] = c
            M[:, 0, 3] = M[:, 3, 0] = c
            M[:, 1, 1] = 2.0
            M[:, 2, 2] = 2 / r**2
            M[:, 2, 3] = M[:, 3, 2] = wp / r**2
            M[:, 3, 3] = up / r**2 + wp**2 / r**2 + c
            M *= 0.5
        Ke += wt * (B.T[None, :, :] @ (M @ B[None, :, :]))
        Ge += wt * np.outer(dw, dw)
    n = mesh.ndof
    K = np.zeros((n, n))
    G = np.zeros((n, n))
    for e in range(ne):
        ix = np.ix_(mesh.loc[e], mesh.loc[e])
        K[ix] += Ke[e]
        G[ix] += Ge
    return K, G


def _free(mesh, bc):
    fixed = {mesh.dof("u", 0), mesh.dof("u", mesh.n_el)}
    for name, end in bc:
        fixed.add(mesh.dof(name, 0 if end == 0 else mesh.n_el))
    return [i for i in range(mesh.ndof) if i not in fixed]


def _eig(K, G, free, mesh):
    """Eigenpairs of [K]{d} = lambda [G]{d} on the free dofs; the dofs [G] does not touch (u, theta)
    are condensed out, which is the same eigenproblem written on the w dofs."""
    Kf = K[np.ix_(free, free)]
    Gf = G[np.ix_(free, free)]
    wset = [i for i, g in enumerate(free) if mesh.node_names[g % mesh.nd] in ("w", "dw")]
    oset = [i for i in range(len(free)) if i not in wset]
    Kww = Kf[np.ix_(wset, wset)]
    Koo = Kf[np.ix_(oset, oset)]
    Kow = Kf[np.ix_(oset, wset)]
    X = np.linalg.solve(Koo, Kow)
    Kc = Kww - Kow.T @ X
    Kc = 0.5 * (Kc + Kc.T)
    lam, V = eigh(Kc, Gf[np.ix_(wset, wset)])
    full = np.zeros((mesh.ndof, len(lam)))
    vf = np.zeros((len(free), len(lam)))
    vf[wset, :] = V
    vf[oset, :] = -X @ V
    full[free, :] = vf
    return lam, full


def center_w(mesh, d):
    """Lateral deflection at x = L/2 (step (ii): the central deflection)."""
    e = min(int(0.5 / mesh.h), mesh.n_el - 1)
    s = 0.5 / mesh.h - e
    return float(mesh.basis("w", s)[0] @ d[mesh.elem_dofs("w", e)])


def make_mesh(n_el, u_kind="cubic", shear=None):
    uk = "herm" if u_kind == "cubic" else "lin"
    if shear is None:
        return Mesh(n_el, [("u", uk), ("w", "herm")]), BC_SLENDER
    return Mesh(n_el, [("t", "herm"), ("u", uk), ("w", "herm")]), BC_SHEAR


def linear(bc, n_el, beta, u_kind="cubic", shear=None, zero=1e-8, table=None):
    """Step (i): lambda_L and the linear eigenvector. A rigid body mode (zero eigenvalue, H-G1) is not
    a buckling mode, so the lowest positive eigenvalue is taken. `table` replaces the printed boundary
    conditions (a corrected variant only)."""
    r = 1.0 / beta
    mesh, printed_table = make_mesh(n_el, u_kind, shear)
    free = _free(mesh, (table or printed_table)[bc])
    K, G = assemble(mesh, r, None, shear)
    lam, V = _eig(K, G, free, mesh)
    j = int(np.argmax(lam > zero * max(1.0, abs(lam).max())))
    return float(lam[j]), V[:, j].copy(), mesh, free, r


def solve(bc, n_el, a_r, u_kind="cubic", shear=None, beta=100.0, tol=1e-4, tol_kind="relative",
          relax=1.0, max_iter=200, table=None):
    """Section 2.1, steps (i)-(v), for one a/r. Iteration 1 is step (i); each later iteration is one pass
    of steps (ii)-(iv). Returns lambda_L, lambda_NL (None if not converged), the iteration count and history."""
    lamL, d, mesh, free, r = linear(bc, n_el, beta, u_kind, shear, table=table)
    hist = [lamL]
    lam_prev = lamL
    converged = False
    while len(hist) < max_iter:
        d = d * (a_r * r / center_w(mesh, d))  # step (ii)
        K, G = assemble(mesh, r, d, shear)  # step (iii)
        lam, V = _eig(K, G, free, mesh)  # step (iv)
        # the buckling mode: the eigenvector closest (in the [G] norm) to the current one
        ov = np.abs(V.T @ G @ d) / np.sqrt(np.einsum("ij,ij->j", V, G @ V) * (d @ G @ d))
        j = int(np.argmax(ov))
        lam_new = float(lam[j])
        d_new = V[:, j] * (a_r * r / center_w(mesh, V[:, j]))
        d = relax * d_new + (1.0 - relax) * d  # relax = 1: the new eigenvector replaces the old (step v)
        hist.append(lam_new)
        if not np.isfinite(lam_new) or abs(lam_new) > 1e4 * abs(lamL):  # diverged: no solution
            break
        scale = abs(lam_new) if tol_kind == "relative" else 1.0
        if abs(lam_new - lam_prev) <= tol * scale:  # step (v)
            converged = True
            break
        lam_prev = lam_new
    return {"lamL": lamL, "lamNL": hist[-1] if converged else None, "iterations": len(hist),
            "history": hist, "converged": converged}


def lambda_Ta(bc, n_el, a_r, beta=100.0, shear=None, table=None):
    """Eq. 16: lambda_Ta = L/(2 r^2) int_0^L (w')^2 dx, with the linear eigenvector scaled so that the
    central deflection is a. Returns (lambda_L, lambda_Ta)."""
    lamL, d, mesh, free, r = linear(bc, n_el, beta, "cubic", shear, table=table)
    d = d * (a_r * r / center_w(mesh, d))
    tot = 0.0
    for e in range(mesh.n_el):
        we = d[mesh.elem_dofs("w", e)]
        for s, wg in zip(_GX, _GW):
            wp = float(mesh.basis("w", s)[1] @ we)
            tot += wg * mesh.h * wp**2
    return lamL, tot / (2 * r**2)


def fit_b(bc, n_el, a_r_list, u_kind="cubic", shear=None, beta=100.0, **kw):
    """Eq. 26 by least squares over the a/r values: lambda_NL/lambda_L - 1 = bR (a/r)^2 + cR (a/r)^4."""
    a = np.asarray(a_r_list, float)
    ratios = []
    lamL = None
    for ar in a:
        res = solve(bc, n_el, ar, u_kind, shear, beta, **kw)
        if res["lamNL"] is None:
            return None
        lamL = res["lamL"]
        ratios.append(res["lamNL"] / res["lamL"])
    A = np.c_[a**2, a**4]
    (bR, cR), *_ = np.linalg.lstsq(A, np.asarray(ratios) - 1.0, rcond=None)
    return {"bR": float(bR), "cR": float(cR), "lamL": lamL}


def shear_run(inputs, settings, table=None):
    """The shear flexible column (Section 5, Eq. 25) at one beta: Eq. 12-style iteration at a/r, and
    bR, cR of Eq. 26 by least squares over the a/r values of the setting a_r_fit."""
    sh = (inputs["kappa"], inputs["nu"])
    n_el = int(round(inputs["N"]))
    kw = iter_kw(settings)
    res = solve(settings["bc"], n_el, inputs["a_r"], "cubic", sh, inputs["beta"], table=table, **kw)
    fit = fit_b(settings["bc"], n_el, settings["a_r_fit"], "cubic", sh, inputs["beta"], table=table, **kw)
    lamNL = res["lamNL"]
    return {"lamL": res["lamL"], "lamNL": lamNL, "ratio": None if lamNL is None else lamNL / res["lamL"],
            "n_iter": float(res["iterations"]) if res["converged"] else None,
            "bR": None if fit is None else fit["bR"], "cR": None if fit is None else fit["cR"]}


def intuitive_run(inputs, settings, shear=None, beta=100.0, table=None):
    """Intuitive formulation, Eqs. 16-19: lambda_Ta from the linear eigenvector, b = lambda_Ta / (lambda_L (a/r)^2)."""
    a_r = inputs["a_r"]
    lamL, lamTa = lambda_Ta(settings["bc"], int(round(inputs["N"])), a_r, beta, shear, table=table)
    return {"lamL": lamL, "lamTa": lamTa, "bI": lamTa / (lamL * a_r**2), "ratio": 1.0 + lamTa / lamL}


def iter_kw(settings):
    return {"tol": float(settings.get("tol", 1e-4)), "tol_kind": settings.get("tol_kind", "relative"),
            "relax": float(settings.get("relax", 1.0)), "max_iter": int(settings.get("max_iter", 200))}


def run(inputs, settings):
    res = solve(settings["bc"], int(round(inputs["N"])), inputs["a_r"], settings.get("u_variation", "cubic"),
                **iter_kw(settings))
    lamNL = res["lamNL"]
    return {"lamL": res["lamL"], "lamNL": lamNL, "ratio": None if lamNL is None else lamNL / res["lamL"],
            "n_iter": float(res["iterations"]) if res["converged"] else None}
