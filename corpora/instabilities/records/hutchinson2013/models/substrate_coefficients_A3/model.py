# Second-order coefficients C_abg(r) of the nonlinear traction-displacement relation of a
# pre-stretched neo-Hookean half-space (Eqs. 2.4-2.9, Appendix A.1, Eqs. A1-A4).
#
# The paper solves the second-order ODE system (A3) numerically and identifies C_abg with
# (A4). Here the same boundary value problem is solved exactly: every forcing term is a
# polynomial in zeta times exp(s zeta), so the solution is sought in that form, with exact
# rational arithmetic. The second-order equations are written directly from the printed
# Euler equations (2.4)-(2.6) and tractions (2.7) (they coincide with (A3)-(A4)).
# Variables: undeformed coordinates with lambda_1 = 1, lambda_2 = r (the coefficients depend
# on r only; with lambda_1 = 1 Eq. 2.9 and Eq. 2.14 coincide), k = 1, U in units of l/(2 pi).
#
# A field is a dict {s: [p0, p1, p2, ...]} meaning sum_s (p0 + p1 z + p2 z^2 ...) exp(s z).
import sympy as sp


def _add(a, b, cb=1):
    out = {s: list(p) for s, p in a.items()}
    for s, p in b.items():
        q = out.setdefault(s, [])
        while len(q) < len(p):
            q.append(sp.Integer(0))
        for i, c in enumerate(p):
            q[i] += cb * c
    return out


def _scale(a, c):
    return {s: [c * x for x in p] for s, p in a.items()}


def _d(a):
    """d/dzeta of a field."""
    out = {}
    for s, p in a.items():
        q = [s * c for c in p] + [sp.Integer(0)]
        for i in range(1, len(p)):
            q[i - 1] += i * p[i]
        out[s] = q
    return out


def _mul(a, b):
    out = {}
    for s1, p1 in a.items():
        for s2, p2 in b.items():
            s = sp.nsimplify(s1 + s2)
            q = out.setdefault(s, [])
            while len(q) < len(p1) + len(p2) - 1:
                q.append(sp.Integer(0))
            for i, x in enumerate(p1):
                for j, y in enumerate(p2):
                    q[i + j] += x * y
    return out


def _at0(a):
    return sum((p[0] if p else 0) for p in a.values())


def _first_order(r, u1, u2):
    """Eq. A1 with k = 1, lambda_1 = 1: U1 = f sin x, U2 = g cos x, Q = q cos x."""
    c1 = -(r * u1 + u2) / (r - 1)
    c2 = r * (u1 + u2) / (r - 1)
    f = _add({r: [-c1]}, {sp.Integer(1): [-c2 / r]})
    g = _add({r: [c1]}, {sp.Integer(1): [c2]})
    q = {r: [c1 * (r - 1 / r)]}
    return f, g, q


def second_order_tractions(r, u1, u2, degree=2):
    """t^(2) (sin 2x and cos 2x amplitudes) for u^(2) = 0 and first-order amplitudes u1, u2."""
    f, g, q = _first_order(r, u1, u2)
    fp, gp, qp = _d(f), _d(g), _d(q)
    # First-order derivatives (k = 1):
    # U1,1 = f cos x, U1,2 = f' sin x, U2,1 = -g sin x, U2,2 = g' cos x,
    # Q,1 = -q sin x, Q,2 = q' cos x.
    # Quadratic terms, reduced to their 2x harmonic with cos^2 = (1 + cos2x)/2,
    # sin^2 = (1 - cos2x)/2, sin cos = sin2x / 2:
    half = sp.Rational(1, 2)
    # (2.4): U1,1 U2,2 - U1,2 U2,1 = f g' cos^2 + f' g sin^2          -> cos2x: (f g' - f' g)/2
    n4 = _scale(_add(_mul(f, gp), _mul(fp, g), -1), half)
    # (2.5): -Q,1 U2,2 + Q,2 U2,1 = q g' sin cos - q' g cos sin       -> sin2x: (q g' - q' g)/2
    n5 = _scale(_add(_mul(q, gp), _mul(qp, g), -1), half)
    # (2.6): -Q,2 U1,1 + Q,1 U1,2 = -q' f cos^2 - q f' sin^2          -> cos2x: (-q' f + q f')/2
    n6 = _scale(_add(_mul(qp, f), _mul(q, fp), -1), -half)
    # traction forcing: T1 has Q U2,1 = -q g sin cos -> sin2x: -q g/2
    m1 = _scale(_mul(q, g), -half)
    # T2 has -Q U1,1 = -q f cos^2 -> cos2x: -q f/2
    m2 = _scale(_mul(q, f), -half)

    exps = sorted({sp.nsimplify(s) for s in list(n4) + list(n5) + list(n6)}
                  | {2 * r, sp.Integer(2)}, key=lambda s: float(s))
    unknowns = []

    def field(name):
        out = {}
        for i, s in enumerate(exps):
            cs = sp.symbols(f"{name}_{i}_0:{degree + 1}")
            unknowns.extend(cs)
            out[s] = list(cs)
        return out

    A, B, P = field("A"), field("B"), field("P")  # U1 = A sin2x, U2 = B cos2x, Q = P cos2x
    Ap, Bp, Pp = _d(A), _d(B), _d(P)
    # (2.4): 2 r A + B' + n4 = 0
    e4 = _add(_add(_scale(A, 2 * r), Bp), n4)
    # (2.5): A'' - 4A + 2 r P + n5 = 0
    e5 = _add(_add(_add(_d(Ap), A, -4), _scale(P, 2 * r)), n5)
    # (2.6): B'' - 4B - P' + n6 = 0
    e6 = _add(_add(_add(_d(Bp), B, -4), Pp, -1), n6)
    eqs = []
    for e in (e4, e5, e6):
        for p in e.values():
            eqs.extend(c for c in p if c != 0)
    eqs += [_at0(A), _at0(B)]  # u^(2) = 0 (homogeneous part of A2 with F(0) = G(0) = 0)
    sol = sp.solve(eqs, unknowns, dict=True)
    if len(sol) != 1:
        raise ValueError("no unique second-order solution")
    sol = sol[0]
    free = [u for u in unknowns if u not in sol]

    def val(expr):
        v = sp.sympify(expr).subs(sol)
        return v.subs({u: 0 for u in free})

    # (2.7) at order xi^2, 2x harmonic, at zeta = 0:
    # T1: U1,2 + r U2,1 + Q U2,1 -> A' - 2 r B + m1
    # T2: U2,2 - r U1,1 - Q - Q U1,1 -> B' - 2 r A - P + m2
    t1 = val(_at0(Ap) - 2 * r * _at0(B) + _at0(m1))
    t2 = val(_at0(Bp) - 2 * r * _at0(A) - _at0(P) + _at0(m2))
    return sp.nsimplify(t1), sp.nsimplify(t2)


def coefficients(r):
    """C_abg with t^(2)_a = -C_abg u_b u_g when u^(2) = 0 (Eq. 2.9 with lambda_1 = 1)."""
    t10, t20 = second_order_tractions(r, 1, 0)
    t01, t02 = second_order_tractions(r, 0, 1)
    t11, t12 = second_order_tractions(r, 1, 1)
    C111, C211 = -t10, -t20
    C122, C222 = -t01, -t02
    C112 = (-t11 - C111 - C122) / 2
    C212 = (-t12 - C211 - C222) / 2
    return {"C111": C111, "C122": C122, "C112": C112, "C211": C211, "C222": C222, "C212": C212}


def run(inputs, settings):
    r = sp.Rational(repr(float(inputs["r"])))
    delta = sp.Rational(repr(float(settings.get("degenerate_offset", 1e-9))))
    if r == 1:
        # Eq. A1 is singular at r = 1 (repeated root); take the mean of r = 1 -/+ delta.
        lo, hi = coefficients(1 - delta), coefficients(1 + delta)
        return {k: float((lo[k] + hi[k]) / 2) for k in lo}
    return {k: float(v) for k, v in coefficients(r).items()}
