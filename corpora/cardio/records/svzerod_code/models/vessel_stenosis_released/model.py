"""Adapter: runs the released svZeroDSolver's blood-vessel block (BloodVessel) with a stenosis
coefficient under a constant inflow, and returns the steady pressure drop across it.

Network: FLOW inlet (constant Q) -> BloodVessel (R_poiseuille = R, stenosis_coefficient = S) ->
PRESSURE outlet (0). cgs throughout (g/cm^4/s, g/cm^7, cm^3/s, dyn/cm^2). The solver runs in its
own interpreter through the simulate.py of coronary_released, which this adapter reuses.
"""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "svzerod_coronary_released_adapter", os.path.join(_here, "..", "coronary_released", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    n = int(settings.get("n_pts", 11))
    cycles = int(settings.get("n_cycles", 2))
    Q = inputs["Q"]
    config = {
        "simulation_parameters": {
            "number_of_cardiac_cycles": cycles,
            "number_of_time_pts_per_cardiac_cycle": n,
            "output_all_cycles": False,
        },
        "boundary_conditions": [
            {"bc_name": "INFLOW", "bc_type": "FLOW", "bc_values": {"Q": [Q, Q], "t": [0.0, 1.0]}},
            {"bc_name": "OUT", "bc_type": "PRESSURE", "bc_values": {"P": [0.0, 0.0], "t": [0.0, 1.0]}},
        ],
        "vessels": [{
            "boundary_conditions": {"inlet": "INFLOW", "outlet": "OUT"},
            "vessel_id": 0, "vessel_length": 1.0, "vessel_name": "v0",
            "zero_d_element_type": "BloodVessel",
            "zero_d_element_values": {"R_poiseuille": inputs["R"], "stenosis_coefficient": inputs["S"]}}],
    }
    res = _base.simulate(config, [["v0", "pressure_in"], ["v0", "pressure_out"]])
    return {"dp": res["v0:pressure_in"][-1] - res["v0:pressure_out"][-1]}
