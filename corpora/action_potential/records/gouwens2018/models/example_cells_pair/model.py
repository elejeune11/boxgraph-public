def run(inputs, settings):
    return {"rheobase": {"x": [1.0, 2.0], "y": [inputs["r1"], inputs["r2"]]},
            "slope": {"x": [1.0, 2.0], "y": [inputs["s1"], inputs["s2"]]}}
