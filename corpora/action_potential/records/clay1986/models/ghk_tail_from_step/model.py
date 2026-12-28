# Eq. 1 as printed, outward current positive; A, the same at both potentials, is set by the step current.
import math


def current_per_A(V, Ko, Ki, kTq):
    e = math.exp(V / kTq)
    if abs(V) < 1e-9:
        return -kTq * (Ko - Ki)  # the limit of V/(1 - exp(qV/kT)) at V = 0
    return V * (Ko - Ki * e) / (1 - e)


def run(inputs, settings):
    Ko, Ki, kTq = inputs["Ko"], inputs["Ki"], inputs["kTq"]
    A = inputs["I_step"] / current_per_A(inputs["V_step"], Ko, Ki, kTq)
    return {"I_tail": -A * current_per_A(inputs["V_tail"], Ko, Ki, kTq)}


def symbolic():
    import sympy as sp
    I_step, Ko, Ki, kTq = sp.symbols("I_step Ko Ki kTq", positive=True)
    V_step, V_tail = sp.symbols("V_step V_tail", real=True)

    def f(V):
        return V * (Ko - Ki * sp.exp(V / kTq)) / (1 - sp.exp(V / kTq))

    return {"I_tail": -I_step * f(V_tail) / f(V_step)}
