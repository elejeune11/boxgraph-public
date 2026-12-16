"""Port (our code) of lines 1384-1389 of calculate_pwdb_input_parameters.m (pwdb v0.1): the peripheral
vascular resistance that gives the desired MAP for one subject,
  mean_flow = HR SV / 1000 / (1000 60)   (m^3/s, from bpm and ml)
  network_r = 133.33 p_drop / mean_flow
  pvr = (133.33 MAP - p_out) / mean_flow - network_r,   p_out = 33.2 x 133.33 Pa (line 2136).
The code's own mmHg factor (133.33) is an input. HR, SV and MAP are taken from curves over age at this age."""


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at {x}")


def run(inputs, settings):
    age, k = inputs["age"], inputs["mmhg"]
    hr, sv, mbp = _at(inputs["hr"], age), _at(inputs["sv"], age), _at(inputs["mbp"], age)
    mean_flow = hr * sv / 1000 / (1000 * 60)
    network_r = (k * inputs["p_drop"]) / mean_flow
    return {"pvr": ((k * mbp) - inputs["p_out"] * k) / mean_flow - network_r}
