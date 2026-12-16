# Direct grid neighbours among the 9 pyloric pacemaker models of Fig. 10 (p. 15): two models are
# direct neighbours when 7 of their 8 conductances are identical and the 8th takes adjacent grid
# values. IH and Ileak are identical in all 9 (Fig. 10 caption), so only the 6 listed
# conductances are compared. The grid step of each conductance is its maximum / (n_values - 1)
# (6 equidistant values from 0 to the maximum, p. 3). Groups are the connected components of the
# direct-neighbour graph.
CH = ["Na", "CaT", "CaS", "A", "KCa", "Kd"]


def run(inputs, settings):
    nv = inputs["n_values"]
    step = {c: inputs[f"max_{c}"] / (nv - 1) for c in CH}
    models = [[inputs[f"{c}{i}"] for c in CH] for i in range(1, 10)]

    def neighbours(a, b):
        diff = [k for k in range(6) if abs(a[k] - b[k]) > 1e-9 * max(1.0, abs(a[k]))]
        return len(diff) == 1 and abs(abs(a[diff[0]] - b[diff[0]]) - step[CH[diff[0]]]) < 1e-9 * step[CH[diff[0]]]

    adj = {i: [j for j in range(9) if j != i and neighbours(models[i], models[j])] for i in range(9)}
    seen, groups = set(), []
    for i in range(9):
        if i in seen or not adj[i]:
            continue
        stack, comp = [i], set()
        while stack:
            k = stack.pop()
            if k in comp:
                continue
            comp.add(k)
            stack.extend(adj[k])
        seen |= comp
        groups.append(len(comp))
    return {"n_with_neighbour": float(sum(1 for i in range(9) if adj[i])),
            "n_pairs": float(sum(1 for g in groups if g == 2)),
            "n_triplets": float(sum(1 for g in groups if g == 3))}
