# Full dissociation; K2HPO4 carries two potassium ions.


def run(inputs, settings):
    return {"Ki": inputs["glutamate"] + inputs["fluoride"] + 2 * inputs["phosphate"]}


def symbolic():
    import sympy as sp
    glutamate, fluoride, phosphate = sp.symbols("glutamate fluoride phosphate", positive=True)
    return {"Ki": glutamate + fluoride + 2 * phosphate}
