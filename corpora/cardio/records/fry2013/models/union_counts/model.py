# Set arithmetic on the two observed networks and their union.


def run(inputs, settings):
    u = inputs["n_union"]
    return {"control_only": u - inputs["n_dilated"], "dilated_only": u - inputs["n_control"]}
