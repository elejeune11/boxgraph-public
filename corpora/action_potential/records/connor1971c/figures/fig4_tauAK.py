"""Fig. 4 (p. 12): the line labelled tau_AK (the upper line). The scanned line breaks at markers
and passes the tick label "100", so it is followed from one seed per stretch, each kept to its own
x range: the flat left part, the slope (three stretches) and, right of the y axis and the label,
the last segments from +5 mV. See _fig45.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig45", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig45.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read4(image, at, [(267, 93, -60, -38), (767, 360, -40, -26), (1000, 618, -28, -5),
                                (2050, 1760, -6, -1), (2900, 2290, 5, 31)])
