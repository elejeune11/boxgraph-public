"""Fig. 5F (PDF p. 7): the open squares with their error bars, via fig5_data.py (pinned by hash)."""
import hashlib
import importlib.util
from pathlib import Path

TABLE = Path(__file__).with_name("fig5_data.py")
TABLE_SHA256 = "b0e89a2535f0eca5817e8a615d29501254682df207bdcd8be2051b01c0bdb95f"
PANEL = "F"


def read(image, at):
    if hashlib.sha256(TABLE.read_bytes()).hexdigest() != TABLE_SHA256:
        raise RuntimeError("fig5_data.py changed; re-check this reading and update TABLE_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_fig5", TABLE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_panel(image, at, PANEL)
