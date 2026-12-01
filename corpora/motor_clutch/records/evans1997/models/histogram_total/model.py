# Each simulation ends in one rupture, so the bars of a histogram of rupture forces add up to the number
# of simulations at that loading rate (200, Fig. 4 caption and p. 8). A bar counts whole events, so each
# value read off the figure is taken to the nearest whole number before adding (the reading's offsets
# are under a quarter of an event). Empty bins have no bar and add 0.
def run(inputs, settings):
    return {"total": float(sum(round(y) for y in inputs["counts"]["y"]))}
