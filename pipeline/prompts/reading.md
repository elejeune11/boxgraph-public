Read one figure of `{file}` for the BoxGraph record `{records}/{id}/`: the reading request `{request}`.

- Figure: {where}, PDF page {page}.
- What to read: {what}
- Region of the page, if the request gives one: {region}
- Why it was asked for: {why}

{second}

1. Render the page (`.venv/bin/boxgraph figure page {file} {page} --out {records}/{id}/figwork/p{page}.png`), find the
   panel, choose the crop, calibrate both axes from the tick labels, and read the figure as the guide's section
   "Reading figures" explains.
2. Add one reading with `id: {request}` to `{records}/{id}/figures.yaml`{second_field}, and check it with
   `.venv/bin/boxgraph figure check {records}/{id} {request} --out {records}/{id}/figwork/{request}.png`:
   the magenta marks must sit on the curve or points you meant.
3. {datum}
4. Add a bullet for it to `{records}/{id}/figures.md`: what was read, how it was calibrated, the misfit.

Change nothing else in the record: no existing reading, datum, question or model. Leave `reading_requests.yaml`
as it is; the reading's id answers the request. If the figure cannot be read (too blurred, curves that cannot be
told apart), write why in `figures.md` and stop without adding a reading.

Put scratch images under `{records}/{id}/figwork/`. Today is {date}.
Validate with `.venv/bin/boxgraph validate {records}/{id}` and stop only when it reports SOUND.
