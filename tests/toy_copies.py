"""Copies of the toy fixtures that a test may edit before building them."""

import shutil
from pathlib import Path

import yaml

FX = Path(__file__).parent / "fixtures"


def entry(doc: list, id_: str) -> dict:
    return next(x for x in doc if x["id"] == id_)


def toy_records(tmp_path: Path, **edits) -> Path:
    """The toy and toy2 fixtures under tmp_path, with `<record>/<file>` -> a function that edits the parsed YAML."""
    root = tmp_path / "records"
    for name in ("toy", "toy2"):
        shutil.copytree(FX / name, root / name)
    for where, fn in edits.items():
        f = root / where
        doc = yaml.safe_load(f.read_text()) if f.exists() else []
        fn(doc)
        f.write_text(yaml.safe_dump(doc, sort_keys=False))
    return root


def registry_corpus(tmp_path: Path, **edits) -> Path:
    """The registry fixture corpus under tmp_path (its records in `records/`), with `<path>` -> a function that edits the parsed YAML."""
    root = tmp_path / "corpus"
    shutil.copytree(FX / "registry_corpus", root)
    for where, fn in edits.items():
        f = root / where
        doc = yaml.safe_load(f.read_text()) if f.exists() else []
        fn(doc)
        f.write_text(yaml.safe_dump(doc, sort_keys=False))
    return root
