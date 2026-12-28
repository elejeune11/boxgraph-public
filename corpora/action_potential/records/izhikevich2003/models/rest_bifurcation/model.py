# Kind of bifurcation of the resting state of Eqs. (1)-(2), with the quadratic of Eq. (1) written
# 0.04 v^2 + k1 v + k0. At a fixed point u = b v, and the Jacobian of (v, u) is
#   [[f'(v), -1], [a b, -a]],  f'(v) = 2 * 0.04 * v + k1,
# with trace f'(v) - a and determinant a (b - f'(v)). The resting state is the lower fixed point,
# stable while trace < 0 and determinant > 0; as I rises it moves up in v, so f'(v) rises.
#   determinant = 0 at v_sn = (b - k1) / (2 * 0.04): the fixed points merge (saddle-node);
#   trace = 0       at v_h  = (a - k1) / (2 * 0.04): a pair of imaginary eigenvalues (Andronov-Hopf).
# Whichever v is lower is met first. k0 shifts the current at which this happens, not which it is.
QUAD = 0.04  # the coefficient of v^2 in both quadratics the paper prints


def run(inputs, settings):
    a, b, k1 = inputs["a"], inputs["b"], inputs["k1"]
    if a <= 0:
        return {"kind": None}  # the determinant's sign argument needs a > 0
    v_sn = (b - k1) / (2 * QUAD)
    v_h = (a - k1) / (2 * QUAD)
    if v_h < v_sn:
        det_at_h = a * (b - (2 * QUAD * v_h + k1))
        return {"kind": "Andronov-Hopf" if det_at_h > 0 else None}
    if v_sn < v_h:
        trace_at_sn = (2 * QUAD * v_sn + k1) - a
        return {"kind": "saddle-node" if trace_at_sn < 0 else None}
    return {"kind": None}  # both at once
