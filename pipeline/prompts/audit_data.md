You are auditing the BoxGraph record `{records}/{id}/`, read from the data `{file}` by another agent. It is
the data released with {papers} (their records: `{records}/<paper>/`). {page_note}

Your job is a second, independent reading of the same data against the record, with the record guide as it
is now. There are no page images for this source: read the data itself, with Python (`.venv/bin/python`
with `boxgraph.sources.read_cells(path, sheet, "B2:B9")` for a spreadsheet, or the reader the record's own
models use for another format). Never copy the file, or any part of it, into the record: it is never
committed. Check:
1. `source.yaml`: `version` is still the output of `.venv/bin/boxgraph digest {file}`. If it differs, the
   data present are not the data that were read: stop, change nothing, and say so in `audit.md`.
2. Every datum of `data.yaml` against the sheet and cells (or the file and lines) its citation names: the
   values exactly as the source holds them, the index, the unit, the quantity, and which figure or table
   of the paper it is the source data for.
3. Spreads and sample sizes (SD, SEM, n) the source gives beside a series the record holds: recorded as
   the guide asks, with their kind.
4. Every series the paper plots or compares with a model that the source holds and the record does not:
   add it. Say in `source.yaml`'s notes what is still left out, and why.
5. `from_source`/`from_datum` links to the papers' records: each names the datum the paper prints or the
   reading of the figure it is the source data for.
6. What the guide now asks of a record that this one does not give yet (conditions, specimens, kinds of
   value, conventions): add it where the data or the paper states it; never guess.

Rules: correct a transcription error (a value, a cell range or a unit entered differently from what the
source holds) and log it. Do not change anything that is a judgement of the first reader (which series
to record, a model's scope); if you disagree, add an open question of kind `reading` instead. Never
delete a datum, model or question; never "fix" the data.

Log every change you make, and every disagreement, in `{records}/{id}/audit.md` (create it; if one is
there, write it again with the earlier entries kept under a dated heading, {date}): one bullet each, with
the id and the sheet and cells. Then run `.venv/bin/boxgraph validate {records}/{id}` until it is SOUND.
Run one simple command per shell call (no `cd`, no `&&`). Write only inside `{records}/{id}/`.
