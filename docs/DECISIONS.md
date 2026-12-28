# Implementation decisions

Choices the design documents leave open, made while building versions 0.1
to 0.9; later sections name the version they belong to.
Each can be revisited; the tests in `docs/TESTS.md` pin the current choice.

## Records

- **Storage.** Plain YAML and Python files in git, one directory per source.
  The build is a disposable function of the records (`build/`).
- **Ids** are local to a record; globally they are `<source-id>/<local-id>`.
- **Citations** use the PDF page number (1-based, as in `text/page-NNN.txt`),
  with the journal's printed page label recorded where visible.
- **Quotes** are checked against the page text, ignoring case, spacing and
  punctuation, mapping common OCR confusions, and accepting a fuzzy match of
  at least 0.8 for quotes of six or more characters. Paraphrase fails.
- **A table or curve** is one datum with an index condition. A run produces a
  curve by sweeping one input over the index of a printed table.
- **A curve port** (`curve: {quantity, unit}` on a model input or output)
  takes or gives a whole curve, as `{"x": [...], "y": [...]}` in the port's
  units, so a model can process a measured trace (average it, differentiate
  it, separate it into waves) instead of being run once per x value. A curve
  port given one number, or a one-number port given a curve, is an error in
  the validator and in the build. A curve output cannot be swept or
  repeated over seeds. Relations between models with curve ports are
  reported unverifiable: the atlas tests relations on sampled single values.
- **Readers** are named in `source.yaml` (principle 13). A second reading is a
  second record version; the audit job is a second reading of the same paper
  that may correct transcription errors and must log every change in
  `audit.md`.

## Printed values and verdicts

- Precision is half a unit in the last printed digit, including for integers
  with trailing zeros (`200` means 199.5–200.5).
- Powers of ten must be written with a caret (`1.3 x 10^-10`); superscripts
  are converted. A bare power of ten (`10^-5`) is an order of magnitude and
  gets no verdict.
- `≈`, `~`, "about", "of order", `<`, `>` mean no precision and no verdict.
- `v ± u` replaces the digit precision with the interval [v−u, v+u].
- A range `a to b` (or `a–b`) is the interval itself.
- Reproduced inside the interval; close when outside it by at most its own
  width; otherwise not reproduced (Figure 4).
- A value printed as a logarithm is compared in the printed scale.

## Models with randomness

- A model marked `stochastic` must take a `seed` setting. Each run repeats it
  with seeds seed, seed+1, ..., five times unless the run says `replicates`.
  The value is the mean; its sampling error is the standard error of the mean.
- The computed side of a verdict is the interval mean ± 2 standard errors,
  carried into the printed unit and scale by linearisation. Reproduced when it
  overlaps the printed interval; close when the gap is at most the printed
  width; otherwise not reproduced. Without sampling error this is exactly the
  Figure 4 rule.
- Refinements compare means.
- Cross-paper checks still run a model once; carrying replicates across
  papers is not done yet.

## Models and runs

- `model.py` defines `run(inputs, settings) -> dict`, computing in the
  model's declared port units; optional `symbolic()` returns sympy
  expressions in the same symbols and units.
- Model code runs in a separate `python -I` process with a timeout, and
  results are cached by the hash of (code, inputs, settings).
- Inputs are converted from a datum's unit and scale to the port's. A port
  accepts only the exact quantity it declares (principle 6).
- Conditions agree when every condition both values name has the same
  value (as printed, or equal after unit conversion). A condition named on
  one side only is noted. Disagreement blocks a comparison unless
  `conditions_ok` says why.
- **Refinement:** factors default to 1, 2, 4, 8. The series settles when the
  last two refinements differ by less than the tolerance (relative if
  written as a percentage). The paper's result belongs to the model only if
  the series settles *and* the value at the paper's setting is within the
  tolerance of the last refinement (principle 8). A first version checked
  only that the series settled; Chan 2008 showed why that is wrong: the
  soft-substrate flow settles near 47 nm/s, 38% below its value at the
  paper's 5 ms step.
- **Alternatives:** each alternative of each added input is run one at a time
  against the baseline, never in combination; only added inputs used by a
  run are varied.

## Figures

- **A figure reading is part of the record and is rebuilt.** `figures.yaml`
  records the page, crop (pixels at a stated dpi, 300 by default), plot box,
  axis calibrations as `[pixel, printed label]` marks, the curve's colour and
  a seed point on it, and the x positions to read (or markers). Every build
  renders the page region again and reads it, so a reading cannot drift from
  its calibration.
- **Calibration** fits value (or log10 value) against pixel by least squares.
  Two marks calibrate but cannot catch a mislabelled tick, so they warn; a
  misfit over 1.5 px is an error, because it means a label is on the wrong
  tick.
- **Ticks** are found as short perpendicular runs adjoining the axis line,
  measured outward, so detection works at any resolution. The labelled ticks
  are the largest evenly spaced set, first among the longest marks (log-axis
  minor ticks are shorter), else among all candidates (a curve touching the
  axis can look like the longest mark). The agent still says which candidate
  carries which printed label; the tool only proposes.
- **Curves** are read in one pixel column at the requested x. With a seed,
  the curve is followed column by column from the seed, choosing the run
  nearest the recent slope's prediction; where curves of one colour merge,
  the interval widens to the whole merged run and the reading is marked
  ambiguous.
- **Precision of a reading** is half the line's extent in that column, plus
  half a pixel, plus the slope times the offset between the requested x and
  the column centre, mapped through the axis. Markers: one pixel either side
  of the centroid.
- **Datums** point at a reading with `figure:` and are curves indexed by the
  x quantity, judged value by value like a table.
- **Error bars.** With `error_bars` set, thin lines are separated from the
  markers by a morphological opening whose size is the commonest thin-line
  width in the mask (measured, not fixed), and the vertical line through each
  marker's centre is followed out to its ends, bridging gaps of 2 px. Each end
  is read at the outer edge less half the line's width, ± (1 px + calibration
  misfit). The two ends are read separately, so unequal bars on a log axis are
  right. A bar not reaching outside its marker is reported as at most the
  marker. The datum's printed interval is the bar widened by the ends'
  precision, labelled with what the bar is (SEM, SD, 95% CI, range, unstated),
  which must be cited (or stated as not given).
- **Bar charts and histograms** (`mode: bars`) are read from the top edge of
  the run standing on the baseline in each column; touching bins split where
  the edge steps by more than 1.5 px; a line drawn over a bar (up to 8 px
  wide) does not split it. Error bars on bars: the upper end is read; the
  lower end is read where it is drawn over the bar, otherwise taken as the
  mirror of the upper, and the reading says so.
- **Every plot of data is read**, measurements included, whether or not a
  model in the record predicts them yet (05-building.md).
- **Overlays.** Every build draws each reading over its figure
  (`build/figures/<id>/<reading>.png`), and the report shows them beside the
  paper's verdicts. Candidate overlays keep crop coordinates, with margins
  only on the right and bottom, and never paint over the figure's own ink.

- **Reading code kept with the record (superseding the shared digitizer as
  the default).** First chosen: the shared digitizer driven by agents, on
  synthetic figures (`experiments/digitizer_ab/`). Then tested on 8 real
  panels whose true values are the equations they plot
  (`experiments/digitizer_real/`): agents writing their own code had a mean
  error of 0.25% of the axis and 98% coverage; the shared digitizer 0.60% and
  97% at 300 dpi, 0.46% and 92% at 1200 dpi. So a figure reading is now
  usually `mode: code`: `read(image, at)` in the record's `figures/` folder, run by
  every build in the isolated runner on the rendered crop (cached by code and
  image), returning values, 95% intervals and pixel positions; the build
  draws crosses at those positions for checking. The declarative modes stay.
- **Agents' shell commands.** Agents run one simple command per Bash call;
  a chained command (`cd ...; ...`) is refused by the permission rules, and
  in the first real-figure run that made 14 of 16 free-code agents give up
  and read by eye. The guide and the experiment prompts say so.
- **Tilt.** Every reading measures the figure's tilt from its longest straight
  line and straightens it when the tilt is 0.1° or more; marks and seeds are
  positions in the straightened crop. Ink is whatever is darker than halfway
  between paper and the darkest ink; coloured lines match within a colour
  distance of 100.

## ModelAtlas

- A mapping gives each of b's inputs as an expression in a's inputs, with
  numbers in each model's own port units; outputs are converted
  automatically.
- **same as:** verified by symbolic identity when both models give
  `symbolic()`, otherwise by agreement at 40 deterministic samples of the
  regime (log-uniform where the range spans a decade or more), within the
  relation's tolerance (default 1e-6). All points agree: verified. Some:
  ambiguous. None, but by a constant factor or offset: not verified, with
  what holds instead. None otherwise: refuted.
- **reduces to:** the limit is approached in four decades; verified when the
  last difference is within tolerance.
- **derived from:** steps written as `subs: x = e`, `limit: x -> v`,
  `series: x -> v, n` or `simplify` are applied to a's symbolic form; other
  steps make the relation unverifiable, with the paper's words as evidence.
- **scales as:** log-slopes compared in the variables both models share
  through the mapping.
- **approximated by:** the maximum relative error over the regime is
  measured; verified if within the stated tolerance.
- **Too plain:** a symbolic form with at most two operations is flagged and
  never joins a family.

## Synthesis

- **Cross-paper checks** run each model of a verified, non-trivial same-as
  pair on the other paper's run inputs. Inputs the mapping leaves free are
  taken from the first paper's own run and labelled as added. Every quantity
  correspondence used is listed. Runs that sweep a curve are not yet carried
  across.
- **Family conflict** is reported only when a cross-paper check is not
  reproduced while the paper's own check of the same value is reproduced or
  close, so a single misprint is not counted twice.
- **Cited values** are checked whenever the citing datum names
  `from_source` and `from_datum` and both records are sound. `from_source`
  may be a record id or a reference id whose reference names the record.
  When the cited paper is read after the citing one, its relation job names
  the matching value in the citing record's `cited.yaml`
  (`{datum, from_datum, evidence}`). That adds a link and leaves `data.yaml`
  as it was printed; a link may not contradict a `from_datum` already there.
- **Findings** are: not reproduced, belongs to the numerics, depends on an
  added input, refuted stated relation, family conflict, cited value.
- **Implications** are everything downstream of a finding's subject in the
  graph of inputs, runs, outputs, comparisons and cited values.
- **References** are ranked by how many open questions mention them.
- **Recomputed, not re-run.** Every verdict, relation status and family is
  derived again at each build, and none is stored in a record. What would
  cost time is running models and reading figures, so those results are
  cached by content: the hash of the code and of its exact inputs (and, for
  a figure, of the page image). A cache can always be deleted, and the build
  then gives the same Synthesis, only more slowly. Each record is evaluated
  once per build, and its evaluation is reused for cross-paper checks.
  Relation tests and symbolic forms use the same cache. A rebuild of
  unchanged records starts no model, test or figure reading. With 3 papers,
  that brought a warm rebuild from 20 minutes to 1.
- **The written review** is generated sentence by sentence from the
  Synthesis. The tracer refuses a sentence with no trace, a trace to an
  unknown id, or a number not found in what it traces to.
- **The explorer** (`build/explorer.html`) shows the same Synthesis as a
  knowledge graph and a dashboard. It is one file with no external script:
  the graph is drawn in SVG by the page's own layout, figure overlays are
  embedded scaled to 720 px wide, and the data is the Synthesis's JSON form.
  The own comparisons of a paper appear as edges from the paper to the
  printed datum, since the Synthesis does not name the model behind a
  comparison; a cross-paper check is an edge from the model.

## Agents

- One reader per paper, run in parallel; one auditor per paper after its
  reader; one figure job per paper after its audit; one relation job per
  pair of papers that show a sign of a relation (below), after both papers'
  own jobs. (Until version 0.4, one relation job covered every paper.)
- A pair is related when one paper cites the other (a reference linked to
  the record, or naming its first author and year), a model says it is
  described from the other, two models have the same shape (an output of the
  same dimension and at least two dimensional inputs in common), or the
  corpus list asks for it. On the first corpus these signs find exactly the
  three pairs the single relation job linked. Pairs are found after reading,
  from the records, so a paper added later is related to those already read.
- Jobs that passed are listed in the corpus's ledger,
  `corpora/<name>/completed.yaml`, committed with the records; a run skips them. The SQLite state is per machine and per run,
  and is not what says a paper is done.
- Jobs that edit one record hold a lock on it: two relation jobs that share a
  record run one after the other.
- Gates validate with the build's model cache, so a retry or a gate after a
  small change does not rerun every simulation. Cache files are written
  whole (a temporary file, then a rename), since jobs share the cache.
- A relation job's gate validates its two records with their models run
  (from the shared cache), then tests the pair's relations
  (`boxgraph relations`); the full build follows the run.
- Agents run non-interactively, with an explicit allow list:
  read anything; write only inside their record; run the validator, Python
  and read-only shell commands. `Agent`, `WebFetch` and `WebSearch` are
  denied.
- An agent's job passes only when its gate passes: `boxgraph validate` says
  sound, and for an audit, `audit.md` was written. A record left unchanged is
  still sound, so soundness alone cannot show that an audit did its work.
  Failures resume the same session with the gate's output, plus any writes
  the permission rules refused.
- Every write rule is given twice: project-relative (`Edit(records/x/**)`)
  and absolute (`Edit(//abs/path/records/x/**)`). Agents address files both
  ways, and a rule only matches the form it is written in.
- A relation job may edit relations, questions, quantities and models of its
  two records, never data: it can add a helper model when a paper states a
  relation through an equation the reader did not model.
- Child agents get their own `--session-id` and an environment without the
  parent session's variables; otherwise they share the parent's identity.

## Hardening after review (v0.6)

- **Curves are compared at the same x values.** A computed and a printed
  table are compared point by point only if they are indexed by the same
  quantity at the same x values, after unit conversion; otherwise the
  comparison is an error of the record, never a verdict by list position.
- **A power of ten printed once** after two numbers applies to both:
  `4.7 ± 0.3 × 10^-5`, `(4.7 ± 0.3) × 10^-5`, `2–3 × 10^-5`.
- **Scales-as must compare something.** Slopes are taken wherever the
  variable is not zero (a regime may start at zero); a relation where no
  slope can be compared is unverifiable, not verified.
- **A symbolic form is a second copy of a model** and is trusted only where
  it gives what `run()` gives at the regime's samples (or ordinary positive
  values when there is no regime). Symbols are positive, so a regime reaching
  zero or below is tested numerically.
- **Cache keys cover everything code can load:** the file, the shared
  helpers beside it (names starting with `_`), the rest of a model's folder,
  and the models it is `built_from`, recursively.
- **Order never matters:** inputs that disagree on a condition give a mixed
  condition (`300 K | 310 K`, sorted) with a warning; alternatives, verdict
  changes, cited values and a cross-paper check's own run are sorted.
- **Sign conventions:** a cited-value link may say `negated: true` when the
  two papers print the value with opposite signs by their own conventions.
  The check applies it and shows it.
- **Mistakes in a record never crash a build:** a refinement of an unknown
  output, a tolerance that is not `1%` or a number, a run with no value, a
  model that prints, a relation whose test cannot be carried out, and bar
  readings without their kind are reported on the record or relation.
- **Unattended runs (pipeline):**
  - A job waits for its dependencies to *pass*; a dependency outside the
    run counts only if the ledger or this machine's state says it passed.
    Otherwise the job is blocked and never started.
  - A parked job stays parked on later runs (its cost kept) until
    `--reset JOB`. `--rerun` resets the chosen jobs as well as ignoring the
    ledger.
  - A job's budget covers all its attempts: each retry is given what is left.
  - Agents run in their own process group; a timeout, an interrupt or a
    SIGTERM kills the agent and everything it started. The job stays
    `running`, so the next run resumes its session.
  - One run at a time per state folder (`run.lock`). The ledger is written
    as each job passes, and always whole (written then swapped in).
  - Each job lists the paths it may change. After every attempt the project
    is scanned (ignored and build folders excepted); a file changed outside
    the job's paths, or page content (an image, PDF or text dump) written
    into a record outside its ignored folders, fails the attempt and is
    named to the agent. This holds whatever tool wrote it, Python included.
    Agents keep Python (to test their models) and lose `sed` (its `w`
    command writes files). Not covered: network access and `git`, which
    agents are not given but could reach through Python; a commit by an
    agent is still stopped by CI's copyright test.
  - The copyright test looks at what a commit would take, not only at what is committed: tracked
    files and new files git does not ignore. A file seen only once tracked passed on the machine
    that made it and failed first in CI.
  - A log the gate requires (`audit.md`, `figures.md`) must be written by
    this job, not left by an earlier one. A record whose id does not match
    its folder, or that holds no data and no models, is not sound.
  - A relation job's gate validates both records with their models run
    (from the shared cache), since the job may touch models.
  - An agent that exits without a result is recorded with its error output,
    and retried after a pause (an API outage, an expired login).
  - When a paper's PDF or page range changes, its finished jobs and the
    relation jobs it is part of leave the ledger and run again. A PDF that
    cannot be ingested stops only its own paper.
  - `--papers` limits every stage, ingest included: a run for two papers extracts the pages of
    those two, however many others are waiting, and never clears another paper's finished jobs
    because its file changed.
  - The run ends with a summary of what was spent and what needs a person,
    and exits 0 only if every job passed and the build succeeded.

## Code and data as sources (v0.6)

- **A record of its own.** Released code is a source of kind `software`, and
  released data (e.g. a journal's source-data spreadsheet) one of kind
  `dataset`, each with its own record. The files live under the ignored
  `corpus/` (`corpus/<name>/code/<id>/`, `corpus/<name>/data/<id>.xlsx`) and are never
  committed, whatever their licence; the record pins them by a digest of
  their contents (`version: sha256:...`, see `boxgraph/sources.py`), names
  their `licence` ('none stated' if none) and `url`, and is unsound when the
  files no longer match it.
- **Citations of code and data.** A value written in code is cited by `file`
  and `lines`, with a short quote that must be on those lines; a value in a
  spreadsheet by `sheet` and `cells`, and must equal the cells at its printed
  precision. Without the files (CI, a fresh clone) these are checked for
  structure only, with a warning.
- **Running the code.** A model with `software: true` runs the source's own
  code, found through `$BOXGRAPH_SOURCE` (the code's folder); its outputs have
  the origin *run*, and the code's digest is part of every cache key. Code
  that cannot be run here (MATLAB without Octave) may be ported to Python by
  the reader: the port is our code, its outputs are *predicted*, and the
  record says what it was ported from.
- **The links to papers** use what exists: a value in the code or data that
  a paper prints is a cited value (`from_source` the paper, `from_datum` its
  datum), checked as any other; the code's model and the paper's are related
  by the relation job (`same_as` if the code implements the paper's model).
  A table cited from another source (a figure reading against the source
  data) is compared at each shared x value, the source's value judged against
  the citing datum's own precision, which measures how well a figure was read.
- **Sandbox.** Record code runs in a fresh interpreter (`python -I`) and, where
  the system allows it (Linux user and network namespaces), with no network.
  Copies of released code or data (`.m`, `.mat`, spreadsheets) written into a
  record fail the attempt and are refused by the copyright test.

- **Code and data are audited against the source itself.** A record of kind `software` or `dataset`
  gets an audit job after its reading job, like a paper's: a second reading with the guide as it is
  now, gated by the validator and by an `audit.md` the job wrote itself. It has no page images; it
  opens the code, or reads the data's cells, where the record's `file` points, and first checks that
  the digest is still the record's `version` (`audit_code.md`, `audit_data.md`). The job exists only
  while the source is present under `corpus/`: without it there is nothing to read again. It is not
  owed: an entry of code or data is finished once read, as before, so a ledger written before this
  job existed still says what it said, and a fresh clone without the files still passes the corpus
  check. It runs with the `audit` stage, so a run of the default stages on a corpus whose code or
  data was never audited makes these jobs; `--papers` and `--jobs` choose among them.

## Verdicts (v0.6)

- **Close needs the same sign and order of magnitude.** Figure 4's band (outside
  the printed range by no more than its width again) let a one-digit print call
  a millionfold difference close: Andreu's code ksub, 1e-3, against a printed
  "1" whose band reaches −0.5 to 2.5. Now, when the printed range excludes zero,
  a close result must also have the printed value's sign and be within a factor
  of ten of it (02-boxgraph, amended). For precise values nothing changes.
- **Which pairs are related.** A relation job runs for a pair when one record
  cites the other, a model is described from the other, one is the other's
  released code or data, or the corpus list asks for it. Two models of the same shape alone (a rate from a force and a rate)
  is a weak sign that grows with the corpus; such pairs are printed for a
  person, not related (with five papers, three of Andreu's ten relation jobs
  were of this kind and found nothing).

## The overview (v0.7)

- **A page for showing the Synthesis to others** (`boxgraph/overview.py`, written by
  `boxgraph build` to `build/overview/index.html`). The report holds everything; the
  overview is for a first reading. It leads with a graph of the sources, then the case
  studies, then a view per source (`#source-<id>`, `#case-<id>`).
- **The graph is of sources, not of models.** One mark per source (circle: paper, square:
  released code, diamond: source data), placed by year from left to right (one column
  per year, not to scale), joined by what was tested between them: relations between
  their models (solid, counted by status), values one takes from the other and checked
  (dashed, counted as agree / differ), one model run on the other's inputs (dotted).
  A relation inside one source is not drawn. Selecting a source shows its models around
  it, with a line to each source a model is related to.
- **A second view, everything at once** (the default): every source and every model,
  each model joined to its source, every tested relation drawn between its two models
  (coloured by status), and the cited values and cross-paper runs between sources. It is
  dense on purpose: it shows how much was tested. Its layout is computed by the build
  (Fruchterman-Reingold, 400 steps from a fixed start, with a pull to the centre, then
  scaled to the canvas). Families are no longer highlighted under the graph; the case
  study on the Bell rate law shows one.
- **The layout is computed by the build, deterministically**: x is fixed by year; y
  comes from 400 steps of a fixed force model (sources repel, linked sources attract,
  a weak pull to the middle) from a golden-ratio start, then no overlap within a column.
  The same Synthesis gives the same picture in any order.
- **Case studies: the words are a person's, the numbers the build's.** The text lives
  in the corpus's `overview.yaml` (field content, outside `boxgraph/`); each step names what
  it shows (`comparison: src/id`, `relation: src/id`, `cited: src/datum`,
  `cross_check: src/relation`, `validation: src/id`, `figure: src/id`,
  `refinement: src/id`, `family: src/model`, `question: src/id`), and the build fills
  in the values. A
  step naming something the build does not have stops the overview with its name.
- **Small:** one HTML file with its data embedded (under 1 MB for sixteen sources, about
  2 MB for the 29 of the cardiovascular corpus);
  only a case study's figures are copied beside it (`img/`).

## Models against other papers' measurements (v0.8)

- **Why:** an experimental paper (no equations) has measurements and nothing to relate; the paper
  written to explain them has a model. Neither a relation between models nor a cited value covers
  "this model predicts those measurements", so it was never checked (Craig 2015 against Gardel 2008).
- **Where it is written:** `validations.yaml` in the modelling record. Each entry names a model, its
  inputs (here, or `<record>/<datum>` in the other record), an optional sweep over a table of the other
  record, the output, the measurement (`against: <record>/<datum>`), and its `basis`. Nothing of the
  other record is copied: its values, figure readings included, are read from its build.
- **Quantities are matched only where named:** each record names its quantities independently, so every
  quantity of the other record a validation uses is mapped to one of this record (`quantities`); two
  quantities that only share a dimension are not matched. Without the mapping the validation cannot be
  checked, and says so.
- **The verdict** is the ordinary one, at the measurement's precision, value by value for a curve. It is
  reported in the Synthesis (`validations`), the report's section across papers, and the overview (a
  link of its own kind). A validation that disagrees is a result, not a finding: models are validated
  against data, and disagreeing data is what a validation is for.
- **The pipeline** runs one `validate:a+b` job per related pair, after its relation job. It may write
  only the two records' `validations.yaml`, `added.yaml` and `questions.yaml`; its gate is both records
  sound with their models run and `boxgraph validations records --only a,b` checking every entry.
- **A model fitted to the measurement is not a test of it:** such an entry has `purpose: fit_quality`
  and is reported as a fit. Craig 2015 chose its parameters by agreement with Gardel 2008's cells, and
  prints neither its per-condition parameters nor the per-cell scales of its outputs, so its record
  holds no validation against Gardel, and an open question says why (q_gardel2008_not_a_test).
- **Approximate ranges** ('0 to ~30', '~5 to 50') are read as printed, with no precision, like '~5'.

## Several corpora (v0.9)

- **A field is a corpus of its own.** A second field (0D and 1D models of the
  cardiovascular system) would otherwise share one Synthesis and one overview
  with the first, and the two have no relation between them to test. Each
  review should read as one whole, so each corpus is reviewed on its own.
- **Where a corpus lives.** The default corpus keeps its original paths
  (`pipeline/papers.yaml`, `pipeline/completed.yaml`, `overview/content.yaml`,
  `records/`), so nothing committed moved. A named corpus keeps the same files
  in `corpora/<name>/` (`papers.yaml`, `completed.yaml`, `overview.yaml`,
  `records/`), its sources in `corpus/<name>/`, its build in `build/<name>/`,
  its run state in `pipeline_state/<name>/`, and its page in `site/<name>/`.
  `pipeline.corpus.layout` is the one place these are named. The default
  corpus later moved to `corpora/motor_clutch/`; see "One layout for every
  corpus (v0.9)" below.
- **What is shared.** The code, the prompts and the model cache
  (`build/cache/`, keyed by a model's code and inputs, so sharing it is safe).
  `boxgraph/` is unchanged: it builds whatever records folder it is given.
- **Agents are told the folder.** Job prompts name the corpus's records folder
  in every path and command; the reader guide says its `records/<id>/` means
  that folder. Write permissions, gates, and the scan for stray writes and page
  content all use it, and git ignores a named corpus's page text, page images
  and figure work as it does the default's.
- **No relations across corpora.** Pairs are found only among one corpus's
  records. If two fields ever need linking, that is a decision for then.


## Time limits (v0.9)

- **A model run may take two hours.** The limit only stops a model that hangs;
  1D network models and long stochastic runs can take most of an hour. Figure
  reading code keeps fifteen minutes. A gate may take six hours (it can run
  several long models) and an agent job eight. On a machine that stops
  commands after two hours, a single model run near that length is better
  built on a machine without that limit.

## An agent that stops on an error (v0.10)

- **A job whose agent ends on an error never passes**, even if the gate
  does: records left untouched still validate, so the gate alone cannot
  tell a finished job from one that never started. An agent that stops on
  a usage limit is parked at once with the agent's message (trying again
  before the limit resets would only fail again); any other error is
  retried with a request to continue where the agent stopped.

## Saved figure readings (v0.10)

- **A build that reads a figure saves the numbers it read** beside the
  record, in `readings.json` (`boxgraph build --save-readings`; `make build`
  and the pipeline's builds pass it). The papers are never published, so
  without these numbers a public copy of a corpus could not build any value
  read from a figure.
- **They are a product of the build, not part of the record.** They are not
  authored or edited, and they are not in the record's digest. Each figure's
  entry carries a fingerprint of its recipe (the reading as recorded, and its
  code); a reading whose recipe has changed since it was saved is stale and
  is not used.
- **With the paper, the figure is read again and checked** against the
  saved numbers; any difference is reported as a warning, and the page, not
  the saved file, is used.
- **Without the paper, the saved numbers are used**, marked as such.
- **With neither, only that figure is left out**: its values, and the runs
  and comparisons that need them, are reported as left out, and the rest of
  the record is still sound and judged. A missing paper is no longer an
  error of the record.

- **A reading is saved when its job passes, not only when a build follows.** A build with
  `--save-readings` writes every reading it made from a page, a second reading (`second_of`) like any
  other. But a run of the figure stages alone (`--stages reading`, or `digitize` without `build`) ends
  with no build, and `boxgraph build` saves nothing unless asked: readings made that way were on no
  disk but the cache's, and a later build without the paper left them out. So when a digitize or
  reading job passes, the pipeline reads that record's figures from their pages and writes
  `readings.json` (`engine.read_and_save`): the figures only, none of the record's models. What it
  writes is what a build would.

## Rounded inputs in verdicts (v0.9)

- **Why.** In the cardiovascular corpus most results that missed were off by
  under 1-3%: the papers computed with unrounded inputs and printed them
  rounded. Judging a result only by its own printed digits called these not
  reproduced.
- **The rule** (design 02, Verdicts). A miss within 10% of the printed value
  is judged again with the range the printed inputs' rounding allows: each
  input at either end of its printed range, one at a time, the changes added
  up (exact for a linear model, a fair bound otherwise). At most eight
  inputs, the most coarsely printed first; added inputs and other runs'
  outputs are not varied; models with randomness keep their own interval.
  The comparison records the inputs varied and the range.
- **Cost.** Two extra runs per varied input, cached; only for misses within
  10%. Alternatives of added inputs reuse the baseline's range, so they run
  nothing more.
- **The 10% limit** keeps the cost bounded; a coarsely printed input (one
  significant figure) could in principle explain a larger miss, and such a
  result is reported as not reproduced, with rounding "not tried".

## Corrected variants of misprinted equations (v0.9)

- **Why.** In Korakianitis and Shi (2006) three printed equations are evident
  misprints (an activation that gives negative elastance, unlike the paper's
  own Fig. 2; a reverse flow without its sign; a flow driven by the wrong
  pressure). The model as printed missed 116 of 122 results, which says
  little about the model the authors ran.
- **The rule** (design 02). The printed model stays, with its verdicts as the
  paper's. A variant model (`variant_of`, `corrections`: equation, change,
  evidence) is run on the same results. Evidence is the paper's own figure,
  text or released code, or a sign or dimension argument. Numbers are never
  corrected this way.
- **Reporting.** A variant's comparisons are tallied as "reproduction,
  corrected" and never count toward the paper's own tally. They make no
  finding of their own; a printed result the variant reproduces keeps its
  not-reproduced finding, which names the correction that reproduces it.

## The overview (v0.9)

- **Corrections are shown.** A source with a corrected variant of a misprinted
  model gets a Corrections section: each variant, the equations it changes,
  the change, the evidence, and the tally of its comparisons. The Models table
  says which model a variant corrects. The paper's own tally counts only the
  model as printed.
- **Purposes are explained.** Each purpose of a comparison has a line of
  explanation, and "reproduction, corrected" (and the other purposes computed
  with a variant) says it was computed with a corrected variant: what the
  stated correction explains.
- **Labels are told apart.** Sources that share an author-year label get a
  letter (Shi 2013a, Shi 2013b), so every mark and heading names one source.
- **Values read from a figure** are shown as values, and the figure is named
  once rather than with every value.
- **The page's title** comes from the overview text (`title:`) when it gives
  one; otherwise from the build's `--title`.
- **One page per corpus.** Each corpus has its own overview: the default one
  in `site/`, a named one in `site/<name>/` (`make build site CORPUS=<name>`).
  The two published overviews link to each other through the `links` of their
  overview text. The first review's page is now `site/motor_clutch/`, under a
  landing page; see "One layout for every corpus (v0.9)".

## Robustness rules from the v0.9 review

- **Missing values in a relation test.** Points where either model gives no
  value are left out and named in the detail. No value at any point makes the
  relation unverifiable; a result that holds only on the points that have
  values is ambiguous, never verified.
- **A refinement must include the paper's own setting.** Its factors must be
  at least two and include 1; the value at factor 1 is the one quoted as the
  paper's setting.
- **Figure code is keyed with its folder.** A figure reading's cache key
  covers every `*.py` in the folder of its code, since a reading may import a
  sibling; model keys are unchanged.
- **A cross-paper check never stops the build.** A model that gives no value,
  or a mapping that cannot be evaluated, is reported as not checked, with the
  reason.
- **Left for later.** The limit `-> 0` in a `reduces_to` test still scales
  its approach points with a floor of 1. Without the floor, one cardiovascular
  model stops giving values near the limit, which is a numerical breakdown
  rather than evidence about the relation; how to treat that is undecided.

## One layout for every corpus (v0.9)

- **No default corpus.** When named corpora were added, the first review kept
  its top-level paths (`records/`, `pipeline/papers.yaml`,
  `pipeline/completed.yaml`, `overview/content.yaml`). That made one review
  look special, and put a corpus's data inside `pipeline/`, the replaceable
  code layer.
- **Every corpus lives in `corpora/<name>/`.** The first review is now
  `corpora/motor_clutch/`, with its sources in `corpus/motor_clutch/`, its
  build in `build/motor_clutch/` and its run state in
  `pipeline_state/motor_clutch/`, laid out like `cardio`.
- **Every command names its corpus.** `pipeline.add`, `pipeline.attach` and
  `pipeline.run_papers` require `--corpus <name>`; the make targets that work
  on a corpus require `CORPUS=<name>`.
- **A landing page.** Each review's overview is in `site/<name>/`;
  `site/index.html`, kept by hand, links the reviews.

## A time budget for inverting a mapping (v0.9)

A cross-paper check runs one model on another paper's inputs by solving the
relation's mapping for the first model's inputs. With a transcendental mapping
(an exponential in a wall-stiffness law, for one), the symbolic solver could
run for hours and stall the whole build. Two rules now: the solver does not
re-check its solutions symbolically (each one is checked as a positive number
anyway), and the search for one relation gets 30 seconds. A relation that
needs longer is reported as not checked, with that reason.

## Images of our own in a case study (v0.9)

A case-study step may show images we drew ourselves, `image: {caption, views: [{label, file}]}`, with
the files next to the overview text; the page shows one view at a time with a switch, and a click opens
the full-size image. They are for showing data no paper prints, such as a released network drawn segment
by segment; they are never a copy of a paper's figure. The script that draws them is committed beside
them (`corpora/cardio/overview_figures/draw_schwarz_tree.py`), and each image is named one by one in the
test that keeps copies of papers out of git. Where the drawing needs released data that is not in git,
the committed image is what readers see; the script redraws it for anyone who has the data.

## Released code that needs its own environment

Some released code cannot run in the project's environment: svZeroDSolver is C++ with a Python
interface built from source, and svVascularize brings VTK, Qt and mesh tools. Each corpus may keep such
tools in `corpus/<name>/envs/` (never committed, like the rest of `corpus/`), installed at the pinned
version of the release it belongs to. A model that needs one runs that interpreter in a subprocess on a
script in its own folder and reads back plain numbers; nothing is installed into the project's
environment. The cardio corpus's `corpus/cardio/envs/sim` holds svv 0.0.57 (from PyPI) and svZeroDSolver
built from the attached source at commit 87bbadc. Its build fetches pybind11 v3.1.0, nlohmann/json
v3.11.2 and pybind11_json d0bf434 at the versions its CMakeLists pins; where the network allows only git,
they are cloned at those versions and passed with `-DFETCHCONTENT_SOURCE_DIR_<NAME>` in
`CMAKE_COMMON_VARIABLES`:

```bash
python3 -m venv corpus/cardio/envs/sim
corpus/cardio/envs/sim/bin/pip install svv==0.0.57
corpus/cardio/envs/sim/bin/pip install corpus/cardio/code/svzerod_code
```

svv's telemetry is turned off for every run (`SVV_TELEMETRY_DISABLED=1`). Without the environment,
these models report that they cannot run, like any model whose released files are missing.

svOneDSolver is a C++ executable with no Python interface. `corpus/cardio/envs/oned` holds it, built from
the attached source at commit 8939eed with its own CSparse solver; the unit tests are off because they
download GoogleTest, which the build does not need. Its 26 system tests pass with this build.

```bash
cmake -S corpus/cardio/code/svoned_code -B corpus/cardio/envs/oned/build \
  -DsparseSolverType=csparse -DENABLE_UNIT_TEST=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build corpus/cardio/envs/oned/build -j8   # gives corpus/cardio/envs/oned/build/bin/OneDSolver
```

## Scaling laws and reconstructed models (v0.11)

- **Why.** In the instabilities corpus two kinds of comparison were judged as if the paper had made an exact
  prediction when it had not. Cerda and Mahadevan (2003) print λ ~ t (E/Es)^(1/3) with no prefactor; a reader
  must pick one to run it, and the build then judged the guess. Richman et al. (1975) take their wavelength
  from an analysis cited as unpublished; the reader's thin-plate stand-in missed the paper's Fig. 4, and the
  miss counted against the paper.
- **Scaling laws.** A model printed with "~" and no prefactor carries `prefactor: unknown`; its code uses a
  prefactor of 1. Every value computed by it carries the mark. Against one value the build gives no verdict
  and reports the prefactor the value implies (printed over computed). Against two or more it fits the one
  constant (least squares in the logarithm) and judges what is left: the shape. A value computed through
  further models is not judged (the constant need not stay a constant), nor is one on a log scale. These
  comparisons are tallied as "<purpose>, prefactor unknown", never in the paper's own tally, and the input
  rounding band is not applied (it cancels against the fitted constant). A shape that fails is a
  not_reproduced finding that names the fitted prefactor.
- **Reconstructed models.** A model the reader builds because the paper does not give its analysis (cited
  as unpublished, solved numerically without the method, or replaced by a simpler stand-in) carries
  `reconstructed: <why>`. A model with no citation (`stated: none`) in a written source (an article, preprint,
  thesis or book) is the reader's too. In released code or data an uncited model is the reader's processing
  of the source's own files (a column summed, a table resampled), which is what such a record is for, and in
  this_work every model is the author's own; neither is set apart unless marked `reconstructed`. Values computed through either carry the reader's mark; their comparisons
  are tallied as "<purpose>, reader's model", and a miss is a reader_model_differs finding: the paper or the
  reader's model may be at fault. `from_words` alone does not set a model apart: it is the paper's model,
  translated from its words.
- **Effect on the other corpora.** No verdict changes. In cardio, the comparisons through the reader's own
  checks on pandian2025 (a straight tube for the network, a head of medium) move out of the paper's own
  tally; motor-clutch has none.


## Scales-as across units

- A scales-as relation compares log-slopes, and a change of unit multiplies a value by a constant, which no
  log-slope sees. So the two outputs need not share a dimension: a law written in units of an unstated length
  (a rod model in units of its own length) can scale as the same law in metres. Each output is taken in its
  own unit on a linear scale. Same-as and approximated-by still convert one output into the other's unit, and
  a dimension that does not match leaves them unverifiable.
- **Effect on the other corpora.** Motor-clutch: none. Cardio: one relation moves from unverifiable to
  verified, Reymond's R1 (a resistance) scaling as Boileau's characteristic impedance written as a ratio.


## A finished source may be absent

- Papers, code and data are not in git, so a fresh clone holds none of them. A source whose own jobs (a
  paper's read, audit and digitize; code's or data's read) are all in the ledger may be missing from
  `corpus/`: its results are in its record, and the corpus check, `pipeline.add` and `run_papers` accept it.
  Its pages are not re-ingested, so a relation or validation job with a new paper reads that record, not its
  pages. A source with a job still to run must be present, as before.
- A record's page text and images are not in git either. When they are absent but the file's hash and page
  range are those in its `ingest.json`, the pages are extracted again and its finished jobs stand; only a
  changed file or page range makes the jobs that read it run again.

## An agent idle after its result is stopped

- An agent may end its turn waiting on a background task it started (a validation run, say) and is then
  woken when the task finishes, so a job can report several results. If such a task never wakes it, the
  agent process stays alive with nothing but keep-alives and the job never ends. Once an agent has
  reported a result and then sent only keep-alives for `idle_after_result_s` (twenty minutes by default),
  it is stopped and its last result stands; the gate judges the record as usual.
- Stopping an agent (when idle, timed out or cancelled) also stops every process below it, found before
  the kill, including background shells it started in a session of their own. Left running, they would
  keep its output pipe open, so the job could not end, and keep running models nobody reads.

## Contrasts, pipelines, envelopes and matrices taken in

- The paired contrasts, forward predictions, bounded x-alignment, composable pipelines, parameter
  envelopes, degrees-of-freedom counts, degeneracy signals and competition matrices of
  `02-boxgraph.md` and `04-synthesis.md` came from a corpus adapted from this repository, merged back
  three-way from the commit it was adapted from; every record of the existing corpora stays sound.
- A validate job may also write its two records' `pipelines.yaml`: a model of one record fed by a model
  of the other is a pipeline, and the pair's validation is where that wiring is first needed.
- Agents learn the new fields from `validate.md` and `record_guide.md`. Competition matrices live in a
  corpus's `overview.yaml` and are written with the overview, not by agents.

## Record locks are taken all at once

A job that edits several records takes all of their locks together or waits holding none. Taking them one
by one in a fixed order also avoided deadlock, but a job waiting for a busy record then held its other
records, so jobs that needed only those queued behind it; with a few records shared by many pairs, a run
fell to one job at a time.

## Fit quality

- **A fit is not judged at the printed digits of what it was fitted to.** Measured values scatter about
  any curve fitted to them, so a fit that passes within every point's printed digits is the exception,
  not the test. Judged that way, 77 of 114 fits in the action potential corpus failed, Hodgkin and
  Huxley's among them (their α_n gives 0.990 where Table 1 prints 0.915). A comparison or validation
  with `purpose: fit_quality` is judged only on the values that state an uncertainty: `v ± u` in the
  text or an error bar read from a figure. The others get no verdict. With none, the fit has no
  verdict.
- **Its residuals are always reported:** how many values, how many state an uncertainty, the RMS
  residual, the largest residual, and the RMS as a fraction of the measured range. The report and the
  overview give them beside the verdict, so a fit without a verdict still shows how close it came.
  No threshold on them turns them into a verdict: any threshold would be ours, not the paper's.
- A reproduction of the same values (a curve the paper says its model draws) is judged at their digits
  as before: only a fit to measurements is spared them.

## Shared code of a corpus

- **One definition for a corpus.** A corpus may hold Python modules in `corpora/<name>/shared/`, beside its
  records folder. Every model, figure reader and pipeline step of its records may import them by name
  (the runner puts the folder on the import path). A quantity every paper of a field computes the same
  way, such as the threshold or rate of a train of spikes, is then computed by one function, so two
  models do not differ only because two readers wrote two detectors.
- **Part of every result it touches.** The shared modules a model's code imports, directly or through
  another shared module, are part of its cache key, so a change to one runs again the models that use it and
  no others. The imports are read from the code, not run; where they cannot be read (code that imports by a
  name it computes), all the shared code counts. First, all of it always counted, and one new function in it
  ran every model of the corpus again. A record's digest still covers all the shared code.
- **Field content stays out of `boxgraph/`** (principle 12): BoxGraph knows only that a corpus may have
  shared code, never what it computes. Agents use the shared code and do not edit it; a change to it is
  made by a person, with its tests in `tests/`.

## Categorical results

- **A label is compared with a label computed by code.** A datum may be printed as a label (`category`)
  from a closed set (`categories`), with unit and quantity dimension `category`: an excitability class,
  whether a cell fires repetitively. A model output port with `categories` gives a label; the model's
  code computes it from its own results, or returns None when it cannot decide (too near its own
  boundary). No label is ever written into a record as a result.
- **The verdict:** reproduced when the labels are equal, not reproduced when they differ, no verdict when
  the code declined. There is no close: a label is right or wrong. The report gives both labels.
- **The rule that gives the label is the model's,** stated with its basis like any model (the paper's own
  definition where it gives one), and kept in the corpus's shared code when several papers use it.
- **A rule should not depend on how the reader sampled.** In `action_potential` a class of excitability was
  first given by the rates at the currents a reader chose to run, so a wider or finer list of currents could change
  it. Where the model can be run, the shared rule now finds the onset itself and measures the top rate at a stated
  multiple of it (`shared/excitability.py`). It gives no label more often, and says why; its limits were not moved
  to recover a printed label.

## An observable build

- **A build knows its plan before it runs anything.** Its units are what it iterates over: every run and
  figure reading of every record the validator finds sound, every relation test, every validation, and
  the cross-paper checks as one stage. `boxgraph build` prints the count by kind first, then done /
  planned at intervals (`--progress-every`, 30 s by default) with what is running and the slowest units
  so far, and ends with the done count. Planned units a build never reaches because their record turned
  out not sound stay planned and not done: the last line then shows the gap.
- **"Cached" is what an earlier build finished on the same records.** Whether a run is in the cache
  cannot be known before its inputs are computed, which is the build itself. The cache folder therefore
  keeps a ledger (`ledger.json`): for each unit, the digest of the records it rests on and the time it
  took when it last ran uncached. The plan counts a unit as cached when the digest is unchanged, and
  gives the time the others took last time. The ledger only informs the log; the cache keys decide what
  is run.
- **Timings.** Every unit's time and its number of uncached executions are written to
  `OUT/timings.json`; `--profile [N]` prints the slowest. A run repeated under an alternative, a
  refinement or the rounding of an input adds to its unit's time and is counted once. Timings are
  never part of the Synthesis, which stays a function of the records alone.
- **A budget ends new work, not the build.** `--budget MINUTES` is a limit on the whole build. Once it
  is spent, anything the cache does not hold is skipped, a run in progress is stopped, and the build
  goes on with what is cached. An interrupt (Ctrl-C, SIGTERM) does the same at once; a second one quits.
  A skipped run is not a problem of its record: the record stays sound and lists what was skipped under
  `incomplete`. What rests on a skipped run is skipped with it: a run that takes its output, a
  comparison of it, a comparison whose input-rounding runs were not all made, an alternative of an
  added input, a refinement, a relation test, a validation (also when only one of its alternatives
  was skipped, since its envelope is then not known). None of these gets a verdict or enters a tally.
- **A partial build says so everywhere.** `synthesis.json` carries `build`: `partial`, the plan, and
  every skipped unit with its reason. The overview, the report and the command's output carry the
  same notice, and `boxgraph publish` refuses to copy a partial build to a site. A budgeted build
  depends on the machine, so it is never what is published. A complete build's Synthesis is the same
  file with or without a budget.
- **Each record's product is written as the record finishes** (`OUT/records/<id>.json`), so a build that
  is stopped has left what it reached.
- **Workers are model processes.** `--workers N` lets N isolated runner processes be alive at one time,
  whatever asked for them; a single counter caps them. The work is spread at every level where it is
  independent: records, the runs of a record that wait on nothing unfinished, the calls of one run (a
  sweep's points, a stochastic model's seeds), the runs that try the rounding of each printed input,
  and validations. The threads that wait for the processes gather their results in sorted order, and a
  run's calls give the same list under the same cache key however many processes made them, so the
  Synthesis does not depend on N. A model's code must keep nothing between calls, as the record guide
  already requires. Relation tests and cross-paper checks stay on one thread (their symbolic steps use a timer
  that only the main thread may set), though the calls inside them are spread.
- **Figures are read by the workers too.** A record's figures are read first, together, on as many
  threads as the build has workers (until then they were read one at a time under one lock for the
  whole build, which was most of a first build with the papers present). A reading is a function of
  its page and its recipe alone, and the readings are gathered in sorted order, so nothing depends on
  N. The page renderer is a process and takes one of the build's process slots, as figure-reading
  code in the runner already did; a second counter keeps the figures in hand (a page image each) to
  N. One figure is read by one thread at a time, so a value that needs it waits for the reading
  instead of making it twice. The caches are unchanged: a page by its file, page, resolution and
  crop; a reading by code, by its code and the image's content.
- **Record code computes on one thread.** The runner sets the numerical libraries' thread counts to 1:
  several workers then do not fight over the cores, and a result does not depend on how many cores the
  machine has.

## The size of the miss

- **Every comparison carries numbers beside its verdict word** (`miss`), in the printed value's unit and
  scale: for one number the signed difference (computed minus printed) and that difference relative to
  the printed value; for a curve the number of values, the RMS, the largest and the mean difference,
  the RMS as a share of the printed range, and the largest relative difference. On a logarithmic scale
  a difference is already a ratio: no relative one is given, and the factor it stands for is. "Not reproduced" then tells a
  last-digit miss from a factor of two.
- **No threshold on a miss makes a verdict.** As with a fit's residuals, any threshold would be ours.
  The numbers are for sorting, filtering and for a reader's own tolerance, stated as theirs.
- **Where they are.** In each record's verdicts and each validation in `synthesis.json` (with the
  datum judged against, the differences and the degrees-of-freedom counts); in the report's tables;
  in the overview's data and its "Every comparison" table, which can be sorted by the miss and
  filtered by its size; and from the command line: `boxgraph validations --json` prints one object per
  validation (ids, purpose, verdict, computed, printed, difference, relative difference, RMS, RMS of
  range, degrees of freedom, condition notes, alternatives, envelope). `--ids record/validation`
  evaluates named validations and builds only the records they need.

## Coverage in competition matrices

- **A survivor was checked on every measured row and failed none.** A model with an unchecked measured
  cell is *untested* on that row and is never a survivor: it has not passed a test it did not take.
  Each column reports its coverage (checked cells out of rows) and the rows it is untested on.
  A model that failed a row it was checked on is eliminated whatever its coverage.
- **Discriminators need two checked models.** A row can discriminate only among models that are
  checked on it; an unchecked cell is shown as "untested", never as a position.
- **One function, one column.** Models joined by a verified same-as relation (a family of the atlas)
  share a column that names all of them; each cell is the validation of the first member checked on
  that row. Four columns are then not read as four independent models when two are one function.

## Published products

- **A page is published with the Synthesis it was built from.** `boxgraph publish BUILD SITE` (what
  `make site` runs) copies the overview and, beside it, `synthesis.json` (the build's file, written
  compactly), `report.md`, `findings.tsv` (one finding per row), `verdicts.tsv` (every comparison and
  every validation, one row each, with its verdict and the size of its miss) and `built_from.json`:
  the git commit of the records, whether they had uncommitted changes, each record's digest and the
  engine's version. A reader, or an agent, can then load every verdict of a corpus without installing
  or running the engine, and can tell which records the numbers belong to.
- **Nothing computed is kept in a record.** These files live under `site/`, which is a copy of a build,
  never under `corpora/`.
- **A partial build is refused**, with what it skipped, and nothing is written.

## Running a model from the command line

- **`boxgraph run RECORD/RUN`** runs one recorded run through the isolated runner and the cache, exactly
  as a build does, and prints its outputs in the model ports' units (`--json` for the inputs, settings,
  outputs and units). Runs it takes inputs from are run first; nothing else of the record is. An agent
  that needs a model's numbers has no reason to import the model's code or to write it again.
- **`--set name=value`** replaces an input, given in its port's unit, or a setting of the run's model.
  The record is not touched and nothing is judged: an overridden run is a question put to the model,
  not a result of the paper. A swept input, a curve port and a pipeline's run cannot be overridden.
- **`--batch params.csv`**: one column per input or setting, one run per row, one JSON line per row.
  Rows the cache does not hold go to the runner in one request.
- **`run_batch(inputs, settings)`** is optional in `model.py`: a list of input dicts and one settings
  dict in, one output dict per input out. A batch calls it once per stretch of rows that share their
  settings. A model without it is run once per row, and those rows are cached under the same keys as
  single runs.
- **The two paths are checked against each other.** `run` and `run_batch` are two pieces of code that
  can drift. The validator runs every recorded run of a model that defines both through both and
  reports a difference beyond 1e-9 relative as an error. Because the two may still differ in the last
  digits, rows computed by `run_batch` are cached apart from single runs: a build never reads them, so
  it does not depend on whether a batch was run before it.
- **A run is not a comparison, and says which comparisons judge it.** A comparison may allow what a run
  alone never applies: a bounded shift along x (`align_x`), or conditions that differ under a label
  (`conditions_ok`). The difference between a run's output and the printed value is then not the build's
  miss. `boxgraph run` still judges nothing and applies none of it: it prints the outputs as computed.
  But it names every comparison of the record whose computed value is one of the run's outputs
  (`comparisons` in `--json`: its id, purpose, output, printed datum and `allowances`), and in text it
  names those that allow something, with the allowance and its basis, and says that it was not applied.
  The verdict and the miss, aligned and unaligned, are the build's (`alignment` on the comparison).
  A batch's lines do not repeat the list. Validations against other records name a model, not a run,
  and are not listed.
- **No sampler in the engine.** Drawing parameter sets and reporting the fraction that fits is
  inference, and belongs to whoever does it; batches are what it needs from the engine.

## Fitting lineage

- **A record says which data a value was fitted to; the build derives what follows.** `fitted_to` is
  optional on a datum, an added input and a model (for constants built into its code). It lists datum
  ids of the record, or `<record>/<datum>` of another. `tuned_to` stays as it was, for one value set by
  hand to one datum, and counts the same way. Nothing derived from these is written into a record.
- **What is derived**, from the records alone and before anything runs (`boxgraph/lineage.py`):
  a value passes its fitting data to every run that takes it; the output of a `role: fit` model is
  fitted to the data its run takes; a model inherits the fitting data of the models it is built from
  or a variant of, of the models whose outputs its runs take, and of the models it is `same_as` or
  `derived_from`. A value cited from another record's datum is that datum.
- **A test against fitting data is reported as a fit.** A comparison or validation entered with
  `purpose: validation`, whose printed side is in the lineage of its computed side, is judged and
  reported as fit quality. It keeps the purpose that was written (`purpose_declared`) and names the
  datum and the way it was inherited (`fitted_to`: datum, through). Other purposes are untouched: a
  reproduction is the paper's verdict on itself whatever its model was fitted to.
- **Declared relations carry lineage whatever their test says.** Lineage is about where values came
  from, not about whether two models agree numerically, and a refuted relation is already a finding of
  its own. Following every declared `same_as` and `derived_from` can only turn a claimed test into a
  fit, never the reverse, and it lets the gate of one job (`boxgraph validations`), which tests no
  relations, reach the same answer as the full build. `reduces_to`, `scales_as` and
  `approximated_by` carry nothing.
- **One record's check sees one record's lineage.** `boxgraph validate` builds a record alone, so it
  derives a fit only from what that record says. The full build and `boxgraph validations` load every
  record of the corpus and may derive more.
- **A paper's own data are not counted as fitting data unless something says so.** A record's
  comparisons already carry their purposes, and a paper may hold data its model was not fitted to.
- **A value the authors set** for a model (a chosen conductance, not measured and not fitted) carries
  a `basis` on the datum in place of a new origin: where chosen ends and fitted begins is hard to
  read the same way twice. Such inputs are counted on their own in a validation's degrees of freedom
  (`n_chosen_inputs`, present only where there are some), apart from measured ones.
- **The synthesis lists** under `lineage.data`, for each datum that fits or tests a model, the models
  fitted to it (with the way) and the models judged against it that are not. `lineage.unresolved`
  lists every `fitted_to` that names a datum no record holds; it changes no verdict.

## Quantity registry

- **One vocabulary for a corpus, held by the corpus.** Quantity ids are each record's own, so the same
  thing has many names and a name pattern groups the wrong things. A corpus may hold
  `corpora/<name>/quantities.yaml`, beside its records folder: a list of canonical quantities, each
  with an `id`, a `name`, a `group`, optionally a `dimension`, and `requires`, the canonical ids of the
  conditions every value of it must name. BoxGraph knows only that a corpus may have a registry, never
  what is in it (principle 12). Like shared code, it is edited by a person, not by a reading agent.
- **A record quantity maps to it or says it has none**: `canonical: <id>`, or `canonical_none: "<why>"`,
  never both. Both are optional, so records that predate the registry stay sound.
- **What `validate` checks, only where the corpus has a registry.** Errors: a `canonical` the registry
  does not hold, and a record quantity whose dimension is not its canonical quantity's. Warnings: the
  record's quantities that are neither mapped nor said to have none (one line listing them), and each
  datum or added input whose canonical quantity requires a condition it does not name. A condition is
  recognised under the record's own id for it, through that id's `canonical`.
- **A required condition named on one side of a comparison is a warning, not yet a rule.** The verdict
  is kept. The build lists these under `quantities.one_sided`, for comparisons and for validations
  (where the other record's names for the conditions are read through its own mapping). Withholding
  the verdict could remove many existing ones; that waits until the corpora are mapped and the count
  is known.
- **The synthesis holds the coverage** under `quantities`: for each canonical quantity every datum
  mapped to it, with record, printed value, unit, origin, page and its conditions under canonical ids;
  the unmapped record quantities with how many data each has; and the data that lack a required
  condition. `boxgraph quantities RECORDS` prints the same from the records alone, without building.
- **The registry is not part of a record's digest**: it changes what is listed and warned about, not
  any computed value.
- Not done here: no corpus has a registry yet. Writing one and mapping the records is field work for a
  person and a migration job, not something to infer from names.

## Validations against measurements

- **A measurement's last digit is not its uncertainty.** A printed 1.20 allows 1.195 to 1.205, which no
  model of an experiment meets: specimens differ by far more. Judged that way, most validations in the
  action potential corpus were "not reproduced", while a fit-quality comparison in the same position
  got no verdict.
- **The rule.** A comparison or validation with `purpose: validation`, whose printed side has origin
  `measured`, is judged only on the values printed with a spread: `v ± u`, a range `a to b`, or an
  error bar read from a figure. The others get no verdict word. Its differences and the size of its
  miss are reported in every case, and `verdict_note` says which case applied. A figure reading's own
  band is the reader's estimate, not a printed spread, and does not count. A measured curve that
  carries its own spread column is still judged as a pair of curves, as before.
- **Unchanged:** reproduction and consistency (the paper's verdict on itself, at printed precision),
  fit quality, and a validation against a value that is not a measurement (another paper's printed
  prediction, say).
- **What it changed in `action_potential`** (rebuilt 2026-12-21): of 170 validations between records,
  57 moved to no verdict (43 from not reproduced, 13 from close, 1 from reproduced), and 139 of the
  records' own validation comparisons did. No reproduction tally changed.
- A tolerance beyond the printed spread belongs to whoever applies it and is stated with their
  verdict; the engine applies none. Spread as a field of its own, with its kind and n, is still to come.

## Tallies by cause

- **One misprint can fail many comparisons.** A comparison or validation may name, in `explained_by`,
  the question of its record that explains its miss, or the corrected variant model (one with
  `corrections`). `validate` refuses a name that is neither.
- **Derived:** each record's summary lists its `causes`, each with its text and the comparisons that
  are not reproduced and name it, and `misses`: the number of causes, of explained misses and of
  misses that name nothing. The synthesis holds the same for the corpus, validations included. A
  comparison that names a cause and is reproduced is not a member.
- **The tally by verdict is unchanged.** Naming a cause does not change a verdict or hide a miss; it
  says how many independent things went wrong.

## Review state

- **A question can record that a person looked at it**: `status` (`open`, `confirmed`, `dismissed`,
  `fixed_upstream`), `reviewed_by`, `reviewed_on` and a `note`. Any status but `open` needs who and
  when. A reviewed question stays in the record; it leaves the open count, and the page lists it
  under Reviewed. Reading agents never set these fields.
- **Notes about the record itself** ("no validation was entered") get the kind `bookkeeping`: kept,
  and not counted as open questions. Existing records are not migrated here.

## Reported only

- **Some results cannot be rerun because their data are not in the corpus.** A datum, a comparison or
  a validation may carry `reported_only: {dataset, location, digest, note}` naming the data it would
  need. A comparison so marked, or judged against a datum so marked, is not run and gets no verdict;
  it is left out of the tallies and does not make its record unsound.
- **The synthesis lists, under `reported_only`, each missing dataset with what waits on it**: the
  work order for fetching data.

## Case studies cite the build

- **A case study's prose may cite the build by reference**: `{verdict: <record>/<id>}`,
  `{computed: <record>/<id>}` and `{printed: <record>/<id>}`, where the id is a comparison or a
  validation. They are filled when the page is built, in step text, titles and summaries. A reference
  to nothing in the build stops the build.
- **A typed verdict word that disagrees stops the build.** A step that shows evidence with a verdict
  may not type another verdict word in brackets or quotes ("(not reproduced)"); the error says to cite
  it by reference. The same words in running prose ("is reproduced by", "close to") are not checked:
  they are ordinary words.

## A record's digest

- The digest of a record hashes what is written in it and its code, leaving out fields at their
  default. A field the schema gains later then does not change the digest of every record, which the
  build's plan ("already cached"), the per-record products and `built_from.json` rely on. Digests made
  before this (2026-12-21) differ from those made after.

## Specimen identity

- **A datum or a run may say which specimen it is of** (`specimen`: the label the source gives it, as
  printed). A run's outputs are of the specimen the run names, or else of the one specimen its inputs
  share. Nothing is inferred from ids or notes.
- **The corpus says which labels are one specimen**: `corpora/<name>/specimens.yaml`, beside the
  records folder, lists each specimen with what it is, its preparation and treatment, and the label
  each record gives it. A label it does not map is a specimen of its own record (`<record>:<label>`).
  `validate` warns about a label the file gives a record that none of its data or runs carries.
- **The synthesis lists, under `specimens`, what was measured on each**: its data and runs in every
  record and the distinct quantities among its data, under canonical ids where mapped. Three or more
  quantities on one specimen mark it a candidate for a joint test (`joint_candidate`): the list is
  the work order, the test itself is entered as a validation like any other.
- **A comparison between two specimens keeps its verdict and says so** (`specimen_note`). Whether two
  specimens may be compared is the reader's call, as with differing conditions.

## Kind of value

- **A datum may say what kind of number it is**: `stat` (`single`, `mean`, `median`), `n`, and the
  `spread` it is printed with, exactly one of `sd`, `sem`, `range: [lower, upper]`,
  `ci95: [lower, upper]`, each as printed. `printed` then holds the value alone.
- **The spread is what the value is judged against**: one sd or sem either side, or the range or
  interval as given, in place of the printed digits. A validation against a measurement
  (Validations against measurements) is judged where the datum gives one, and its note names the kind.
  The engine does not turn one kind of spread into another: an sd is not divided by the root of n.
- **A single value with n above one is an error; a range that does not hold its value is a warning.**
- **Values of one canonical quantity that are of different kinds are flagged**, in the registry's
  coverage (`mixed_kinds`) and by `boxgraph quantities`: a mean of nine and one specimen's value are
  not to be pooled as they are. Values that state no kind are counted as unstated, not guessed.

## Sign and reference conventions

- **A quantity may say how its values are printed**: `convention: {sign: 1 | -1, reference: absolute
  | relative, relative_to: <datum or added id>}`, meaning printed = sign x (value - reference). It is
  a property of the record's quantity, so every value of it in the record is in that convention. The
  printed values stay as printed.
- **The conversion is made where a value crosses to another record, and only there**: when a
  validation takes a value, a curve or a curve's index from another record, the copy it runs on is
  put into the convention of the quantity that takes it (through absolute terms: value = sign x
  printed + reference, with the printed interval carried along), and the validation's
  correspondences say so. Within a record both sides of a comparison are in the one convention and
  nothing is converted.
- **Only where both quantities declare a convention.** A quantity with no `convention` has not said
  it is absolute: most records were read before the field existed and print displacements from
  rest without saying so. Where one side declares a convention and the other declares none, the
  value is taken as printed and the correspondences say that a convention is declared on one side
  only. A quantity whose values are plain says so with `convention: {sign: 1, reference:
  absolute}`. (The first pilot re-read showed why: one record declaring its displacement convention
  turned eight sound validations by records that had not yet declared theirs into misses.)
- **Two displacements from the same kind of reference are the same displacement.** Where both
  quantities are relative, each to a value of its own record, and those two references are of one
  canonical quantity (each record's own resting level, say), the value crosses with its sign only
  and each record keeps its reference: a displacement of 10 from one record's rest is a
  displacement of 10 from the other's, whatever absolute value each takes for rest. The references
  are then not inputs of the validation. Where the references have no canonical quantity in
  common, the value goes through absolute terms and is shifted by their difference.
- **A difference is its own kind** (`reference: difference`): a change of a value between two
  conditions, or a gap between two values. It crosses to or from another difference or a relative
  quantity with its sign only, and cannot be compared with an absolute quantity (the validation is
  not checked and says why).
- **A relative value with no reference blocks the comparison.** Where the record neither gives nor
  adds the reference, a validation that needs the value cannot be checked and says why; `validate`
  warns on the quantity. Where the reference is an added input with alternatives, it counts among the
  validation's inputs: the comparison runs at the chosen value and is repeated under each alternative,
  as for any added input.
- A value printed on a log scale in a convention is refused, not converted.

## Printed constants in code

- **A constant the paper prints is an input of the model, not a number in its code.** A value in
  `model.py` is off the graph: it has no citation, cannot be varied, and a comparison cannot say it
  depends on it. `validate` warns when a model's code holds a number equal to a scalar datum or added
  input of its record, naming them. Small whole numbers (up to 12 in size), a half and powers of ten are left
  alone: code holds those for its own sake. It is a warning, not an error: the same number can occur
  twice by chance, and released code read into a record is not rewritten.

## Model x observation matrix

- **`boxgraph matrix RECORDS --question FILE`** takes the observations a question names
  (`{id, title, observations: ['<record>/<datum>'], models?}`) and, for each, every runnable model with
  an output that is the observation's canonical quantity. The correspondence is the registry's and
  nothing else: an observation or a port that is not mapped is listed as missing, never matched by
  name or dimension.
- **A model is run at the observation's own conditions, or the cell is not scored** (2026-12-22;
  before, a condition the model had no value for was listed and the model ran at its own value, so
  a time constant at rest was scored against one measured at another potential). Its other inputs
  are those of a run its record already holds (the first, by id, that sweeps nothing). Every pair
  of an observation and a model output of its canonical quantity is a cell with one of three
  statuses and a `reason`: `checked` (a prediction), `not comparable`, `own inputs`.
- **Setting a condition.** Each condition of the observation is set on the one input of the model
  that is the same canonical quantity, put into that input's declared convention by the code that
  carries a value between records in a validation (Sign and reference conventions: only where both
  quantities declare one; the cell's `notes` say what was done or not done). Two inputs of the one
  quantity, or a condition that is not one value with a unit, make the cell not comparable.
- **A missing condition is named, not defaulted.** Where the observation gives no value for an
  input of the model, the cell is not comparable if the model varies with that input: its
  canonical quantity is one the observed quantity requires, or one that some value of the observed
  quantity in a sound record is stated at (a condition, or a table's index), or the model's record
  sweeps the input in a run. Other inputs are the model's parameters and keep its own values. The
  reason names the quantity and lists the observation's conditions that are not mapped to the
  registry, which is usually why.
- **Required conditions the model cannot take.** For each condition the registry requires of the
  quantity and the model has no input for, the observation's value is compared with the one the
  model's run holds (the conditions of its inputs). Different: not comparable, with both values,
  and no miss is given. The run holds none, or the observation states none: scored, with a caveat.
  Equal means equal as printed or numerically; a question may state a tolerance (`within:
  {<canonical condition>: "<value with unit>"}`), which is then the question's, is printed at the
  head of the matrix and is a caveat of each cell it let through. The engine applies none itself.
- **Which models count as predicting.** The schema has no field that says a model is a reduction
  of another measurement beyond `role` (`fit`, `processing`), and a fit can still be evaluated at
  an observation's conditions. So the basis is what the model takes: a model on which nothing of
  the observation could be set (no condition, no index) is run at its own inputs and listed apart
  (`own inputs`, with its declared role), never among the predictions and never in the coverage,
  if its role is not `model` or the observation states any condition. A `role: model` against an
  observation that states no conditions at all is scored, with a caveat.
- **Series.** An observation that is a table or a figure reading is compared over its index: by
  sweeping the one input of the model that is the index quantity, or, where the model's output is
  a curve port over that canonical quantity, by one run whose curve is compared with the series.
  The comparison is the engine's for curves in records: the same x values after unit conversion
  (a computed curve may hold more points, of which those at the observation's x are taken), never
  list position and never interpolation; a curve with no value at an observed x is not comparable.
  A measured series is judged on its printed spreads (Validations against measurements); a
  figure's reading band gives no verdict word, and each cell reports instead whether each
  computed value lies inside the printed interval (`inside_printed_interval`), which for a figure
  reading is that band.
- **A cell is judged as a validation is**, with the numbers, the size of the miss and the counts of
  measured, added, fitted and chosen inputs. Where the lineage says the model was fitted to the
  observation, the cell is fit quality and says through what. Coverage (cells checked of observations
  asked) is given per model, as in the competition matrices. Only an observation with no model at
  all (unmapped quantity or index, no such datum) is listed as `missing`.
- **These are results of this work.** They are computed when asked, written into no record, and
  enter no paper's tallies.

## Protocols

- **A corpus may declare protocols** in `corpora/<name>/protocols.yaml`: `{id, title, vary, unit,
  values, observe, set?}`, where `vary`, `observe` and the keys of `set` are canonical quantities. The
  build runs each on every runnable model with exactly one input that is the varied quantity and an
  output that is the observed one, its other inputs from the model's own run as in the matrix, and
  lists the models that give the observed quantity but could not be run, with the reason.
- **The results are labelled as results of this work, and no paper is judged by them.** A point at the
  value the model's own run uses repeats the paper (`reported`); every other point is a prediction at
  conditions the paper did not report.
- **A protocol is a sweep of one input.** One that needs a feature computed from a model's output
  (a firing rate from a voltage trace, say) is a model or pipeline of some record that gives that
  feature as its output; the engine does not extract features. Fractions of a model's plausible
  range that give each outcome wait for ranges on model inputs.
- Protocol runs go through the run cache and are not counted among the build's planned units.

## Parameter lineage tables

- **For each canonical quantity with values, the synthesis lists them** (`parameter_lineage`) with
  source, page, kind of value, specimen and conditions, and joins pairs that one record cites from the
  other (`cited`) or that two records print as the same number in convertible units (`identical`).
- **An identical pair with no citation between them is a candidate link**: a prompt for the relate
  job, not a claim that one value came from the other. Common round values will be offered too; that
  is the price of not guessing which coincidences matter.

## Cycle consistency

- **A model may declare its state graph** in `model.yaml` (`scheme`): states, one transition per
  direction that exists with its rate as an expression, and the points (`at`) at which to check.
- **Around each closed cycle the build multiplies the rates both ways** at every point. Equal
  products (to one part in 10^9) are balanced. Otherwise the cycle is unbalanced, and the steps with
  no return are named.
- **An imbalance is a question about the model, not a verdict** (finding `cycle_imbalance`, in the
  review queue): an irreversible step is often a deliberate approximation. A model that names what
  drives its cycles (`driven_by`) is recorded as driven and makes no finding.
- The check reads the declared rates, not the model's code: that the two agree is the reader's to
  see, as with a model's `equation`.

## Sources with no tested link

- **A job that looks for a link and enters none says why**, in the record's `declined.yaml`:
  `{id, job, with, cause, reason}`, with cause one of `no_shared_port`, `no_shared_quantity`,
  `no_citation`, `other`.
- **The synthesis lists, under `unlinked`, each sound source no test joins to another** (a relation
  that was tested, a validation that was checked, a cited value that was checked), with those reasons,
  and groups the sources by cause; one whose record says nothing is under `not said`.

## Review queue

- **The build writes `review_queue.md`, and `review_queue` in the synthesis**: open questions of kind
  possible error or unexplained difference, stated relations the test refutes, cycles that do not
  balance, and misses that no question, correction or queued entry covers.
- **Entries are ranked by what rests on them**: first the number of records, then the number of
  verdicts, among the comparisons and validations downstream of what the entry is about (and the
  misses that name it in `explained_by`). Each gives the page, the quote and the runs to look at.
- **A question a person has reviewed leaves the queue** (Review state). The queue orders attention;
  it changes no verdict and no tally.

## Query and search

- **`boxgraph query SYNTHESIS`** reads a built synthesis and nothing else: `values --quantity ID`
  (every value of a canonical quantity with source and page), `verdicts` by purpose, verdict word and
  least size of miss, `findings` by kind, and `search WORDS` over sources, models and questions.
- **The overview page has a search box** over the same index (every source, model and question).
  A match must hold every word typed; it links to its source.

## Ranges and referents

- **A model input may declare the range of values it may plausibly take**: `range: {lower: {datum,
  kind}, upper: {datum, kind}, scale: linear | log}`. Each bound cites a datum or an added input, of
  the record or of another (`<record>/<id>`), and says what kind of evidence it is: `physical_limit`,
  `independent_measurement`, `other_preparation` or `author_fit`. A bound that cites nothing is not a
  record: it fails `validate`, as does a bound of another dimension, a lower bound not below the
  upper, and a log range that reaches zero. A datum printed as a range may give both ends.
- **An input may say what it stands for** (`referent: {what, known}`), with `known` one of
  `measured`, `mapped`, `fitted`, `assumed`.
- **The synthesis lists them** (`ranges`, `referents`): each range with both bounds in the port's
  unit, the datum, page and kind behind each, and where the value of the model's own run sits.
- **A protocol is also run at each end of each declared range**, one input at a time, the others as
  in the model's own run (`range_ends`): the spread a reader can check by hand.
- **The engine does not sample a range.** Drawing parameter sets from ranges and reporting the
  fraction that gives an outcome is inference and belongs to the layer above, which has what it
  needs: the ranges here and batch runs (`boxgraph run --batch`).

## Second readings

- **A figure may be read twice.** A reading with `second_of: <reading id>` is a second, independent
  reading of the figure that reading reads: the same quantities on the same axes, with its own crop
  and its own calibration. It needs no datum; a second reading of a second reading, or of another
  quantity, fails `validate`.
- **The build compares the two point by point** (`second_reading` on the first reading's result):
  points are paired by x (markers found twice do not land on exactly one x, so a pair may be up to
  2% of the x span apart), and each pair gives the two values and their difference.
- **The measured difference is the band.** A value read twice is the first reading's, and its
  interval is that value plus and minus the figure's measured difference: the root mean square of
  the pairs' differences over the figure, or the point's own difference where that is larger, in
  place of the band the reader estimated; the value says so ("band measured from two readings").
  The figure's typical difference is used because one pair that happens to coincide measures
  nothing. Where no pair differs at all, the reader's own band stays: two readings cannot measure a
  band of zero. A point with an error bar keeps the bar: that interval is the paper's.
- **Readings further apart than their own bands is a question, not a verdict**: finding
  `readings_disagree`, in the review queue, naming the points. One reading is off or the bands were
  too narrow; a person looks at the figure.
- **Independence is by instruction.** The second reading's job is told not to open the first
  reading, its code or its saved numbers, and to choose its own crop, so pixel positions cannot be
  copied; nothing enforces it. Two readings by the same kind of reader share that reader's habits:
  the measured band is a lower bound on the reading error.
- **A reading that has no second reading keeps its recipe's fingerprint**, so numbers saved before
  this field existed stay in use.

## Fetching sources

- **A record pins the file it was read from**: a document by the sha256 taken when its pages were
  extracted (`ingest.json`), code and data by the digest of their contents (`version` in
  `source.yaml`). Nothing new is written into a record for this.
- **`boxgraph fetch RECORDS --from STORE`** copies every absent source into the place its record
  names, under the ignored `corpus/`, from a store: a folder, or a folder shared by link. A file is
  looked for by the name the record gives it and is put in place only if its digest is the pinned
  one; a file of that name with another digest is a `mismatch`, nothing is put in place and the
  command fails. Code and data are also looked for inside zip archives of the store, at the
  archive's root or in a folder of it; an archive entry that would land outside its folder, or a
  link, is left out. With `--urls` the `url` of a code or data record is tried too when it is a
  direct link to a file: an open dataset is a record like released code, with its licence, URL and
  digest. `--plan` only lists what is absent.
- **The store's location is never written into the repository**: it is given on the command line
  or in `$BOXGRAPH_SOURCES`. The papers are copyrighted and whoever builds supplies them.
- **What is fetched is data.** Nothing in it is run by the fetch; an archive is unpacked in a
  temporary folder and only the pinned tree is moved into place.
- **A document that is not the pinned one is not read.** A build that finds the source file with
  another digest reads no figure from it: the saved readings are used as if it were absent, the
  figure's notes say why, and `validate` warns. A record with no `ingest.json` has no pin and is
  read as before.
- **A paper stored as an article and a supplement joined into one file cannot be fetched by
  digest** unless the joined file is in the store: joining is not reproducible byte for byte.
- **A figure reading can be asked for before its page is there**: `reading_requests.yaml` in a
  record, `- {id, page, where, what, region?, second_of?, why?}`. `boxgraph fetch` lists each as
  waiting for its source, ready, or done (a reading of that id exists). The pipeline's `reading`
  stage (`--stages reading`, never run by default) makes one agent job per ready request; a request
  with `second_of` asks for a second reading (Second readings).
