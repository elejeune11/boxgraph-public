"""Loading authored records from disk.

records/<source-id>/
  source.yaml                  the Source (with its reader)
  quantities.yaml data.yaml added.yaml runs.yaml comparisons.yaml
  refinements.yaml questions.yaml references.yaml relations.yaml
  figures.yaml cited.yaml validations.yaml     each a YAML list (any may be absent)
  models/<model-id>/model.yaml + model.py
  text/page-NNN.txt            extracted page text (git-ignored), for citation checks

Nothing is computed here. Order of loading never matters (principle 11).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .schema import CanonicalQuantity, Model, Protocol, Record, Specimen

LIST_FILES = {
    "quantities": "quantities.yaml",
    "data": "data.yaml",
    "added": "added.yaml",
    "pipelines": "pipelines.yaml",
    "runs": "runs.yaml",
    "comparisons": "comparisons.yaml",
    "refinements": "refinements.yaml",
    "questions": "questions.yaml",
    "references": "references.yaml",
    "relations": "relations.yaml",
    "figures": "figures.yaml",
    "reading_requests": "reading_requests.yaml",
    "cited": "cited.yaml",
    "validations": "validations.yaml",
    "declined": "declined.yaml",
}


_FILE_DIGESTS: dict[tuple, str] = {}


class RecordLoadError(ValueError):
    pass


@dataclass
class LoadedRecord:
    path: Path
    record: Record
    model_code: dict[str, Path] = field(default_factory=dict)  # model id -> model.py

    @property
    def id(self) -> str:
        return self.record.source.id

    def source_pin(self) -> tuple[str, str] | None:
        """What pins the source's file: ('file', 'sha256:...') for a document, from the digest taken when its
        pages were extracted (ingest.json); ('tree', 'sha256:...') for code or data, from the record's `version`."""
        v = self.record.source.version or ""
        if self.record.source.kind.value in ("software", "dataset") and v.startswith("sha256:"):
            return ("tree", v)
        f = self.path / "ingest.json"
        if f.exists():
            try:
                h = json.loads(f.read_text()).get("sha256")
            except (OSError, ValueError, AttributeError):
                h = None
            if isinstance(h, str) and h:
                return ("file", "sha256:" + h.removeprefix("sha256:"))
        return None

    def source_differs(self) -> str | None:
        """Why the document present is not the one this record was read from (its digest is not the pinned
        one), or None: it is the one, it is absent, or nothing pins it."""
        pin, p = self.source_pin(), self.source_file()
        if pin is None or pin[0] != "file" or p is None or not p.is_file():
            return None
        st = p.stat()
        key = (str(p), st.st_size, st.st_mtime_ns)
        if key not in _FILE_DIGESTS:
            _FILE_DIGESTS[key] = "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()
        got = _FILE_DIGESTS[key]
        return None if got == pin[1] else f"its digest is {got[:19]}..., not the pinned {pin[1][:19]}..."

    def page_text(self, page: int) -> str | None:
        f = self.path / "text" / f"page-{page:03d}.txt"
        return f.read_text(errors="replace") if f.exists() else None

    def has_text(self) -> bool:
        return (self.path / "text").is_dir()

    def source_file(self) -> Path | None:
        """The source's file (e.g. its PDF): absolute, or relative to the project
        root that holds records/<id>/."""
        f = self.record.source.file
        if not f:
            return None
        p = Path(f)
        if p.is_absolute():
            return p if p.exists() else None
        for base in (self.path.parent.parent, Path.cwd()):
            if (base / p).exists():
                return base / p
        return None

    def digest(self) -> str:
        """Content hash of the authored record, code included. Fields left at their default are not part
        of it, so a field the schema gains later does not change the digest of a record that does not use it."""
        h = hashlib.sha256()
        h.update(json.dumps(self.record.model_dump(mode="json", exclude_defaults=True), sort_keys=True).encode())
        for mid in sorted(self.model_code):
            h.update(mid.encode())
            h.update(self.model_code[mid].read_bytes())
        from .engine import shared_bytes  # the corpus's shared code (DECISIONS, Shared code of a corpus)

        h.update(shared_bytes(self.path))
        return h.hexdigest()[:16]


def _read_yaml(path: Path):
    try:
        with path.open() as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise RecordLoadError(f"{path}: invalid YAML: {e}") from None


def load_record(path: str | Path) -> LoadedRecord:
    path = Path(path)
    src = path / "source.yaml"
    if not src.exists():
        raise RecordLoadError(f"{path}: no source.yaml")
    raw: dict = {"source": _read_yaml(src)}
    for key, fname in LIST_FILES.items():
        f = path / fname
        if f.exists():
            content = _read_yaml(f)
            if content is None:
                content = []
            if not isinstance(content, list):
                raise RecordLoadError(f"{f}: expected a YAML list")
            raw[key] = content
    models = []
    code: dict[str, Path] = {}
    mdir = path / "models"
    if mdir.is_dir():
        for d in sorted(p for p in mdir.iterdir() if p.is_dir()):
            my = d / "model.yaml"
            if not my.exists():
                raise RecordLoadError(f"{d}: no model.yaml")
            m = _read_yaml(my)
            if not isinstance(m, dict):
                raise RecordLoadError(f"{my}: expected a mapping")
            if m.get("id") != d.name:
                raise RecordLoadError(f"{my}: id {m.get('id')!r} must equal its directory name {d.name!r}")
            models.append(m)
            if (d / "model.py").exists():
                code[d.name] = d / "model.py"
    raw["models"] = models
    try:
        rec = Record.model_validate(raw)
    except Exception as e:  # pydantic ValidationError
        raise RecordLoadError(f"{path}: {e}") from None
    return LoadedRecord(path=path, record=rec, model_code=code)


def load_all(root: str | Path) -> list[LoadedRecord]:
    root = Path(root)
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir() and (p / "source.yaml").exists()):
        out.append(load_record(d))
    return out


def _corpus_file(path: str | Path, name: str) -> Path:
    """A file of a record's corpus, beside the records folder, given a record's folder or the records folder."""
    p = Path(path).resolve()
    return (p.parent.parent if (p / "source.yaml").is_file() else p.parent) / name


def _corpus_list(f: Path, cls) -> list:
    content = _read_yaml(f) or []
    if not isinstance(content, list):
        raise RecordLoadError(f"{f}: expected a YAML list")
    try:
        items = [cls.model_validate(x) for x in content]
    except Exception as e:  # pydantic ValidationError
        raise RecordLoadError(f"{f}: {e}") from None
    ids = [c.id for c in items]
    if len(ids) != len(set(ids)):
        raise RecordLoadError(f"{f}: ids repeat: {sorted({i for i in ids if ids.count(i) > 1})}")
    return items


def registry_path(path: str | Path) -> Path:
    """Where the quantity registry of a record's corpus would be: quantities.yaml beside the records
    folder, given a record's folder or the records folder itself (DECISIONS, Quantity registry)."""
    return _corpus_file(path, "quantities.yaml")


def load_registry(path: str | Path) -> dict[str, CanonicalQuantity] | None:
    """The corpus registry a record (or a records folder) belongs to, by id; None if the corpus has none."""
    f = registry_path(path)
    if not f.is_file():
        return None
    return {c.id: c for c in _corpus_list(f, CanonicalQuantity)}


def load_specimens(path: str | Path) -> list[Specimen]:
    """The specimens of the corpus a record (or a records folder) belongs to: specimens.yaml beside the
    records folder; none if the corpus has no such file (DECISIONS, Specimen identity)."""
    f = _corpus_file(path, "specimens.yaml")
    if not f.is_file():
        return []
    items = _corpus_list(f, Specimen)
    seen: dict[tuple[str, str], str] = {}
    for s in items:
        for x in s.labels:
            if (x.record, x.label) in seen:
                raise RecordLoadError(f"{f}: {x.record} label {x.label!r} is given to both {seen[(x.record, x.label)]} and {s.id}")
            seen[(x.record, x.label)] = s.id
    return sorted(items, key=lambda s: s.id)


def load_protocols(path: str | Path) -> list[Protocol]:
    """The protocols of the corpus a record (or a records folder) belongs to: protocols.yaml beside the
    records folder; none if the corpus has no such file (DECISIONS, Protocols)."""
    f = _corpus_file(path, "protocols.yaml")
    return sorted(_corpus_list(f, Protocol), key=lambda p: p.id) if f.is_file() else []


def model_by_id(lr: LoadedRecord, mid: str) -> Model | None:
    for m in lr.record.models:
        if m.id == mid:
            return m
    return None
