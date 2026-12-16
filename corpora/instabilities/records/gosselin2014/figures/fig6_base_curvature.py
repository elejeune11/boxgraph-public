import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _figlib as F  # noqa: E402



def read(image, at):
    return F.read_fig6(image, at)
