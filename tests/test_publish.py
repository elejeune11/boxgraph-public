"""Publishing a build: the page with the Synthesis it was built from, and never a partial build."""

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

FX = Path(__file__).parent / "fixtures"


def cli(*args):
    return subprocess.run([sys.executable, "-m", "boxgraph", *args], capture_output=True, text=True)


def built(tmp_path, *extra):
    root = tmp_path / "records"
    for n in ("toy", "toy2"):
        shutil.copytree(FX / n, root / n)
    r = cli("build", str(root), "--out", str(tmp_path / "build"), *extra)
    assert r.returncode == 0, r.stdout + r.stderr
    return root, tmp_path / "build"


def test_publish_copies_the_page_with_the_synthesis_it_was_built_from(tmp_path):
    """`boxgraph publish BUILD SITE` copies the overview and, beside it, synthesis.json, report.md, flat tables of findings and verdicts, and what the page was built from."""
    root, out = built(tmp_path)
    site = tmp_path / "site" / "c"
    r = cli("publish", str(out), str(site), "--records", str(root))
    assert r.returncode == 0, r.stdout + r.stderr
    assert (site / "index.html").read_text() == (out / "overview" / "index.html").read_text()
    assert json.loads((site / "synthesis.json").read_text()) == json.loads((out / "synthesis.json").read_text())
    assert (site / "report.md").read_text() == (out / "report.md").read_text()
    syn = json.loads((out / "synthesis.json").read_text())
    findings = list(csv.DictReader((site / "findings.tsv").open(), delimiter="\t"))
    assert len(findings) == len(syn["findings"]) and {"kind", "subject", "source", "page", "detail", "trace"} <= set(findings[0])
    verdicts = list(csv.DictReader((site / "verdicts.tsv").open(), delimiter="\t"))
    n = sum(len(p["verdicts"]) for p in syn["papers"].values()) + len(syn["validations"])
    assert len(verdicts) == n and {"record", "id", "kind", "purpose", "against", "verdict", "miss", "miss_size"} <= set(verdicts[0])
    info = json.loads((site / "built_from.json").read_text())
    assert set(info["records"]) == {"toy", "toy2"} and info["records"]["toy"] == syn["papers"]["toy"]["digest"]
    assert "commit" in info and "boxgraph" in info


def test_publish_names_the_commit_of_the_records(tmp_path):
    """The published folder names the git commit of the records it was built from, and says when they had uncommitted changes."""
    root, out = built(tmp_path)

    def git(*a):
        return subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a],
                              capture_output=True, text=True)

    git("init", "-q")
    git("add", ".")
    assert git("commit", "-q", "-m", "records").returncode == 0
    head = git("rev-parse", "HEAD").stdout.strip()
    site = tmp_path / "site"
    assert cli("publish", str(out), str(site), "--records", str(root)).returncode == 0
    info = json.loads((site / "built_from.json").read_text())
    assert info["commit"] == head and info["uncommitted_changes"] is False
    (root / "toy" / "questions.yaml").write_text((root / "toy" / "questions.yaml").read_text() + "\n")
    assert cli("publish", str(out), str(site), "--records", str(root)).returncode == 0
    assert json.loads((site / "built_from.json").read_text())["uncommitted_changes"] is True


def test_publish_refuses_a_partial_build(tmp_path):
    """A build that skipped anything is not copied to a site: `boxgraph publish` exits 1, says why, and writes nothing."""
    root, out = built(tmp_path)
    (root / "toy" / "models" / "coarse" / "model.py").write_text("import time\n\n\ndef run(i, s):\n    time.sleep(6)\n    return {'t': 5.0}\n")
    assert cli("build", str(root), "--out", str(out), "--budget", "0.03").returncode == 0
    site = tmp_path / "site"
    r = cli("publish", str(out), str(site), "--records", str(root))
    assert r.returncode == 1 and "partial" in r.stdout.lower() and "toy/run_coarse" in r.stdout
    assert not site.exists()


def test_publish_replaces_the_images_of_an_earlier_page(tmp_path):
    """Publishing again removes case-study images the new page no longer has."""
    root, out = built(tmp_path)
    site = tmp_path / "site"
    (site / "img").mkdir(parents=True)
    (site / "img" / "old.png").write_bytes(b"x")
    assert cli("publish", str(out), str(site), "--records", str(root)).returncode == 0
    assert not (site / "img" / "old.png").exists()
