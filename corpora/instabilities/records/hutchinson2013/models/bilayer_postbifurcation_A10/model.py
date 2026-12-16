# Wrinkling bifurcation and initial post-bifurcation of a neo-Hookean film bonded to a
# pre-stretched deep neo-Hookean substrate, plane strain (Sec. 4, Appendix A.2,
# Eqs. 4.1-4.7, A5-A10 and the explicit b formula on p. 17).
#
# First order: the 6x6 matrix M printed under (A6); eps_C and l_F/h minimise the smallest
# root of |M| = 0 over the wavelength; eigenvector normalised by g(k_F h) = 1.
# Second order: (A9) with q in place of the printed h (the forcing (A3) of the half-space
# problem and the boundary conditions both use q; see the possible_error question), with the
# printed traction-free and interface conditions, and G0 = -f g, H0 = -(f g)' - f q.
# The paper solves (A9) with "a standard ODE solver"; here every forcing term is a
# polynomial times exp(s zeta), so the solution is written in that form (exact up to the
# working precision of mpmath). b and u2^(2) follow the printed formulas on p. 17.
import math

import mpmath as mp

# ---------- fields: dict key -> (s, [p0, p1, ...]) meaning sum (p0 + p1 z + ...) e^{s z} ----------


def _key(s):
    return mp.nstr(s, 25)


def F_(terms):
    out = {}
    for s, p in terms:
        _acc(out, s, p)
    return out


def _acc(out, s, p, c=1):
    k = _key(s)
    if k not in out:
        out[k] = (s, [mp.mpf(0)] * len(p))
    s0, q = out[k]
    q = list(q) + [mp.mpf(0)] * max(0, len(p) - len(q))
    for i, x in enumerate(p):
        q[i] += c * x
    out[k] = (s0, q)


def add(*fs, coef=None):
    out = {}
    coef = coef or [1] * len(fs)
    for f, c in zip(fs, coef):
        for s, p in f.values():
            _acc(out, s, p, c)
    return out


def scale(f, c):
    return {k: (s, [c * x for x in p]) for k, (s, p) in f.items()}


def d(f):
    out = {}
    for k, (s, p) in f.items():
        q = [s * x for x in p]
        for i in range(1, len(p)):
            q[i - 1] += i * p[i]
        out[k] = (s, q)
    return out


def mul(a, b):
    out = {}
    for s1, p1 in a.values():
        for s2, p2 in b.values():
            q = [mp.mpf(0)] * (len(p1) + len(p2) - 1)
            for i, x in enumerate(p1):
                for j, y in enumerate(p2):
                    q[i + j] += x * y
            _acc(out, s1 + s2, q)
    return out


def ev(f, z):
    tot = mp.mpf(0)
    for s, p in f.values():
        tot += sum(c * z ** i for i, c in enumerate(p)) * mp.e ** (s * z)
    return tot


def integ(f, a, b):
    """Exact integral of a field from a to b (b may be 0 with a = -inf for decaying fields)."""
    tot = mp.mpf(0)
    for s, p in f.values():
        for n, c in enumerate(p):
            if c == 0:
                continue
            if abs(s) < mp.mpf(10) ** (-mp.mp.dps + 5):
                if a == -mp.inf:
                    raise ValueError("non-decaying term in substrate integral")
                tot += c * (b ** (n + 1) - a ** (n + 1)) / (n + 1)
                continue
            # antiderivative of z^n e^{sz}: e^{sz} sum_k (-1)^k n!/(n-k)! z^{n-k} / s^{k+1}
            def P(z):
                if z == -mp.inf:
                    return mp.mpf(0)
                return mp.e ** (s * z) * sum((-1) ** k * mp.factorial(n) / mp.factorial(n - k)
                                             * z ** (n - k) / s ** (k + 1) for k in range(n + 1))
            tot += c * (P(b) - P(a))
    return tot


# ---------- first order ----------


def stretches(eps, r0S):
    rF = 1 / (1 - eps) ** 2  # Eq. 4.1
    rS = r0S / (1 - eps) ** 2  # Eq. 4.2
    return rF, rS


def Mmat(eps, kh, r0S, muR):
    rF, rS = stretches(eps, r0S)
    a = rF + 1 / rF
    b_ = rS + 1 / rS
    E = mp.e
    return mp.matrix([
        [-2 * rF * E ** (rF * kh), -a * E ** kh, -2 * rF * E ** (-rF * kh), -a * E ** (-kh), 0, 0],
        [-a * E ** (rF * kh), -2 * E ** kh, a * E ** (-rF * kh), 2 * E ** (-kh), 0, 0],
        [-1, -1 / rF, 1, 1 / rF, 1, 1 / rS],
        [1, 1, 1, 1, -1, -1],
        [-2 * rF, -a, -2 * rF, -a, 2 * muR * rS, muR * b_],
        [-a, -2, a, 2, muR * b_, 2 * muR],
    ])


def detM(eps, kh, r0S, muR):
    return mp.det(Mmat(mp.mpf(eps), mp.mpf(kh), mp.mpf(r0S), mp.mpf(muR)))


def eps_at(kh, r0S, muR, s):
    """Smallest eps in (eps_min, eps_max) with |M| = 0 (scan on a log grid, then bisection)."""
    n = s["n_eps"]
    es = [s["eps_min"] * (s["eps_max"] / s["eps_min"]) ** (i / (n - 1)) for i in range(n)]
    prev_e, prev = es[0], mp.sign(detM(es[0], kh, r0S, muR))
    for e in es[1:]:
        cur = mp.sign(detM(e, kh, r0S, muR))
        if cur != prev:
            lo, hi = prev_e, e
            for _ in range(s["n_bisect"]):
                mid = 0.5 * (lo + hi)
                if mp.sign(detM(mid, kh, r0S, muR)) == prev:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        prev_e, prev = e, cur
    return None


def critical(r0S, muR, s):
    lk = [math.log(s["kh_min"]) + (math.log(s["kh_max"]) - math.log(s["kh_min"])) * i / (s["n_kh"] - 1)
          for i in range(s["n_kh"])]
    big = 10.0

    def Fk(x):
        v = eps_at(math.exp(x), r0S, muR, s)
        return big if v is None else v

    vals = [Fk(x) for x in lk]
    i = min(range(len(vals)), key=lambda j: (vals[j], j))
    a, b = lk[max(i - 1, 0)], lk[min(i + 1, len(lk) - 1)]
    g = (math.sqrt(5) - 1) / 2
    c, dd = b - g * (b - a), a + g * (b - a)
    fc, fd = Fk(c), Fk(dd)
    for _ in range(s["n_golden"]):
        if fc <= fd:
            b, dd, fd = dd, c, fc
            c = b - g * (b - a)
            fc = Fk(c)
        else:
            a, c, fc = c, dd, fd
            dd = a + g * (b - a)
            fd = Fk(dd)
    x, e = (c, fc) if fc <= fd else (dd, fd)
    if vals[i] < e:
        x, e = lk[i], vals[i]
    return e, math.exp(x)


def null_vector(A):
    """Null vector of a nearly singular square matrix (smallest singular vector)."""
    U, S, V = mp.svd_r(A)
    return [V[A.cols - 1, j] for j in range(A.cols)]


def first_order(eps, kh, r0S, muR):
    rF, rS = stretches(eps, r0S)
    c = null_vector(Mmat(eps, kh, r0S, muR))
    c1, c2, c3, c4, c5, c6 = c
    film = {
        "f": F_([(rF, [-c1]), (mp.mpf(1), [-c2 / rF]), (-rF, [c3]), (mp.mpf(-1), [c4 / rF])]),
        "g": F_([(rF, [c1]), (mp.mpf(1), [c2]), (-rF, [c3]), (mp.mpf(-1), [c4])]),
        "q": F_([(rF, [c1 * (rF - 1 / rF)]), (-rF, [-c3 * (rF - 1 / rF)])]),
        "r": rF,
    }
    sub = {
        "f": F_([(rS, [-c5]), (mp.mpf(1), [-c6 / rS])]),
        "g": F_([(rS, [c5]), (mp.mpf(1), [c6])]),
        "q": F_([(rS, [c5 * (rS - 1 / rS)])]),
        "r": rS,
    }
    norm = ev(film["g"], kh)  # g(k_F h) = 1
    for L in (film, sub):
        for k in ("f", "g", "q"):
            L[k] = scale(L[k], 1 / norm)
    return film, sub


# ---------- second order (A9) ----------


def Lmat(s, r):
    return mp.matrix([[s * s - 4, 0, 2 * r], [0, s * s - 4, -s], [2 * r, s, 0]])


def hom_vector(s, r):
    r1 = [s * s - 4, 0, 2 * r]
    r3 = [2 * r, s, 0]
    v = [r1[1] * r3[2] - r1[2] * r3[1], r1[2] * r3[0] - r1[0] * r3[2], r1[0] * r3[1] - r1[1] * r3[0]]
    return v


def particular(R1, R2, R3, r):
    """Solve F''-4F+2rH = R1, G''-4G-H' = R2, G'+2rF = R3 for forcing of degree 0 per exponent."""
    keys = set(R1) | set(R2) | set(R3)
    Fo, Go, Ho = {}, {}, {}
    for k in keys:
        s = (R1.get(k) or R2.get(k) or R3.get(k))[0]
        rhs = [(R.get(k, (s, [0]))[1] + [0])[0] for R in (R1, R2, R3)]
        for R in (R1, R2, R3):
            if k in R and any(x != 0 for x in R[k][1][1:]):
                raise ValueError("forcing of degree > 0")
        detL = (s * s - 4) * (s * s - 4 * r * r)
        if abs(detL) > mp.mpf(10) ** (-mp.mp.dps // 2):
            x = mp.lu_solve(Lmat(s, r), mp.matrix(rhs))
            _acc(Fo, s, [x[0]]); _acc(Go, s, [x[1]]); _acc(Ho, s, [x[2]])
        else:
            # resonant: X = (a0 + a1 z) e^{sz}; unknowns a0 (3), a1 (3); gauge a0 . v = 0
            v = hom_vector(s, r)
            A = mp.zeros(7, 6)
            bvec = mp.zeros(7, 1)
            # coefficient of z^1: L(s) a1 = 0 ; coefficient of z^0: L(s) a0 + L1(s) a1 = rhs
            # with d/dz (a1 z e^{sz}) = (a1 + s a1 z) e^{sz}; d2 -> (2 s a1 + s^2 a1 z)
            Ls = Lmat(s, r)
            L1 = mp.matrix([[2 * s, 0, 0], [0, 2 * s, -1], [0, 1, 0]])
            for i in range(3):
                for j in range(3):
                    A[i, 3 + j] = Ls[i, j]
                    A[3 + i, j] = Ls[i, j]
                    A[3 + i, 3 + j] = L1[i, j]
                bvec[3 + i] = rhs[i]
            for j in range(3):
                A[6, j] = v[j]
            x = mp.lu_solve(A.T * A, A.T * bvec)  # consistent system of rank 6
            _acc(Fo, s, [x[0], x[3]]); _acc(Go, s, [x[1], x[4]]); _acc(Ho, s, [x[2], x[5]])
    return Fo, Go, Ho


def second_order(film, sub, kh, muR):
    layers = []
    for L, exps in ((film, None), (sub, None)):
        f, g, q, r = L["f"], L["g"], L["q"], L["r"]
        fp, gp, qp = d(f), d(g), d(q)
        R1 = add(mul(g, qp), mul(gp, q), coef=[1, -1])
        R2 = add(mul(f, qp), mul(fp, q), coef=[1, -1])
        R3 = add(mul(fp, g), mul(f, gp), coef=[1, -1])
        Fp, Gp, Hp = particular(R1, R2, R3, r)
        layers.append((Fp, Gp, Hp))
    rF, rS = film["r"], sub["r"]
    homF = [(s, hom_vector(s, rF)) for s in (2 * rF, mp.mpf(2), -2 * rF, mp.mpf(-2))]
    homS = [(s, hom_vector(s, rS)) for s in (2 * rS, mp.mpf(2))]

    def traction(L, Fd, Gd, Hd, z):
        r = L["r"]
        T1 = ev(d(Fd), z) - 2 * r * ev(Gd, z) - ev(mul(L["g"], L["q"]), z)
        T2 = ev(d(Gd), z) - 2 * r * ev(Fd, z) - ev(Hd, z) - ev(mul(L["f"], L["q"]), z)
        return T1, T2

    def hom_fields(s, v):
        return F_([(s, [v[0]])]), F_([(s, [v[1]])]), F_([(s, [v[2]])])

    def trac_h(r, s, v, z):
        Fd, Gd, Hd = hom_fields(s, v)
        T1 = ev(d(Fd), z) - 2 * r * ev(Gd, z)
        T2 = ev(d(Gd), z) - 2 * r * ev(Fd, z) - ev(Hd, z)
        return T1, T2

    A = mp.zeros(6, 6)
    rhs = mp.zeros(6, 1)
    (FpF, GpF, HpF), (FpS, GpS, HpS) = layers
    T1p, T2p = traction(film, FpF, GpF, HpF, kh)
    rhs[0], rhs[1] = -T1p, -T2p
    T1f0, T2f0 = traction(film, FpF, GpF, HpF, 0)
    T1s0, T2s0 = traction(sub, FpS, GpS, HpS, 0)
    rhs[2] = -(ev(FpF, 0) - ev(FpS, 0))
    rhs[3] = -(ev(GpF, 0) - ev(GpS, 0))
    rhs[4] = -(T1f0 - muR * T1s0)
    rhs[5] = -(T2f0 - muR * T2s0)
    for j, (s, v) in enumerate(homF):
        t1, t2 = trac_h(rF, s, v, kh)
        A[0, j], A[1, j] = t1, t2
        A[2, j], A[3, j] = v[0], v[1]
        t1, t2 = trac_h(rF, s, v, 0)
        A[4, j], A[5, j] = t1, t2
    for j, (s, v) in enumerate(homS):
        A[2, 4 + j], A[3, 4 + j] = -v[0], -v[1]
        t1, t2 = trac_h(rS, s, v, 0)
        A[4, 4 + j], A[5, 4 + j] = -muR * t1, -muR * t2
    cvec = mp.lu_solve(A, rhs)
    out = []
    for (Fp, Gp, Hp), hom, off in (((FpF, GpF, HpF), homF, 0), ((FpS, GpS, HpS), homS, 4)):
        Fd, Gd, Hd = Fp, Gp, Hp
        for j, (s, v) in enumerate(hom):
            a, b_, c = hom_fields(s, v)
            Fd = add(Fd, a, coef=[1, cvec[off + j]])
            Gd = add(Gd, b_, coef=[1, cvec[off + j]])
            Hd = add(Hd, c, coef=[1, cvec[off + j]])
        out.append((Fd, Gd, Hd))
    return out


def run(inputs, settings):
    s = {"kh_min": 0.01, "kh_max": 10.0, "n_kh": 31, "eps_min": 1e-5, "eps_max": 0.6, "n_eps": 80,
         "n_bisect": 45, "n_golden": 30, "dps": 40, **settings}
    for k in ("n_kh", "n_eps", "n_bisect", "n_golden", "dps"):
        s[k] = int(round(s[k]))
    r0S = inputs["r0S"]
    muR = 1.0 / inputs["inv_muR"]
    with mp.workdps(s["dps"]):
        eps, kh = critical(r0S, muR, s)
        eps, kh = mp.mpf(eps), mp.mpf(kh)
        film, sub = first_order(eps, kh, r0S, muR)
        (FF, GF, HF), (FS, GS, HS) = second_order(film, sub, kh, muR)
        lam1F = 1 - eps

        def FA(L):
            return add(mul(d(L["g"]), L["q"]), scale(d(mul(L["f"], L["g"])), L["r"]), coef=[-1, 1])

        def FB(L, Fd, Gd, Hd):
            f, g, q = L["f"], L["g"], L["q"]
            fg = mul(f, g)
            G0 = scale(fg, -1)
            H0 = add(d(fg), mul(f, q), coef=[-1, -1])
            fq = mul(f, q)
            t1 = mul(fq, add(d(G0), scale(d(Gd), mp.mpf(1) / 2)))
            t2 = mul(mul(d(g), q), Fd)
            t3 = mul(mul(d(f), q), Gd)
            t4 = scale(mul(mul(g, q), d(Fd)), mp.mpf(1) / 2)
            t5 = mul(H0, d(fg))
            t6 = scale(mul(Hd, add(mul(f, d(g)), mul(d(f), g), coef=[1, -1])), mp.mpf(1) / 2)
            return add(t1, t2, t3, t4, t5, t6)

        AF = integ(FA(film), 0, kh)
        AS = integ(FA(sub), -mp.inf, 0)
        BF = integ(FB(film, FF, GF, HF), 0, kh)
        BS = integ(FB(sub, FS, GS, HS), -mp.inf, 0)
        b = -(kh ** 2) * (BF + muR * BS) / (2 * lam1F * eps * (AF + muR * AS))
        u22 = kh * ev(GF, kh) / (2 * lam1F)
    return {"eps_C": float(eps), "lF_over_h": float(2 * mp.pi / kh), "b": float(b), "u2_hat_2": float(u22)}
