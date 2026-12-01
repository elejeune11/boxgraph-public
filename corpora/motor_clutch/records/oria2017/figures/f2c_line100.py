"""f2c_line100: read by read_panel in the shared code _kit.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)
read_panel = _kit.read_panel

CONFIG = {
    "ylabels": [
        0.0,
        0.5,
        1.0,
        1.5,
        2.0
    ],
    "xlabels": [
        0.1,
        1,
        10,
        100
    ],
    "xticks_used": 4,
    "markers": [
        [
            "red",
            "filled"
        ],
        [
            "black",
            "filled"
        ],
        [
            "blue",
            "filled"
        ]
    ],
    "exclude": [
        [
            60,
            1000,
            1.55,
            2.1
        ]
    ],
    "series": {
        "colour": "black",
        "what": "line",
        "style": "solid"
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
