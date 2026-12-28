"""Sources for whoever builds without the owner's files (DECISIONS, Fetching sources).

Papers, released code and data are never committed: they live under the project's ignored
`corpus/`. A record pins the file it was read from by a digest. `fetch` copies an absent source
from a store (a folder, or a folder shared by link) into that place, and only if its digest is
the pinned one. What is fetched is data: nothing in it is ever run.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from .sources import SKIP, tree_digest
from .store import LoadedRecord, load_record

AGENT = {"User-Agent": "boxgraph-fetch/1.0"}
ARCHIVES = (".zip",)


class LocalStore:
    """A folder of sources, searched through its subfolders."""

    def __init__(self, path: Path | str):
        self.path = Path(path)

    def entries(self) -> list[tuple[str, Path]]:
        return sorted((p.name, p) for p in self.path.rglob("*") if p.is_file() and not p.name.startswith("."))

    def get(self, handle: Path, dest: Path) -> None:
        shutil.copyfile(handle, dest)


class LinkedFolder:
    """A folder shared by link on a file-sharing service, listed and read without signing in."""

    LIST = "https://drive.google.com/embeddedfolderview?id={id}"
    FILE = "https://drive.usercontent.google.com/download?id={id}&export=download&confirm=t"

    def __init__(self, link: str):
        m = re.search(r"(?:folders/|id=)([A-Za-z0-9_-]{20,})", link) or re.fullmatch(r"([A-Za-z0-9_-]{20,})", link)
        if not m:
            raise ValueError(f"{link!r} is not the link of a shared folder")
        self.id = m.group(1)
        self._entries: list[tuple[str, str]] | None = None

    def _list(self, folder: str, depth: int = 0) -> list[tuple[str, str]]:
        html = _get(self.LIST.format(id=folder)).decode("utf-8", "replace")
        out = []
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>.*?flip-entry-title">([^<]+)<', html, re.S):
            url, title = m.groups()
            i = re.search(r"(?:id=|/d/|folders/)([A-Za-z0-9_-]{20,})", url)
            if not i:
                continue
            if "folders/" in url:
                if depth < 4:
                    out += self._list(i.group(1), depth + 1)
            else:
                out.append((title.strip().replace("&amp;", "&").replace("&#39;", "'"), i.group(1)))
        return out

    def entries(self) -> list[tuple[str, str]]:
        if self._entries is None:
            self._entries = sorted(self._list(self.id))
        return self._entries

    def get(self, handle: str, dest: Path) -> None:
        _download(self.FILE.format(id=handle), dest)


def open_store(where: str):
    return LinkedFolder(where) if re.match(r"https?://", where) else LocalStore(where)


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=600) as r:
        return r.read()


def _download(url: str, dest: Path) -> None:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=1800) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)


def _file_digest(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return "sha256:" + h.hexdigest()


def _unpack(archive: Path, into: Path) -> None:
    """Extract a zip, leaving out every entry that would land outside `into` and every link."""
    base = into.resolve()
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            target = (into / info.filename).resolve()
            if info.is_dir() or not target.is_relative_to(base) or (info.external_attr >> 16) & 0o170000 == 0o120000:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)


def _pinned_tree(folder: Path, digest: str) -> Path | None:
    """The folder, or the folder inside it, whose contents have the pinned digest."""
    seen = [folder, *sorted(p for p in folder.rglob("*") if p.is_dir() and not set(p.relative_to(folder).parts) & SKIP)]
    for d in seen[:400]:
        if tree_digest(d) == digest:
            return d
    for f in sorted(p for p in folder.rglob("*") if p.is_file())[:400]:  # data kept as one file
        if tree_digest(f) == digest:
            return f
    return None


def _dest(lr: LoadedRecord, root: Path | None) -> Path | None:
    f = lr.record.source.file
    if not f:
        return None
    p = Path(f)
    if p.is_absolute():
        return p
    if root is not None:
        return Path(root) / p
    beside = lr.path.parent.parent / p  # where a build looks: beside the records, then the folder it runs in
    return beside if beside.exists() else Path.cwd() / p


def fetch(records: Path, store, root: Path | None = None, only: set[str] | None = None, urls: bool = False) -> list[dict]:
    """Bring every absent source of the records into place from the store. One row per record that names
    a file: present, fetched, mismatch (a file of that name was found and is not the pinned one: nothing
    is put in place), not found, not pinned (the record holds no digest to check a copy against), or
    failed. With `store` None nothing is fetched: the rows say what is absent."""
    rows = []
    listing = None
    for d in sorted(p for p in Path(records).iterdir() if (p / "source.yaml").exists()):
        if only is not None and d.name not in only:
            continue
        lr = load_record(d)
        dest = _dest(lr, root)
        if dest is None:
            continue
        row = {"record": lr.id, "file": lr.record.source.file, "status": "present", "detail": None}
        rows.append(row)
        pin = lr.source_pin()
        if dest.exists():
            if pin and pin[0] == "file" and dest.is_file() and _file_digest(dest) != pin[1]:
                row.update(status="mismatch", detail="the file in place is not the pinned one")
            continue
        if pin is None:
            row.update(status="not pinned", detail="the record holds no digest of its source")
            continue
        row["status"] = "absent"
        if store is None:
            continue
        try:
            if listing is None:
                listing = store.entries()
            row.update(_bring(lr, pin, dest, store, listing, urls))
        except (OSError, ValueError, zipfile.BadZipFile) as e:
            row.update(status="failed", detail=str(e)[:200])
    return rows


def _bring(lr: LoadedRecord, pin: tuple[str, str], dest: Path, store, listing: list, urls: bool) -> dict:
    kind, digest = pin
    names = {dest.name}
    if kind == "tree":
        names |= {dest.name + ext for ext in ARCHIVES} | {lr.id + ext for ext in ARCHIVES}
    found = [(n, h) for n, h in listing if n in names]
    if kind == "tree" and not found:  # an archive named otherwise: any archive may hold the tree
        found = [(n, h) for n, h in listing if n.lower().endswith(ARCHIVES)]
    sources = [("store", n, h) for n, h in found]
    url = lr.record.source.url
    if urls and kind == "tree" and url and re.match(r"https://\S+\.[A-Za-z0-9]{2,5}$", url):
        sources.append(("url", url.rsplit("/", 1)[-1], url))
    if not sources:
        return {"status": "not found", "detail": f"nothing named {' or '.join(sorted(names))} in the store"}
    wrong = 0
    for how, name, handle in sources:
        with tempfile.TemporaryDirectory(prefix="boxgraph-fetch-") as tmp:
            got = Path(tmp) / "download"
            if how == "store":
                store.get(handle, got)
            else:
                _download(handle, got)
            if kind == "file":
                if _file_digest(got) != digest:
                    wrong += 1
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(got, dest)
                return {"status": "fetched", "detail": f"{name}, digest checked"}
            if tree_digest(got) == digest:
                hit = got
            elif zipfile.is_zipfile(got):
                out = Path(tmp) / "tree"
                _unpack(got, out)
                hit = _pinned_tree(out, digest)
            else:
                hit = None
            if hit is None:
                wrong += 1
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(hit, dest)
            return {"status": "fetched", "detail": f"{name}, digest checked"}
    named = any(n in names for _, n, _ in sources)
    if kind == "tree" and not named:
        return {"status": "not found", "detail": f"no archive of the store holds the pinned contents ({wrong} tried)"}
    return {"status": "mismatch", "detail": f"{wrong} file(s) of that name, none with the pinned digest {digest[:19]}...; nothing put in place"}


def reading_queue(records: Path, root: Path | None = None, only: set[str] | None = None) -> list[dict]:
    """Every figure reading asked for (the records' reading_requests.yaml), with its state: done (a reading
    of that id exists), ready (the source's pages are there and are the pinned ones), or waiting for its source."""
    out = []
    for d in sorted(p for p in Path(records).iterdir() if (p / "source.yaml").exists()):
        if only is not None and d.name not in only:
            continue
        lr = load_record(d)
        if not lr.record.reading_requests:
            continue
        have = {f.id for f in lr.record.figures}
        dest = _dest(lr, root)
        here = dest is not None and dest.exists() and lr.source_differs() is None
        for rq in sorted(lr.record.reading_requests, key=lambda r: r.id):
            state = "done" if rq.id in have else ("ready" if here else "waiting for its source")
            out.append({"record": lr.id, **rq.model_dump(mode="json"), "state": state})
    return out
