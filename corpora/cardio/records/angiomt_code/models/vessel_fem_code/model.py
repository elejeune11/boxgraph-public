# Port (our code) of AngioMT's vessel-domain solve, applied to one straight vessel instead of a meshed image:
#   AngioMT_Main.m lines 156 (inlet nodes), 159 (edge nodes), 164-214 (edge flux per element side),
#   221 and global_matrices.m lines 3-37 (element stiffness and force, assembly),
#   228-249 (inlet Dirichlet condition, direct solve, filtering), 252-258 (vessel lists),
#   and aux_var.m lines 12-52 (area-averaged concentration: 'Vascular Oxygen', stored in T(k,1), line 361).
# The geometry is ours (Im2mesh is not part of the release): a rectangle L x w of vessel, cut into right
# triangles of side elem_px pixels, counter-clockwise; its top and bottom rows are the vessel-tissue edge, its
# first and last columns the inlets at the image's left and right edges. The code holds no pixel size: with
# settings coordinates = "pixels" the mesh coordinates are pixel indices, as in the code; "metres" converts
# them to metres (our variant, for the consistency of D, Flux and s1 given in SI units).
import numpy as np


def _mesh(nx, ny, dx, dy):
    # nodes: [id x y] with 1-based ids, as nodes_inlet in AngioMT_Main.m line 96
    ids = np.arange(1, (nx + 1) * (ny + 1) + 1).reshape(ny + 1, nx + 1)
    xs, ys = np.meshgrid(np.arange(nx + 1) * dx, np.arange(ny + 1) * dy)
    nodes = np.column_stack([ids.ravel(), xs.ravel(), ys.ravel()])
    el = []
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = ids[j, i], ids[j, i + 1], ids[j + 1, i + 1], ids[j + 1, i]
            el.append([a, b, c])
            el.append([a, c, d])
    return nodes, np.array(el, dtype=int)


def _global_matrices(nodes, element, D, Q, s):
    # global_matrices.m: K_g, F_g on the rows of `nodes` (row r holds node id nodes[r,0])
    row = {int(n): r for r, n in enumerate(nodes[:, 0])}
    n = len(nodes)
    K_g = np.zeros((n, n))
    F_g = np.zeros(n)
    for k in range(element.shape[0]):
        r = [row[int(e)] for e in element[k]]
        (x1, y1), (x2, y2), (x3, y3) = (nodes[r[0], 1:3], nodes[r[1], 1:3], nodes[r[2], 1:3])
        l1 = np.hypot(x2 - x1, y2 - y1)
        l2 = np.hypot(x3 - x2, y3 - y2)
        l3 = np.hypot(x1 - x3, y1 - y3)
        A_e = 0.5 * np.linalg.det(np.array([[1, x1, y1], [1, x2, y2], [1, x3, y3]]))
        B_e = (0.5 / A_e) * np.array([[y2 - y3, y3 - y1, y1 - y2], [x3 - x2, x1 - x3, x2 - x1]])
        K_e = D * A_e * B_e.T @ B_e
        F_e_b = s * A_e * (1 / 3) * 1.0  # [1:1:1] is the scalar 1 in MATLAB: the same value at the three nodes
        F_e_t = (Q[k, 0] * l1 * 0.5 * np.array([1, 1, 0]) + Q[k, 1] * l2 * 0.5 * np.array([0, 1, 1])
                 + Q[k, 2] * l3 * 0.5 * np.array([1, 0, 1]))
        F_e = F_e_b + F_e_t
        for i in range(3):
            for j in range(3):
                K_g[r[i], r[j]] += K_e[i, j]
            F_g[r[i]] += F_e[i]
    return K_g, F_g


def _edge_flux(element_inlet, Edge_only, Flux):
    # AngioMT_Main.m lines 164-214: which side of each edge element carries the flux
    edge = set(int(e) for e in Edge_only)
    ee1 = np.array([len(edge.intersection(int(v) for v in row)) for row in element_inlet])
    loc1 = list(np.where(ee1 == 3)[0]) + list(np.where(ee1 == 2)[0])
    Qn = np.zeros(element_inlet.shape)
    for b in loc1:
        el = [int(v) for v in element_inlet[b]]
        nn = 6 - sum(p + 1 for p, v in enumerate(el) if v in edge)
        if nn == 1:
            Qn[b, 1] = Flux
        elif nn == 2:
            Qn[b, 2] = Flux
        elif nn == 3:
            Qn[b, 0] = Flux
        elif nn == 0:
            bb = sorted(set(np.where((element_inlet[:, 1] == el[0]) | (element_inlet[:, 2] == el[0])
                                     | (element_inlet[:, 0] == el[1]) | (element_inlet[:, 2] == el[1])
                                     | (element_inlet[:, 0] == el[2]) | (element_inlet[:, 1] == el[2]))[0]))
            temp = []
            for j in bb:
                bbb = sorted(set(int(v) for v in element_inlet[j]).intersection(el))
                if len(bbb) == 2:
                    temp += bbb
            if temp:
                vals, counts = np.unique(temp, return_counts=True)
                node_common = vals[np.argmax(counts)]  # MATLAB mode: the smallest of the most frequent
                if node_common == el[0]:
                    Qn[b, 1] = Flux
                elif node_common == el[1]:
                    Qn[b, 2] = Flux
                elif node_common == el[2]:
                    Qn[b, 0] = Flux
    return Qn


def run(inputs, settings):
    D1, Flux, s1, C_in = inputs["D1"], inputs["Flux"], inputs["s1"], inputs["C_in"]
    h = inputs["pixel"]
    elem = float(settings.get("elem_px", 10))
    Lpx, wpx = inputs["L"] / h, inputs["w"] / h
    nx = max(1, int(round(Lpx / elem)))
    ny = max(1, int(round(wpx / elem)))
    unit = 1.0 if settings.get("coordinates", "pixels") == "pixels" else h * 1e-6
    nodes_inlet, element_inlet = _mesh(nx, ny, Lpx / nx * unit, wpx / ny * unit)
    xs, ys = nodes_inlet[:, 1], nodes_inlet[:, 2]
    # line 156: inlet nodes at the smallest and largest x of the mesh
    Inlet = np.concatenate([nodes_inlet[xs == xs.min(), 0], nodes_inlet[xs == xs.max(), 0]]).astype(int)
    # line 159: edge nodes, the vessel nodes shared with tissue (here the top and bottom rows)
    Edge_only = np.sort(nodes_inlet[(ys == ys.min()) | (ys == ys.max()), 0].astype(int))
    Qn = _edge_flux(element_inlet, Edge_only, Flux)
    K_g, F_g = _global_matrices(nodes_inlet, element_inlet, D1, Qn, s1)
    # lines 228-238: inlet Dirichlet condition, node by node
    for G in Inlet:
        x = int(np.where(nodes_inlet[:, 0] == G)[0][0])
        F_g = F_g - K_g[:, x] * C_in
        K_g[:, x] = 0.0
        K_g[x, :] = 0.0
        K_g[x, x] = 1.0
        F_g[x] = C_in
    C = np.linalg.solve(K_g, F_g)  # line 240, C = K_g\F_g
    n_out = int(np.sum((C < 0) | (C > C_in)))
    C = np.where((C < 0) | (C > C_in), 0.0, C)  # lines 243-249: negatives and values above C_in set to zero
    # aux_var.m: area average of the centroid concentration over the vessel elements
    row = {int(n): r for r, n in enumerate(nodes_inlet[:, 0])}
    area = 0.0
    c_area = 0.0
    for el in element_inlet:
        r = [row[int(e)] for e in el]
        (x1, y1), (x2, y2), (x3, y3) = (nodes_inlet[r[0], 1:3], nodes_inlet[r[1], 1:3], nodes_inlet[r[2], 1:3])
        A_e = 0.5 * np.linalg.det(np.array([[1, x1, y1], [1, x2, y2], [1, x3, y3]]))
        C_ce = (C[r[0]] + C[r[1]] + C[r[2]]) / 3.0  # N_ec' * C at the centroid: each shape function is 1/3
        area += A_e
        c_area += A_e * C_ce
    C_avg = c_area / area
    return {"C_avg": float(C_avg), "vessel_ox": float(C_avg / C_in),
            "C_min_norm": float(C.min() / C_in), "filtered_fraction": n_out / len(C)}
