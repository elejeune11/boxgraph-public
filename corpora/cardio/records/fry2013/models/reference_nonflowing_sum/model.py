# Arterioles flowing only when dilated (all set below threshold) plus the dilated-only
# capillaries that remain nonflowing.


def run(inputs, settings):
    art_dil_only = inputs["n_union"] - inputs["n_control"] - inputs["n_cap_dil_only"]
    return {"n_nonflowing": art_dil_only + inputs["n_cap_nonflow"]}
