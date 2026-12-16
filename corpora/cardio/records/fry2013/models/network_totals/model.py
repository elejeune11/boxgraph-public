# Counts of the network's vessel classes added up.


def run(inputs, settings):
    obs = inputs["n_art"] + inputs["n_cap"]
    micro = obs + inputs["n_ven"]
    return {"n_obs": obs, "n_micro": micro, "n_total": micro + inputs["n_up"] + inputs["n_down"],
            "cap_per_term": inputs["n_cap"] / inputs["n_term"]}
