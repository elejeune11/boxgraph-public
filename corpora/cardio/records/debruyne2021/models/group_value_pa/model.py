# The text's group mean of mean aortic pressure placed at the category position g of Suppl. Figs. S2-S3.


def run(inputs, settings):
    g = int(round(inputs["g"]))
    return {"v": inputs["m" + str(g)]}
