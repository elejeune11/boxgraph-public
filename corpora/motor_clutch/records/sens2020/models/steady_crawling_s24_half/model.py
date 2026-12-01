"""Eq. S24 with the cell velocity of the main text, v_cell = (v1 - v2)/2 (p. 3): with v_i = v_p - v_r,i this is
v_cell bar = (r2 log r2 - r1 log r1)/2. The steady state itself is solved as in steady_crawling_s24."""
import importlib.util
import math
import os

_spec = importlib.util.spec_from_file_location(
    "sens2020_steady_crawling_s24",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "steady_crawling_s24", "model.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    got = _m.solve(inputs["vp"], inputs["ron"])
    if got is None:
        return {"vcell": 0.0}
    r1, r2 = got
    return {"vcell": (r2 * math.log(r2) - r1 * math.log(r1)) / 2.0}
