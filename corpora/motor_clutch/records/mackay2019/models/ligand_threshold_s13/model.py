def run(inputs, settings):
    i = inputs
    num = i["b"] * i["delta"] - i["phi"] * i["Kon"] * (i["b"] + i["CI"] * i["Kin"])
    return {"L_thr": num / (i["phi"] * i["CI"] * i["Kin"] * i["Kon"]) / i["ratio"]}
