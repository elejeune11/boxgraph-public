"""Port (our code): the sampling rate of the extracted pulse waves. Nektar1D writes its history files
every output_dt (calculate_pwdb_input_parameters.m line 2392) and extract_pwdb_simulation_data.m (line 71)
passes ds_factor = 2 to ConvertHistoryFiles.m, which keeps every ds_factor-th sample and divides fs by it
(lines 329-337): fs = 1 / (output_dt ds_factor)."""


def run(inputs, settings):
    return {"fs": 1.0 / (inputs["output_dt"] * inputs["ds_factor"])}


def symbolic():
    import sympy as sp
    output_dt, ds_factor = sp.symbols("output_dt ds_factor", positive=True)
    return {"fs": 1 / (output_dt * ds_factor)}
