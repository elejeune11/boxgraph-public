"""Adapter core: runs the released HH simulator of bernaerts2025 (code/simulator.py) without Brian2.

Brian2, torch, sbi and pandas are not installed here, so simulator.py cannot be imported. Instead this
module reads the released source at run time and executes its own statements:

  * the set-up statements of `_sim_Brian2` (Nernst potentials, Q10 factors, the current TimedArray,
    the area and g_leak from C, R_input and tau, every `initialize_parameter(...)` value, the initial
    gate values and the run duration) are taken from the AST of simulator.py and evaluated with SI unit
    constants in place of Brian2's units;
  * the model equations are the `eqs` string of the released class, parsed and integrated here with the
    exponential Euler step Brian2 uses for `method='exponential_euler'` (each variable's right-hand side
    is linear in that variable: x_new = -A/B + (x + A/B) exp(B dt), all variables updated from the
    values at the start of the step, the voltage recorded at the start of each step);
  * the current noise is the released expression `noise_factor*rng.randn(round((end+100)/dt))*pA`,
    with rng = np.random.RandomState(seed) for a fixed seed (the released seeded branch calls Brian2's
    `seed` function instead of the seed value, so it cannot be used; see q_seed_bug);
  * the 23 summary statistics are the released `_calculate_summary_statistics`, compiled from its AST,
    with the released ephys_extractor.py and ephys_features.py. ephys_extractor imports pandas
    (DataFrame) and six; when they are missing a minimal stand-in (_pandas_shim.py) is put in their
    place, covering only the DataFrame operations the extractor uses.

Nothing of the released code is copied here; it is read from $BOXGRAPH_SOURCE at run time.
"""
import ast
import importlib.util
import math
import os
import sys
import types

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))


class _Unit(float):
    """A unit constant in SI. Multiplying a list gives an array, as a Brian2 quantity does."""

    def __rmul__(self, other):
        if isinstance(other, (list, tuple)):
            return np.asarray(other, dtype=float) * float(self)
        return float(other) * float(self) if not isinstance(other, np.ndarray) else other * float(self)

    def __mul__(self, other):
        return self.__rmul__(other)


UNITS = {name: _Unit(v) for name, v in {
    "volt": 1.0, "mV": 1e-3, "second": 1.0, "ms": 1e-3, "Hz": 1.0, "amp": 1.0, "pA": 1e-12, "nA": 1e-9,
    "farad": 1.0, "uF": 1e-6, "siemens": 1.0, "mS": 1e-3, "metre": 1.0, "cm": 1e-2, "umetre": 1e-6,
}.items()}


def source_dir() -> str:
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


def code_dir() -> str:
    return os.path.join(source_dir(), "code")


# ---- the released feature code ---------------------------------------------------------------------

_LOADED: dict = {}


def _load_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def feature_code():
    """The released ephys_features and ephys_extractor modules (pandas/six stand-ins if absent)."""
    if "efex" in _LOADED:
        return _LOADED["ft"], _LOADED["efex"]
    cdir = code_dir()
    if importlib.util.find_spec("pandas") is None and "pandas" not in sys.modules:
        shim = _load_module("_bernaerts_pandas_shim", os.path.join(_HERE, "_pandas_shim.py"))
        pd = types.ModuleType("pandas")
        pd.DataFrame = shim.DataFrame
        sys.modules["pandas"] = pd
    if importlib.util.find_spec("six") is None and "six" not in sys.modules:
        six = types.ModuleType("six")
        six.iteritems = lambda d: iter(d.items())
        sys.modules["six"] = six
    ft = _load_module("ephys_features", os.path.join(cdir, "ephys_features.py"))
    efex = _load_module("ephys_extractor", os.path.join(cdir, "ephys_extractor.py"))
    _LOADED.update(ft=ft, efex=efex)
    return ft, efex


def released_function(path: str, cls: str | None, name: str, namespace: dict):
    """Compile one function of a released file from its AST (a method of `cls`, or a module function)."""
    tree = ast.parse(open(path).read(), filename=path)
    body = tree.body
    if cls is not None:
        body = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls).body
    fn = next(n for n in body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), path, "exec"), namespace)
    return namespace[name]


def summary_statistics_function(cls: str):
    from scipy import stats as spstats
    ft, efex = feature_code()
    ns = {"np": np, "spstats": spstats, "efex": efex, "ft": ft}
    ns["sigmoid"] = released_function(os.path.join(code_dir(), "ephys_utils.py"), None, "sigmoid", {"np": np})
    return released_function(os.path.join(code_dir(), "simulator.py"), cls, "_calculate_summary_statistics", ns)


# ---- the released model set-up ---------------------------------------------------------------------

def _first_branch(fn: ast.FunctionDef) -> list:
    """Statements of the `if n_sims==0:` branch of the parameter loop in _sim_Brian2."""
    for node in ast.walk(fn):
        if isinstance(node, ast.For):
            for st in node.body:
                if isinstance(st, ast.If):
                    return st.body
    raise ValueError("no set-up branch found in _sim_Brian2")


def released_setup(cls: str):
    """The set-up statements, equations and initial values of class `cls` in simulator.py."""
    path = os.path.join(code_dir(), "simulator.py")
    tree = ast.parse(open(path).read(), filename=path)
    klass = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    fn = next(n for n in klass.body if isinstance(n, ast.FunctionDef) and n.name == "_sim_Brian2")
    stmts, noise_expr, eqs, params, inits, duration, method = [], None, None, [], [], None, None
    for st in _first_branch(fn):
        if isinstance(st, ast.Assign) and len(st.targets) == 1:
            tgt = st.targets[0]
            if isinstance(tgt, ast.Name):
                if tgt.id == "eqs":
                    eqs = st.value.value
                elif tgt.id == "neurons":
                    method = next(k.value.value for k in st.value.keywords if k.arg == "method")
                elif tgt.id.startswith("param_") and isinstance(st.value, ast.Call):
                    params.append((st.value.args[0].attr, st.value.args[1]))
                elif tgt.id != "Vm_mon":
                    stmts.append(st)
            elif isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "neurons":
                inits.append((tgt.attr, st.value.value))
        elif isinstance(st, ast.If):  # the noise: `if self.noise_factor is None: ... else: ...`
            for node in ast.walk(st):
                if (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                        and node.targets[0].id == "I_noise" and node in ast.walk(ast.Module(body=st.orelse, type_ignores=[]))):
                    noise_expr = node.value
        elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and getattr(st.value.func, "id", "") == "run":
            duration = st.value.args[0]
    return dict(path=path, stmts=stmts, noise=noise_expr, eqs=eqs, params=params, inits=inits,
                duration=duration, method=method)


def _timed_array(values, dt):
    return {"values": np.atleast_1d(np.asarray(values, dtype=float)), "dt": float(dt)}


def _ev(node, path, ns):
    return eval(compile(ast.Expression(body=node), path, "eval"), ns)


# ---- Brian2 equations --------------------------------------------------------------------------------

def parse_equations(eqs: str):
    """Brian2 equation string -> (differential {var: expr}, subexpressions {name: expr}, parameters)."""
    stmts, buf = [], ""
    for line in eqs.splitlines():
        if not line.strip():
            continue
        buf += " " + line.strip()
        if ":" in line:
            stmts.append(buf.strip())
            buf = ""
    diff, sub, params = {}, {}, []
    for s in stmts:
        lhs_rhs, _unit = s.rsplit(":", 1)
        if "=" in lhs_rhs:
            lhs, rhs = lhs_rhs.split("=", 1)
            lhs = lhs.strip()
            if lhs.startswith("d") and lhs.endswith("/dt"):
                diff[lhs[1:-3]] = rhs.strip()
            else:
                sub[lhs] = rhs.strip()
        else:
            params.append(lhs_rhs.strip())
    return diff, sub, params


def _names(expr: str) -> set:
    return {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)}


def _order(sub: dict) -> list:
    done, out = set(), []
    while len(out) < len(sub):
        progressed = False
        for k in sub:
            if k not in done and not (_names(sub[k]) & (set(sub) - done)):
                out.append(k)
                done.add(k)
                progressed = True
        if not progressed:
            raise ValueError("cyclic subexpressions")
    return out


class _Subst(ast.NodeTransformer):
    def __init__(self, var, value):
        self.var, self.value = var, value

    def visit_Name(self, node):
        return ast.Constant(self.value) if node.id == self.var else node


def _with(expr: str, var: str, value: float) -> str:
    tree = _Subst(var, value).visit(ast.parse(expr, mode="eval"))
    return ast.unparse(ast.fix_missing_locations(tree))


def _exp(x):
    try:
        return math.exp(x)
    except OverflowError:
        return math.inf


def build_stepper(eqs: str):
    """Python source of a loop doing Brian2's exponential Euler on the released equations."""
    diff, sub, _params = parse_equations(eqs)
    states = list(diff)
    order = _order(sub)
    lines = ["def _loop(_N, _dt, _S, _P, _I_at, _Inoise_at, _rec_V, _rec_I):"]
    lines += [f"    {k} = _P[{k!r}]" for k in sorted(P_names(eqs, states, sub))]
    lines += [f"    {v} = _S[{v!r}]" for v in states]
    lines += ["    for _k in range(_N):",
              "        t = _k * _dt"]
    for name in order:
        expr = sub[name].replace("I_noise(t)", "_Inoise_at(_k)").replace("I(t)", "_I_at(_k)")
        lines.append(f"        {name} = {expr}")
    lines += ["        _rec_V[_k] = Vm"]
    if "I_inj" in sub:
        lines += ["        _rec_I[_k] = I_inj"]
    for v in states:
        f0, f1 = _with(diff[v], v, 0.0), _with(diff[v], v, 1.0)
        lines += [f"        _A_{v} = {f0}",
                  f"        _B_{v} = ({f1}) - _A_{v}",
                  f"        _n_{v} = (-_A_{v}/_B_{v} + ({v} + _A_{v}/_B_{v}) * exp(_B_{v}*_dt)) if _B_{v} != 0 else {v} + _A_{v}*_dt"]
    for v in states:
        lines.append(f"        {v} = _n_{v}")
    lines.append("    return _N")
    return "\n".join(lines), states, sub


def P_names(eqs, states, sub):
    names = set()
    diff, sub_, params = parse_equations(eqs)
    for e in list(diff.values()) + list(sub_.values()):
        names |= _names(e)
    return names - set(states) - set(sub) - set(UNITS) - {"exp", "t", "I", "I_noise"}


# ---- one simulation -------------------------------------------------------------------------------------

def simulate(cls: str, theta, T, E_Na, E_K, E_Ca, start, end, dt, noise_factor, seed):
    """Run the released model class `cls` once for parameter vector theta; returns (t_ms, v_mV, I_rec)."""
    su = released_setup(cls)
    if su["method"] != "exponential_euler":
        raise ValueError(f"the released model uses {su['method']}, not exponential_euler")
    self = types.SimpleNamespace(T=T, E_Na=E_Na, E_K=E_K, E_Ca=E_Ca, start=start, end=end, dt=dt,
                                 noise_factor=noise_factor, seed=seed)
    ns = dict(UNITS)
    ns.update(np=np, self=self, theta=np.asarray(theta, dtype=float), TimedArray=_timed_array)
    for st in su["stmts"]:
        exec(compile(ast.Module(body=[st], type_ignores=[]), su["path"], "exec"), ns)
    if noise_factor is None:
        noise = _timed_array([0.0], end * 1e-3)
    else:
        ns["rng"] = np.random.RandomState(seed)
        noise = _ev(su["noise"], su["path"], ns)
    P = {}
    for name, expr in su["params"]:
        P[name] = float(_ev(expr, su["path"], ns))
    for name in ("ECa", "ENa", "EK", "t_adj_factor_Hay", "t_adj_factor_Pos"):
        P[name] = float(ns[name])
    P.update({k: float(v) for k, v in UNITS.items()})
    P["exp"] = _exp
    src, states, sub = build_stepper(su["eqs"])
    P_needed = P_names(su["eqs"], states, sub)
    missing = sorted(n for n in P_needed if n not in P)
    if missing:
        raise ValueError(f"no value for {missing}")
    dtc = dt * 1e-3
    I_ta, N_ta = ns["I"], noise

    def at(ta):
        K = max(1, int(round(ta["dt"] / dtc)))
        vals, n = ta["values"], len(ta["values"])
        return lambda k: vals[min(max(k // K, 0), n - 1)]

    # initial values: Vm from its expression; the gates from theirs, with the rates at that Vm
    init_ns = dict(P)
    init_ns["math"] = math
    S = {}
    vm_expr = dict(su["inits"])["Vm"]
    S["Vm"] = float(eval(vm_expr, {"exp": _exp}, init_ns))
    sub_ns = dict(init_ns, Vm=S["Vm"], t=0.0)
    for name in _order(sub):
        if name in ("I_inj", "I_inj_noise"):
            continue
        sub_ns[name] = eval(sub[name], {"exp": _exp}, sub_ns)
    for name, expr in su["inits"]:
        if name != "Vm":
            S[name] = float(eval(expr, {"exp": _exp}, sub_ns))
    n = int(round(_ev(su["duration"], su["path"], ns) / dtc))
    glob = {"exp": _exp, **{k: float(u) for k, u in UNITS.items()}}
    exec(compile(src, "<released equations>", "exec"), glob)
    rec_V, rec_I = np.full(n, np.nan), np.full(n, np.nan)
    with np.errstate(all="ignore"):
        try:
            glob["_loop"](n, dtc, S, P, at(I_ta), at(N_ta), rec_V, rec_I)
        except (ZeroDivisionError, OverflowError, ValueError):
            pass  # the trace stays NaN from the failing step on, as an undefined simulation
    return np.arange(n) * dt, rec_V / 1e-3, rec_I / 1e-12


FEATURES = ["ap_threshold", "ap_amplitude", "ap_width", "ahp", "ap3_threshold", "ap3_amplitude", "ap3_width",
            "ahp3", "ap_count", "ap_count_8th", "ap_count_quarter", "ap_count_half1", "ap_count_half2",
            "ap_amp_adapt", "ap_avg_amp_adapt", "ap_cv", "isi_adapt", "isi_cv", "latency", "rest_vm", "vm_mean",
            "vm_var", "vm_skew"]


def features(cls: str, t, v, I, start, end, dt):
    stats_fn = summary_statistics_function(cls)
    obj = types.SimpleNamespace(start=start, end=end, dt=dt)
    x = {"data": np.asarray(v)[np.newaxis, np.newaxis, :], "time": np.asarray(t), "dt": dt,
         "I": np.asarray(I).reshape(-1)}
    import warnings
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        s = stats_fn(obj, x)[0]
    return {k: (None if not np.isfinite(val) else float(val)) for k, val in zip(FEATURES, s)}


def run_model(cls: str, inputs: dict, settings: dict, theta_names: list) -> dict:
    theta = [inputs[k] for k in theta_names]
    dt = float(settings.get("dt", 0.04))
    t, v, I = simulate(cls, theta, inputs["T"], inputs["E_Na"], inputs["E_K"], inputs["E_Ca"],
                       inputs["t_on"], inputs["t_off"], dt, inputs["noise_factor"], int(settings.get("seed", 0)))
    return features(cls, t, v, I, inputs["t_on"], inputs["t_off"], dt)
