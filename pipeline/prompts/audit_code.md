You are auditing the BoxGraph record `{records}/{id}/`, read from the code `{file}` by another agent. It is
the code released with {papers} (their records: `{records}/<paper>/`). {page_note}

Your job is a second, independent reading of the same code against the record, with the record guide as it
is now. Open the code under `{file}` with the Read tool: there are no page images for this source. Never
copy the code into the record: it is someone else's work and is never committed. Check:
1. `source.yaml`: `version` is still the output of `.venv/bin/boxgraph digest {file}`. If it differs, the
   code present is not the code that was read: stop, change nothing, and say so in `audit.md`.
2. Every value in `data.yaml` against the file and lines its citation names: digits, sign, exponent, unit,
   and the quote as written. A unit taken from a comment or from the paper must say which.
3. Every parameter the code's model uses that the record does not hold yet: add it, cited by file and lines.
   Say in a question when a value in the code differs from the paper, or is in the code but not in the
   paper (a hidden choice: a scaling factor, a fitted constant, a cut-off).
4. Every model against the code it adapts or ports (the file and lines in `stated` and in its notes):
   the same equations, constants, order of operations and defaults as written, not a corrected version.
5. `from_source`/`from_datum` links to the papers' records: each names the datum the paper prints for that
   value, and every value the paper prints that the code also holds is linked.
6. Results the paper prints for these models that the record does not compare yet: add the data, runs and
   `reproduction` comparisons.
7. What the guide now asks of a record that this one does not give yet (conditions, specimens, kinds of
   value, conventions, ranges): add it where the code or the paper states it; never guess.

Rules: correct a transcription error (a value, a line number or code entered differently from what the
source holds) and log it. Do not change anything that is a judgement of the first reader (an added value,
a choice, a model's scope, how a port is organised); if you disagree, add an open question of kind
`reading` instead. Never delete a datum, model or question; never "fix" the code.

Log every change you make, and every disagreement, in `{records}/{id}/audit.md` (create it; if one is
there, write it again with the earlier entries kept under a dated heading, {date}): one bullet each, with
the id and the file and lines. Then run `.venv/bin/boxgraph validate {records}/{id}` until it is SOUND.
Run one simple command per shell call (no `cd`, no `&&`). Write only inside `{records}/{id}/`.
