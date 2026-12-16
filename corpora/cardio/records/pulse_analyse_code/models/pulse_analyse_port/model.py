# Port to Python (our code) of PulseAnalyse's analysis of a single pulse wave (signal <= 2.5 s):
#   version "0.10": archive/PulseAnalyse10.m, the version that computed the Pulse Wave Database's indices
#     (pwdb_pwa.m calls PulseAnalyse10): align_pulse (lines 1870-1881) applied to the input, derivatives
#     (calc_derivs2, lines 758-780; savitzky_golay, lines 793-891), fiducial points (identify_fiducial_pts,
#     lines 987-1158 and the identify_* functions, lines 1162-1400; find_pks_trs, 1679-1693) and indices
#     (calc_stiffness_inds, lines 1719-1825). The filtered signal (elim_vhfs2 and
#     eliminate_low_freq_from_single_beat) is computed by that code but, for a single pulse, used only for
#     its length (generate_pulses_for_single_beat), so it is not ported.
#   version "1.0": PulseAnalyse.m (release v.0.1.1), run as its own pressure example runs it
#     (line 73: do_filter = 0, normalise_pw = 0): derivatives (calculate_derivs, lines 790-823), fiducial
#     points (identify_fiducial_point_indices, lines 844-1047, with the identify_* functions,
#     lines 1358-1651) and indices (calculate_pw_inds, lines 1056-1231).
# Positions are kept 1-based, as in MATLAB. MATLAB's empty results are None here.
import math

import numpy as np


def _sg1(x, win):
    """savitzky_golay(sig, 1, win): first-derivative S-G coefficients, filter(), edge padding."""
    h = win // 2
    norm = {5: 10.0, 7: 28.0, 9: 60.0}[win]
    n = len(x)
    out = np.empty(n)
    for c in range(h, n - h):
        out[c] = sum(m * x[c + m] for m in range(-h, h + 1)) / norm
    out[:h] = out[h]
    out[n - h:] = out[n - h - 1]
    return out


def _pks(sig, kind):
    """find_pks_trs: 1-based positions of strict local maxima (or of minima for 'tr'), and of
    two-sample plateaus."""
    s = -np.asarray(sig) if kind == "tr" else np.asarray(sig)
    n = len(s)
    out = set()
    for i in range(1, n - 1):
        if s[i] > s[i - 1] and s[i] > s[i + 1]:
            out.add(i + 1)
    for i in range(1, n - 2):
        if s[i] > s[i - 1] and s[i] == s[i + 1] and s[i + 1] > s[i + 2]:
            out.add(i + 1)
    return sorted(out)


def _at(x, i):
    return x[i - 1]


def _argext(vals, fn):
    """MATLAB [~, i] = max/min(v): first position (1-based) of the extreme, None if empty."""
    if not vals:
        return None
    best = fn(vals)
    return vals.index(best) + 1


def _ident_a(cur, ib):
    ms = int(np.argmax(cur["d1"])) + 1
    pks = _pks(cur["d2"], "pk")
    rel = [p for p in pks if ib < p < ms]
    if not rel and any(p <= ib for p in pks):
        rel = [[p for p in pks if p <= ib][-1]]
    k = _argext([_at(cur["d2"], p) for p in rel], max)
    return None if k is None else rel[k - 1]


def _ident_b(cur, a, b_up, version):
    trs = _pks(cur["d2"], "tr")
    ub = b_up * len(cur["sig"])
    cand = [t for t in trs if t > a and _at(cur["d2"], t) < 0 and t < ub]
    k = _argext([_at(cur["d2"], t) for t in cand], min)
    b = None if k is None else cand[k - 1]
    if b is None and version == "1.0":
        cand = [t for t in trs if t > a and _at(cur["d2"], t) < 0]
        b = cand[0] if cand else None
    return b


def _ident_p1(cur, b, buf, version, win4):
    fd = _pks(cur["d1"], "tr")
    cb = buf[0]
    i1 = next((i for i, t in enumerate(fd) if t > cb), None)
    after_b = [i for i, t in enumerate(fd) if t > b][:2]
    i2 = after_b[1] if len(after_b) > 1 else (after_b[0] if after_b else None)
    if i1 is not None and i2 is not None and i2 < i1:
        i1 = i2
    p1 = None if i1 is None else fd[i1]
    if p1 is not None and p1 > buf[1]:
        d4 = _sg1(cur["d3"], win4)
        fd = _pks(d4, "tr")
        p1 = next((t for t in fd if t > cb), None)
    if p1 is not None and p1 > buf[1]:
        le = [t for t in fd if t <= cb]
        p1 = le[-1] if le else None
        if p1 is None and version == "1.0":
            p1 = next((t for t in fd if t > cb), None)
    return p1


def _ident_e(cur, ms, b, e_up):
    pks = _pks(cur["d2"], "pk")
    ub = e_up * len(cur["sig"])
    rel = [p for p in pks if ms <= p <= ub]
    k = _argext([_at(cur["d2"], p) for p in rel], max)
    if k is None:
        return None
    if k == 1:
        infl = sum(1 for t in _pks(cur["d3"], "tr") if b < t < rel[0])
        if infl == 0:
            if len(rel) < 2:
                j = pks.index(rel[0])
                if j + 1 >= len(pks):
                    raise IndexError("no local maximum after 60% of the PW (MATLAB index error)")
                rel = [pks[j], pks[j + 1]]
            return rel[1]
        return rel[0]
    return rel[k - 1]


def _ident_c(cur, b, e):
    pks = _pks(cur["d2"], "pk")
    cand = [p for p in pks if b < p < e]
    k = _argext([_at(cur["d2"], p) for p in cand], max)
    if k is not None:
        return cand[k - 1]
    trs = _pks(cur["d3"], "tr")
    cand = [t for t in trs if b < t < e]
    k = _argext([_at(cur["d3"], t) for t in cand], min)
    return None if k is None else cand[k - 1]


def _ident_f(cur, e, eb):
    trs = _pks(cur["d2"], "tr")
    poss = [t for t in trs if e <= t <= eb]
    if not poss:
        poss = [t for t in trs if t >= e][:1]
    return poss[0] if poss else None


def _ident_dia(cur, dic, e, eb, version):
    pks = _pks(cur["sig"], "pks")
    dia = next((p for p in pks if dic < p < eb), None)
    if dia is None:
        pks1 = _pks(cur["d1"], "pks")
        dia = next((p for p in pks1 if e < p < eb), None)
        if dia is None and version == "1.0":
            dia = next((p for p in pks1 if p > e), None)
    return dia


def _ident_d(cur, c, e):
    trs = _pks(cur["d2"], "tr")
    cand = [t for t in trs if c < t < e]
    if cand:
        return cand[_argext([_at(cur["d2"], t) for t in cand], min) - 1]
    return c


def _ident_p2(cur, d, p1, dic):
    td = _pks(cur["d3"], "tr")
    before = [t for t in td if t < d]
    p2 = before[-1] if before else None
    if p2 is not None and p1 is not None and p2 < p1:
        bd = [t for t in td if t < dic]
        p2 = bd[-1] if bd else None
    if p2 is None:
        return None
    pks = _pks(cur["sig"], "pk")
    between = [p for p in pks if p2 < p < dic]
    if len(between) == 1:
        p2 = between[0]
    elif len(between) == 2:
        p2 = between[1]
    return p2   # more than two: the code prints "Check this" and keeps the candidate


def _fiducials(cur, fs, P, version):
    L = len(cur["sig"])
    ib = math.floor(P["buf_a"] * fs)
    eb = L - math.ceil(P["buf_end"] * L)
    pts = {"f1": 1, "f2": L}
    s = int(np.argmax(cur["sig"])) + 1
    ms = int(np.argmax(cur["d1"])) + 1
    a = _ident_a(cur, ib)
    if a is None:
        return None
    b = _ident_b(cur, a, P["b_up"], version)
    if b is None:
        return None
    buf = [math.floor(P["buf_p1_lo"] * fs), math.floor(P["buf_p1_hi"] * fs)]
    p1 = _ident_p1(cur, b, buf, version, P["win4"])
    e = _ident_e(cur, ms, b, P["e_up"])
    c = d = dic = dia = p2 = f = None
    if e is not None:
        c = _ident_c(cur, b, e)
        if c is None:
            # the code calls identify_e(curr, temp_s, temp_ms, end_buffer, redo_log): one argument
            # short, so end_buffer takes the place of b (v0.10 line 1067, v1.0 line 928)
            e = _ident_e(cur, ms, eb, P["e_up"])
            c = _ident_c(cur, b, e)
        f = _ident_f(cur, e, eb)
        dic = e
        dia = _ident_dia(cur, dic, e, eb, version)
        if c is not None:
            d = _ident_d(cur, c, e)
            p2 = _ident_p2(cur, d, p1, dic)
    p1in, p2in = p1, p2
    # make p1 or p2 coincident with s (MATLAB's min ignores NaN)
    cands = [abs(s - x) if x is not None else math.inf for x in (p1, p2)]
    if cands[0] <= cands[1]:
        p1 = s
    else:
        p2 = s
    if p1 is not None and p2 is not None:
        sig = cur["sig"]
        pks = _pks(sig, "pk")
        cut = (p1 + p2) / 2
        poss = [p for p in pks if p > cut and p < e and _at(sig, p) > _at(sig, p2)]
        if poss:
            p2 = poss[_argext([_at(sig, p) for p in poss], max) - 1]
        cut = (p1 + p2) / 2
        poss = [p for p in pks if p < cut and p > ms and _at(sig, p) > _at(sig, p1)]
        if poss:
            p1 = poss[_argext([_at(sig, p) for p in poss], max) - 1]
    pts.update(a=a, b=b, c=c, d=d, e=e, f=f, s=s, dia=dia, dic=dic, p1pk=p1, p2pk=p2,
               p1in=p1in, p2in=p2in, ms=ms)
    if any(v is None for v in pts.values()):
        return None     # the code keeps a pulse only when every point was found
    return pts


def _align(v):
    k = int(np.argmin(v))
    out = np.concatenate([v[k:], v[:k]])
    return np.append(out, out[0])


def run(inputs, settings):
    version = str(settings.get("version", "0.10"))
    t = np.asarray(inputs["P"]["x"], dtype=float)
    v = np.asarray(inputs["P"]["y"], dtype=float)
    fs = round(1.0 / float(np.median(np.diff(t))), 6)
    P = {k: inputs[k] for k in ("buf_a", "buf_end", "buf_p1_lo", "buf_p1_hi", "b_up", "e_up")}
    win, win4, nrep = int(inputs["win"]), int(inputs["win4"]), int(inputs["n_repeat"])
    P["win4"] = win4
    if version == "0.10":
        sig = _align(v)                                    # S = align_pulse(S)
        rep = np.tile(sig, nrep)
        d1 = _sg1(rep, win) * fs
        d2 = _sg1(d1, win) * fs
        d3 = _sg1(d2, win) * fs
        n = len(sig)
        lo = (nrep // 2) * n
        cur = {"sig": sig, "d1": d1[lo:lo + n], "d2": d2[lo:lo + n], "d3": d3[lo:lo + n]}
        amp = sig                                           # amplitudes from sigs.s
    elif version == "1.0":
        rep = np.tile(v, nrep)
        d1 = _sg1(rep, win) * fs
        d2 = _sg1(d1, win) * fs
        d3 = _sg1(d2, win) * fs
        n = len(v)
        lo = (nrep // 2) * n
        # eliminate_low_freq_from_single_beat (PulseAnalyse.m lines 1653-1662)
        corr = v - np.linspace(v[0], v[-1], n) + v[0]
        cur = {"sig": corr, "d1": d1[lo:lo + n], "d2": d2[lo:lo + n], "d3": d3[lo:lo + n]}
        amp = corr                                          # amplitudes from curr.sig
    else:
        raise ValueError(f"unknown version {version!r}")
    pts = _fiducials(cur, fs, P, version)
    nan = float("nan")
    if pts is None:
        keys = ["t_s", "P_s", "P_f1", "t_ms", "dPdt_ms", "t_p1in", "P_p1in", "t_p2in", "P_p2in", "t_p1pk",
                "P_p1pk", "t_p2pk", "P_p2pk", "t_dic", "t_dia", "AI", "AP", "RI", "SI", "AGI_mod"]
        return {k: nan for k in keys}

    def tt(k):
        return (pts[k] - 1) / fs

    def a(k):
        return float(_at(amp, pts[k]))

    def d2(k):
        return float(_at(cur["d2"], pts[k]))

    pulse_amp = a("s") - a("f1")
    ap = a("p2pk") - a("p1in")
    delta_t = tt("dia") - tt("s")
    return {
        "t_s": tt("s"), "P_s": a("s"), "P_f1": a("f1"),
        "t_ms": tt("ms"), "dPdt_ms": float(_at(cur["d1"], pts["ms"])),
        "t_p1in": tt("p1in"), "P_p1in": a("p1in"), "t_p2in": tt("p2in"), "P_p2in": a("p2in"),
        "t_p1pk": tt("p1pk"), "P_p1pk": a("p1pk"), "t_p2pk": tt("p2pk"), "P_p2pk": a("p2pk"),
        "t_dic": tt("dic"), "t_dia": tt("dia"),
        "AI": 100.0 * ap / pulse_amp, "AP": ap,
        "RI": (a("dia") - a("f1")) / pulse_amp,
        "SI": inputs["ht"] / delta_t,
        "AGI_mod": (d2("b") - d2("c") - d2("d")) / d2("a"),
    }
