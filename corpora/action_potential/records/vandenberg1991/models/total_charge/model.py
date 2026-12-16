# Total equivalent gating charge from C1 to O in the extended model: three C1-C4 steps
# (rates y, z), C4-C5 (a, b) and C5-O (c, d), each the sum of its forward and reverse dependences.
def run(inputs, settings):
    yz = inputs["q_y"] * inputs["x_y"] + inputs["q_z"] * inputs["x_z"]
    ab = inputs["q_a"] * inputs["x_a"] + inputs["q_b"] * inputs["x_b"]
    cd = inputs["q_c"] * inputs["x_c"] + inputs["q_d"] * inputs["x_d"]
    return {"q_total": 3 * yz + ab + cd}


def symbolic():
    import sympy as sp
    s = sp.symbols("q_y x_y q_z x_z q_a x_a q_b x_b q_c x_c q_d x_d", positive=True)
    qy, xy, qz, xz, qa, xa, qb, xb, qc, xc, qd, xd = s
    return {"q_total": 3 * (qy * xy + qz * xz) + qa * xa + qb * xb + qc * xc + qd * xd}
