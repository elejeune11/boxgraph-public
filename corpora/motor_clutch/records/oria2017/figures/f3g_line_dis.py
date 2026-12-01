"""f3g_line_dis: read by read_panel in the shared code _kit.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)
read_panel = _kit.read_panel

CONFIG = {
    "ylabels": [
        None,
        1.0,
        2.0,
        3.0
    ],
    "xlabels": [
        0.1,
        1,
        10,
        100,
        1000
    ],
    "markers": [
        [
            "black",
            "filled"
        ],
        [
            "black",
            "open"
        ]
    ],
    "exclude": [
        [
            0.1,
            1000,
            3.05,
            4.0
        ]
    ],
    "series": {
        "colour": "black",
        "what": "line",
        "style": "dashed"
    },
    "marker_at": [
        0.5,
        1.5,
        5,
        11,
        18,
        30,
        150
    ]
}


def read(image, at):
    return read_panel(image, at, CONFIG)
