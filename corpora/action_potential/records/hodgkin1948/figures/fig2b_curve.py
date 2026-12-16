"""Text-fig. 2, curve b (class 2 axon): the drawn recovery curve. Calibration and tracing in
_fig2.py. Three stretches:
- the steep rise between the filled dot at ~1.6 ms and the hump (x < 2.65 ms), followed row by row
  from a seed at 108 %, kept between 88 and 122 %; the rows where it crosses the dashed 100 % line
  are left out and bridged along the line;
- the rest of the rise and the supernormal hump, column by column from a seed at 5 ms, where the
  curve is the only line above 120 %;
- the subnormal tail, column by column from a seed at 18 ms (the lower of the two lines there).
Positions within 0.4 ms of the crossing with the 100 % line near 11 ms are not read."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
Fig = _m.Fig


def read(image, at):
    F = Fig(image)
    steep = [x for x in at if float(x) < 2.65]
    rest = [x for x in at if float(x) >= 2.65]
    out = F.read_steep(steep, (2.2, 108.0), 88.0, 122.0, "curve b (drawn line), steep rise") if steep else []
    out += F.read_curve(rest, [(2.65, 10.6, (5.0, 126.0)), (11.4, 24.0, (18.0, 93.0))],
                        "curve b (drawn line)") if rest else []
    return out
