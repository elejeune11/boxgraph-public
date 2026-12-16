"""Scratch probe (not a reading): print what find_axes sees in a rendered crop."""
import sys

from boxgraph import digitize as dg

img = dg.load_image(sys.argv[1])
fa = dg.find_axes(img)
print("box", fa.box)
print("x_axis_row", fa.x_axis_row, "y_axis_col", fa.y_axis_col)
print("x_ticks", [round(v, 1) for v in fa.x_ticks])
print("x_minor", [round(v, 1) for v in fa.x_minor])
print("y_ticks", [round(v, 1) for v in fa.y_ticks])
print("y_minor", [round(v, 1) for v in fa.y_minor])
