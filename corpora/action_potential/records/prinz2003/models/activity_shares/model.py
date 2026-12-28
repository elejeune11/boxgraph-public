# Shares of the spontaneous activity classes from the Fig. 7C table (p. 11): cells are named
# <type under 3 nA>3_<spontaneous type>0 with s, t, b, i for silent, tonically active, bursting, irregular.
def run(inputs, settings):
    col = {c: sum(inputs[r + "3_" + c + "0"] for r in "stbi") for c in "stbi"}
    whole = inputs["whole"]
    one_spike = inputs["bursters"] - col["b"]
    return {
        "total": float(sum(col.values())),
        "pct_silent": 100.0 * col["s"] / whole,
        "pct_irregular": 100.0 * col["i"] / whole,
        "pct_one_spike": 100.0 * one_spike / whole,
        "pct_spiking": 100.0 * (col["t"] - one_spike) / whole,
    }
