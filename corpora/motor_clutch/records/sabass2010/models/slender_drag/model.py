"""Drag coefficient of a slender fiber moving along its axis, xi = 2 pi eta L / ln(L/d)
(resistive-force theory, leading order). The paper does not print its formula."""
import math


def run(inputs, settings):
    L_nm = inputs["L"] * 1e3
    xi_SI = 2 * math.pi * inputs["eta"] * inputs["L"] * 1e-6 / math.log(L_nm / inputs["d"])   # N s/m
    return {"xi": xi_SI * 1e3}        # 1 N s/m = 1e12 pN s / 1e9 nm = 1e3 pN s/nm
