# Effective network constant k_net of a ligand pulled at the centre of the chain (Methods p. 8):
#   k_2 = k_sub + ((k_link)^-1 + (k_sub)^-1)^-1
#   k_i = k_sub + ((k_link)^-1 + (k_{i-1})^-1)^-1      for 3 <= i <= nl/2 - 1
#   k_net = k_sub + 2((k_link)^-1 + (k_{nl/2-1})^-1)^-1
# Our reading for the index: m = floor(nl/2) - 1 terms; k_1 = k_sub (the end ligand, so the i = 2 line is
# the general line with k_1 = k_sub); for m < 1 (nl < 4) k_net = k_sub + 2 (1/k_link + 1/k_sub)^-1 is used
# (nl = 5 gives m = 1 anyway). Units: spring constants in pN/nm.


def ratio(r, nl):
    """k_net / k_sub for k_link / k_sub = r (the iteration is homogeneous of degree one)."""
    m = max(1, int(nl // 2) - 1)
    k = 1.0                       # k_1 = k_sub
    for _ in range(2, m + 1):
        k = 1.0 + 1.0 / (1.0 / r + 1.0 / k) if r > 0 else 1.0
    if r <= 0:
        return 1.0
    return 1.0 + 2.0 / (1.0 / r + 1.0 / k)


def run(inputs, settings):
    return {"knet_ksub": ratio(inputs["klink_ksub"], inputs["nl"])}
