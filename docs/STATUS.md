# Status: version 0.10 (2026-11-11)

## What exists

- **BoxGraph core** (`boxgraph/`): schema, printed precision and verdicts, units,
  sandboxed model runs, comparisons, refinement, alternatives of added inputs,
  the soundness validator.
- **ModelAtlas**: relation tests for all five kinds, families.
- **The Synthesis**: per-paper verdicts by purpose, cross-paper checks, cited-value
  checks, models judged against other papers' measurements (v0.8), seven kinds of finding, implications, references, a traced written review,
  Markdown and HTML report.
- **The reading pipeline** (`pipeline/`): ingest, reader guide, read / audit /
  digitize / relate / validate jobs run as parallel headless agent jobs, gated by the validator,
  resumable; a synthetic evaluation paper with ground truth.
- **Figure readings**: each reading is code kept with the record
  (`corpora/<name>/records/<id>/figures/*.py`), run by every build on the rendered page in an
  isolated interpreter; every value says where it was read and is drawn on an
  overlay (`build/<name>/figures.html`). The shared tested digitizer
  (`boxgraph/digitize.py`) remains as a library and as declarative modes, and
  reads curves, markers, bars, histograms and error bars. Measured data with
  error bars (SEM, SD, 95% CI, range, unstated) carry the outer bar as their
  interval. On eight real panels with known truth the agents' own code beat
  the shared digitizer (0.25% error, 98% coverage, against 0.46-0.60%).
- **An observable build** (2026-12-21): `boxgraph build` prints its plan and its progress, times every
  unit (`--profile`, `timings.json`), spreads the work over `--workers` model processes, and under
  `--budget` or an interrupt skips what is not cached and marks its products partial. Every comparison
  and validation carries the size of its miss (`boxgraph validations --json`, `--ids`); `boxgraph run
  RECORD/RUN` runs one recorded run with overrides or in batches; competition matrices report coverage
  and name no survivor that was not tested; `boxgraph publish` copies a finished build's page with its
  `synthesis.json`, `report.md` and flat tables. On four cores the 46 records of `action_potential`
  finished building in 1 h 32 min from a cache a third full (about an hour of earlier, interrupted
  attempts had filled it; no build from an empty cache was timed), and build from a warm cache in four
  minutes, to the same Synthesis. With the released code and data fetched from the shared folder and
  checked against the digests the records pin, all 46 records are sound and the build is whole (3,397
  of 3,397 units, 170 validations judged): every one of the 2,530 comparison verdicts, the 112 tested
  links and the families equal those of the published page.
- **Fitting lineage and a quantity registry** (2026-12-21): a datum, an added input or a model may say
  which data it was fitted to (`fitted_to`); the build derives the rest, through runs, fit models,
  cited values and declared `same_as` and `derived_from` relations, and reports a test against data in
  a model's lineage as fit quality, naming the way (DECISIONS, Fitting lineage). A corpus may hold a
  quantity registry (`corpora/<name>/quantities.yaml`): records map their quantities to it, `validate`
  warns about unmapped ones and about a datum that lacks a condition its quantity requires, and the
  build and `boxgraph quantities` list every value of each canonical quantity (DECISIONS, Quantity
  registry). Both are optional fields: no record has been migrated and no corpus has a registry yet.
  Without any `fitted_to`, the existing `tuned_to` and fit runs already turn two entered tests into
  fits, one each in `cardio` (lortie2007) and `motor_clutch` (chan2008); their pages show it at the
  next build.
- **Verdicts on measurements, causes, review state** (2026-12-21): a validation against a measured
  value is judged only where the measurement prints a spread, and otherwise reports its difference
  with no verdict word (DECISIONS, Validations against measurements); a miss may name the question or
  corrected model that explains it, and tallies count each cause once (`explained_by`); a question
  can record a person's review and leaves the open count when it does, and notes about the record
  have a kind of their own (`bookkeeping`); a result whose data the corpus does not hold is marked
  `reported_only`, gets no verdict and is listed under the dataset it waits on; case-study prose cites
  verdicts and numbers by reference, and a typed verdict word that disagrees with its evidence stops
  the build. Rebuilt with these rules, `action_potential` keeps every reproduction tally, and 57 of
  its 170 validations move to no verdict; its published page predates them. No record yet uses
  `explained_by`, a review state, `bookkeeping` or `reported_only`.
- **Specimens, kinds of value, conventions, constants in code** (2026-12-21): a datum or run may name
  its specimen, and `corpora/<name>/specimens.yaml` says which labels are one specimen across
  records; the build lists what was measured on each and marks those with three or more quantities
  as candidates for a joint test (DECISIONS, Specimen identity). A datum may say it is a single
  value, a mean or a median of n, with its spread, which is then what it is judged against; values
  of one canonical quantity of different kinds are flagged (Kind of value). A quantity may say its
  values are printed with the other sign or relative to a reference; they are converted where a
  validation takes them to another record, and a relative value with no reference blocks it (Sign
  and reference conventions). `validate` warns when a model's code holds a number its record prints
  (Printed constants in code). No record uses the new fields yet and no corpus has a
  `specimens.yaml`; the listings are in the Synthesis, not yet on the page.
- **Products that read the new fields** (2026-12-21): `boxgraph matrix` runs every model whose output is
  an observation's canonical quantity on the observations a question names (DECISIONS, Model x
  observation matrix); a corpus may hold `protocols.yaml`, run by the build on every model whose ports
  allow it (Protocols); the synthesis holds a lineage table per canonical quantity with candidate
  links (Parameter lineage tables), the detailed-balance check of declared state schemes (Cycle
  consistency), the sources with no tested link and why (Sources with no tested link), and a ranked
  review queue, also written as `review_queue.md` (Review queue); `boxgraph query` asks a built
  synthesis and the overview has a search box (Query and search). The matrix, protocols and lineage
  tables need a quantity registry, which no corpus has yet; no model declares a scheme and no record
  has a `declined.yaml`.
- **Ranges and referents on model inputs** (2026-12-21): an input may declare the range it may
  plausibly take, each bound citing a datum with its kind of evidence, and what it stands for; a
  bound that cites no datum fails `validate`; the build lists ranges and referents and runs each
  protocol at the ends of each range (DECISIONS, Ranges and referents). Sampling ranges stays in the
  layer above. No model declares a range yet.
- **Second readings and fetching sources** (2026-12-21): a figure may be read a second time
  (`second_of`); the build pairs the two readings point by point, takes their measured difference as
  the band, and raises `readings_disagree` where they differ by more than their own bands (DECISIONS,
  Second readings). `boxgraph fetch` copies absent sources from a folder or a folder shared by link
  into `corpus/`, only when their digest is the one the record pins; a document with another digest
  is not read; a record may queue figure readings (`reading_requests.yaml`) that the pipeline's
  `reading` stage runs once the pages are there (DECISIONS, Fetching sources). For
  `action_potential`, 33 of the 37 papers are fetched by digest; the four stored as an article and
  a supplement joined into one file (beattie2018, bernaerts2025, gouwens2018, teeter2018) are not.
- **A second round of those repairs** (2026-12-23). *Class of excitability*: the shared rule finds the onset itself
  instead of reading it off the currents a reader chose (`shared/excitability.py`); five records use it. One
  printed label is no longer reproduced and gets no verdict (drion2015 at gA = 180, Type II*: its onset rate is
  0.16 of the top rate, between the rule's limits), and connor1971c's label, which nothing printed is compared
  with, goes from class 1 to none. *Temperature*: hodgkin1952d has its rates at a temperature, by the paper's
  Q10; on the sodium question the matrix now checks 24 cells instead of 12. *Families*: zagotta1994's general rate
  form is derived from the 1952 rate, not the same as it, so vandenberg1991's rate is no longer grouped with it.
  *Readings*: 23 figure readings and second readings chosen from 316 notes of figures left out; every sweep of
  the ten Allen cells. *Engine*: a model's cache key counts only the shared code it imports. *Build* (46 records,
  3,696 units, complete): one verdict moved (above), none lost, 177 new in the papers (2,897 in all) and no
  validation changed. Of the 60 new ones not reproduced, all on the Allen files, about half differ from the file
  only in the rounding of its single-precision numbers and say so. None of this has been reviewed by a person.
- **Repairs asked by four analyses of `action_potential`** (2026-12-22). Four questions were put to the corpus
  (sodium inactivation, the onset of the potassium conductance, classes of excitability, fits of cortical
  cells), and what stopped them was repaired. *Engine*: the
  model-by-observation matrix now puts a model at the observation's conditions or says which condition is
  missing, and lists apart the models run at their own inputs; `boxgraph run` names the comparisons that judge
  a run and what they allow; a reading-only pipeline run saves its readings; figures are read through the
  worker pool; code and data records have an audit job. *Corpus*: every record quantity is mapped to the
  registry (507) or says it has no canonical entry (1,402); conditions were added or changed on 1,262 data;
  hodgkin1952d Figs. 3 and 6, the foot of cole1960 Fig. 5a and hodgkin1948's plates were read; beattie2018,
  bernaerts2025, gouwens2018 and teeter2018 are re-pinned to their article joined with the supplement from
  the shared folder (the joined files are made on the machine, not kept in the folder) and were re-read, as
  were the nine code and data records. 46 repair jobs and 8 reading jobs, all passed. *Build* (46 records,
  3,596 units, complete): no existing verdict changed; 155 new verdicts in the papers and 30 new validations
  (2,720 and 200 in all). Not done: the shared spike-classification rule, which would change verdicts in five
  records; the rate models of the 1952 papers still take no temperature, so the matrix refuses rows measured
  at another temperature instead of scoring them. None of these records has been reviewed by a person.
- **The rest of `action_potential` re-read, conventions declared on both sides, the 1952 axons
  identified** (2026-12-22). *Re-read*: the other 29 papers whose file is in the store were audited
  again with the revised guide (29 agent jobs, all passed). No datum, quantity, model, run,
  comparison or question was removed, no registry mapping changed, and one printed value was
  corrected (prinz2003/pulse_fraction_prc, "25%" entered as it is printed). They gained 525
  specimen labels, 543 kinds of value, 157 sample sizes, 15 spreads, 199 conventions, 30 input
  ranges, 337 referents, 15 reaction schemes, 141 data, 30 comparisons and 121 questions. Not
  re-read: the four papers stored as an article joined to its supplement (beattie2018,
  bernaerts2025, gouwens2018, teeter2018: their file cannot be fetched by digest) and the nine code
  and data records, which have no audit job. *Conventions*: the engine gained two rules the corpus
  needed (DECISIONS, Sign and reference conventions): two displacements, each from its own record's
  value of the same canonical quantity, cross with their sign only; a quantity that is a difference
  (`reference: difference`) crosses with its sign and is never made absolute. Seven quantities
  the re-read left undeclared were declared from their own descriptions (hh1952_cellml,
  goldwyn_code, hodgkin1952_inact, hodgkin1952_components, hodgkin1952_na_k), with an added
  resting potential where the record held none. Of 170 validations, 62 now take a value across a
  declared convention on both sides and none on one side only; no verdict and no computed value
  changed. *Specimens*: `corpora/action_potential/specimens.yaml` says which axon numbers of the
  five 1952 papers are one axon (10 axons carried by two to four records); five rest on a legend
  that names the earlier paper for that axon, five only on the shared numbering, and each entry
  says which. *Build* (46 records, 3,423 units, complete): 2,565 verdicts in the papers (1,588
  reproduced, 203 close, 429 not reproduced, 345 no verdict); against the build before this
  re-read two verdicts changed, both in schroder2024 and both because a mean now carries its
  printed standard deviation (close to reproduced, not reproduced to reproduced); the 170
  validations are unchanged. The build lists 70 specimens, 47 input ranges, 369 referents and 28
  cycle checks, 3 of them unbalanced (`cycle_imbalance`); the review queue has 404 entries. The
  records edited by agent jobs have not been reviewed by a person.
- **Second readings of five `action_potential` figures, and a pilot re-read of four records**
  (2026-12-21). *Second readings*: Figs. 4 (beta_n curve), 5 and 8 (points) of hodgkin1952d and the
  insets of Fig. 1(C) and 1(D) of goldwyn2011, the readings most validations rest on, were read a
  second time by agent jobs (`reading_requests.yaml`). All points paired (9, 25, 30, 19, 19). The
  measured differences are well inside the bands the first reader estimated at most points (median
  difference 0.00006 against a half-band of 0.007 1/ms for Fig. 4; 0.004 against 0.02 for Fig. 5),
  so the bands narrow; at four points of three figures the readings differ by more than their bands
  (`readings_disagree`: Fig. 5 at -41 mV, Fig. 8 at -84 mV twice, Fig. 1(C) inset at 55), which a
  person should look at. With the measured bands two reproductions become close
  (hodgkin1952d/cmp_fig4_beta_curve, goldwyn2011/cmp_var_k_syst_inset) and two validations move
  (hh1952_cellml/val_fig4_beta_n_corr reproduced to close; goldwyn_code/val_fig1d_inset_syst_fixed
  close to not reproduced). *Pilot re-read*: hodgkin1952d, hodgkin1952_inact,
  hodgkin1952_components and cole1960 were audited again with the revised guide. No transcription
  error was found. The four records now carry 418 specimen labels (29 distinct), 103 kinds of
  value, 22 sample sizes, 12 spreads, 17 conventions, 16 input ranges, 26 referents and one reaction
  scheme, five new comparisons and new questions; one validation gains a verdict because its
  measurement now has a printed range (nagumo1962/val_leak_rest_hh_Vl_mean, reproduced). Every
  other tally and verdict is unchanged. The pilot found a flaw in the engine, since corrected: a
  convention declared by one record was applied against records that declare none (eight false
  misses); values are now converted only where both sides declare a convention, and 32 validations
  said that only one side does (settled by the re-read above).
- **A draft quantity registry for `action_potential`** (2026-12-21): `corpora/action_potential/quantities.yaml`
  holds 45 canonical quantities (potentials, maximal conductances, passive properties, the gating
  variables of the squid-axon model and their rates, stimulus and firing measures, a few solutions);
  334 of the records' 1,737 quantities are mapped to it and 9 say why they are not, by id and
  dimension, with each mapping read against the quantity's name. All 46 records stay sound and no
  tally or verdict changes. With it the build lists 21 values that lack a required temperature, 33
  comparisons where one side alone names it, and a lineage table per quantity with 536 candidate
  links (the squid value of 120 mS/cm^2 for the sodium conductance in six records, for one). It is a
  draft for the owner's review, on these points: (1) one id for the fast sodium conductance, and one
  for the delayed rectifier, across every preparation and model; (2) displacements from rest are
  mapped only for the records that keep the 1952 convention (depolarization negative); the two
  records that print depolarization positive wait for a declared sign convention; (3) a model's
  tau_h and a measured time constant of sodium inactivation share an id, and that of another
  channel does not; (4) firing frequency holds different statistics (first interval, steady, mean);
  (5) only temperature is required, and only of time constants and rates. The 1,394 unmapped
  quantities are mostly used by one record each.
- **Scaling laws and reconstructed models** (v0.11): a model printed with "~" and no
  prefactor (`prefactor: unknown`) is judged on its shape only, with the prefactor a single
  measurement implies reported in place of a verdict; a model the reader builds for an analysis
  the paper does not give (`reconstructed`), or an uncited model in a written source, is
  tallied apart from the paper's own results, and its misses are reader_model_differs findings
  (DECISIONS, Scaling laws and reconstructed models).
- **Curve ports** (v0.10): a model input or output may take or give a whole
  curve, so a model can process a measured trace (average it, differentiate
  it, separate it into waves) rather than be run once per x value.
- **Models with randomness**: run with several seeds (5 by default); the
  computed value is the mean ± 2 standard errors and verdicts compare intervals.
- **Adding papers** (`pipeline/`): `python -m pipeline.add` registers a PDF;
  `run_papers` runs read, audit and digitize per paper, picks the pairs worth
  relating from the records (citations, models described from another, same
  shape), relates each pair with locks on both records, then runs a validate
  job for the pair (v0.8), and builds. A committed
  ledger (`corpora/<name>/completed.yaml`) keeps finished jobs from running again.
  Diagrams: `docs/pipeline.html`.
- **Builds recompute, they do not re-run:** model runs, relation tests and
  figure readings are cached by the hash of their code and inputs; a warm
  rebuild of unchanged records starts no model, test or figure reading.
- **Code and data as sources** (v0.6): a paper's released code and source data
  are attached with `python -m pipeline.attach` and read into records of their
  own. Values in code are cited by file and line and checked against the paper;
  a model runs the code itself (Python) or a faithful Python port (other
  languages); values in a spreadsheet are cited by sheet and cells and checked
  against them. Both are pinned by a digest of their contents and never
  committed. Record code runs without network where the system allows it.
- **Hardened after an independent review** (v0.6): curves are compared only at
  the same x values; a shared power of ten applies to both numbers; scales-as and
  symbolic checks cannot pass vacuously; cache keys cover code a model loads;
  results do not depend on the order of a record's entries; record mistakes are
  reported, never raised. The pipeline can be left running: dependencies must
  pass, parked jobs wait for a person (`--reset`), budgets are per job, a stop
  kills its agents, one run at a time, every attempt is checked for writes
  outside its record and for page content in a record, required logs must be
  fresh, and the run ends with a summary and an exit code. An end-to-end test
  runs the whole pipeline with a fake agent in CI.
- **Models against other papers' measurements** (v0.8): a record's
  `validations.yaml` says which of its models predicts which measurement of
  another record, on which inputs, and which quantities of the two are the same.
  The build runs the model on the other record's values (figure readings
  included) and judges it at the measurement's precision. A model fitted to that
  measurement is entered with `purpose: fit_quality` and reported as a fit.
- **The overview** (v0.7): `build/<name>/overview/index.html`, served from `site/<name>/`: the
  sources and models as a graph (in full, or the sources alone by year), three
  case studies and a view per source.
- **Several corpora** (v0.9): every corpus lives in `corpora/<name>/`, and
  every pipeline command names it (`--corpus <name>`, and `CORPUS=<name>` for
  make). Each has its own build, overview page (`site/<name>/`) and ledger;
  the model cache is shared. `site/index.html` is a landing page linking the
  reviews. The first corpus, `motor_clutch`, and the second, `cardio`, are below.
- **Rounded inputs in verdicts** (v0.9): a result that misses its printed
  value by no more than 10% is judged again with the range the printed
  inputs' rounding allows (each input at either end of its printed range, at
  most eight inputs). The comparison says which inputs were varied.
- **Corrected variants of misprinted equations** (v0.9): the printed model
  stays, with its verdicts as the paper's; a variant (`variant_of`,
  `corrections` with their evidence) is run on the same results and tallied
  apart as "reproduction, corrected". It makes no finding of its own.
- **Time limits** (v0.9): a model run may take two hours, a gate six and an
  agent job eight, so 1D network models and long simulations can be checked.
- **The overview** (v0.9): one page per corpus, linked to each other; a
  source with a corrected variant shows its corrections and their evidence;
  sources sharing an author-year label are told apart (2013a, 2013b).
- **Contrasts, predictions and competing models** (v0.12, from the lepidoptera
  fork of BoxGraph): validations may compare a baseline with a perturbed
  condition (ratio, difference, sign or no effect), state a forward prediction
  with no measurement yet, report the range an added input's alternatives
  allow, and mark parameters the same measurements cannot tell apart; curves
  may be aligned by a declared, bounded shift (the unshifted verdict is kept);
  models may be chained as pipelines; the overview may set competing models
  side by side in a matrix of live verdicts. The job runner takes a job's
  record locks all at once, so jobs sharing a busy record do not queue
  behind it (DECISIONS).
- **About 490 tests** (catalogue in `docs/TESTS.md`), lint and CI.

## The motor-clutch corpus

`corpora/motor_clutch/`. Fifty-eight papers, seven releases of code (the Odde lab's, for Chan 2008 and
Bangasser 2013; Andreu 2021's; Bangasser 2017's CMS v1.0; a later C++ 1D simulator received
with Prahl 2020; Liu 2025's MATLAB programs; Yao 2016's MATLAB simulation of the talin rod; and Bagchi 2025's C++ files for Chaste) and two of
source data (Andreu 2021, Barcelona-Estaje 2024): sixty-seven sources, read, audited and related by agents, every job validated.
Everything after the first three papers was added through the pipeline end to end; nine sources as
one unattended batch in two waves, four more as batch 3, six as batch 4, four as batch 5, two as batch 6, four as batch 7, six as batch 8, seven as batch 9, six as batch 10, six as batch 11 and six as batch 12:

| Paper | Models | Data | Comparisons | Figure readings | Open questions |
|---|---|---|---|---|---|
| Bell 1978 | 37 | 116 | 68 | 8 (4 in use) | 29 |
| Erdmann & Schwarz 2004 | 18 | 76 | 35 | 48 (24 in use) | 20 |
| Chan & Odde 2008 | 5 | 141 | 42 | 109 | 37 |
| Bangasser et al. 2013 | 17 | 514 | 249 | 98 | 40 |
| Andreu et al. 2021 | 3 | 127 | 37 | 86 | 24 |
| Andreu 2021, released code (MATLAB) | 2 | 50 | 17 | 0 | 21 |
| Andreu 2021, source data | 0 | 634 | 0 | 0 | 3 |
| Bangasser & Odde 2013 | 13 | 105 | 68 | 50 | 34 |
| Odde lab motor-clutch code (MATLAB) | 2 | 41 | 11 | 0 | 19 |
| Craig et al. 2015 | 10 | 216 | 146 | 130 | 31 |
| Elosegui-Artola et al. 2016 | 5 | 168 | 60 | 130 | 30 |
| Gardel et al. 2008 | 2 | 55 | 4 | 39 | 17 |
| Kong et al. 2009 | 2 | 80 | 14 | 74 | 25 |
| Elosegui-Artola et al. 2014 | 5 | 54 | 21 | 42 | 23 |
| Chaudhuri et al. 2015 | 5 | 85 | 13 | 53 | 27 |
| Gong et al. 2018 | 11 | 96 | 27 | 48 | 31 |
| Bangasser et al. 2017 | 23 | 129 | 39 | 64 | 38 |
| Bangasser 2017, released code (CMS v1.0, MATLAB) | 8 | 37 | 4 | 0 | 17 |
| Prahl et al. 2020 | 26 | 88 | 47 | 35 | 38 |
| A later 1D simulator in C++ (Odde lab, received with Prahl 2020) | 7 | 42 | 3 | 0 | 21 |
| Panzetta et al. 2019 | 5 | 94 | 18 | 89 | 24 |
| Panzetta et al. 2023 | 13 | 90 | 56 | 47 | 22 |
| Alonso-Matilla et al. 2023 | 21 | 113 | 58 | 36 | 34 |
| Shen et al. 2025 | 17 | 127 | 58 | 93 | 27 |
| Liu et al. 2025 | 13 | 118 | 44 | 60 | 28 |
| Liu 2025, released code (MATLAB) | 6 | 114 | 27 | 0 | 21 |
| Baker et al. 2015 | 4 | 111 | 32 | 54 | 19 |
| Cao et al. 2017 | 13 | 72 | 15 | 29 | 25 |
| Bagchi et al. 2025 | 10 | 165 | 45 | 90 | 29 |
| Bagchi 2025, released code (C++ for Chaste) | 5 | 83 | 25 | 0 | 18 |
| Mekhdjian et al. 2017 | 6 | 103 | 39 | 70 | 25 |
| Owen et al. 2017 | 19 | 133 | 37 | 64 | 40 |
| Dembo et al. 1988 | 13 | 113 | 48 | 59 | 24 |
| Evans & Ritchie 1997 | 24 | 63 | 30 | 34 | 23 |
| Evans et al. 2004 | 12 | 79 | 30 | 31 | 23 |
| Pereverzev et al. 2005 | 13 | 58 | 35 | 20 | 23 |
| Oria et al. 2017 | 7 | 84 | 51 | 58 | 30 |
| Bennett et al. 2018 | 3 | 50 | 9 | 25 | 27 |
| Nam et al. 2016 | 9 | 119 | 52 | 100 | 24 |
| Grolman et al. 2020 | 6 | 96 | 28 | 75 | 29 |
| Barcelona-Estaje et al. 2024 | 3 | 69 | 20 | 49 | 26 |
| Barcelona-Estaje 2024 source data | 0 | 166 | 0 | 0 | 5 |
| Yao et al. 2014 | 6 | 36 | 8 | 7 | 20 |
| Yao et al. 2016 | 9 | 113 | 60 | 53 | 30 |
| Yao 2016 code (MATLAB) | 3 | 49 | 4 | 0 | 19 |
| Huang et al. 2017 | 10 | 215 | 94 | 66 | 28 |
| Chen et al. 2012 | 7 | 162 | 31 | 59 | 29 |
| Ghibaudo et al. 2008 | 14 | 66 | 26 | 12 | 28 |
| Thievessen et al. 2013 | 11 | 279 | 50 | 130 | 24 |
| Macdonald et al. 2008 | 7 | 344 | 187 | 67 | 33 |
| Li et al. 2010 | 19 | 81 | 41 | 29 | 29 |
| Sabass and Schwarz 2010 | 19 | 91 | 36 | 47 | 25 |
| Novikova and Storm 2013 | 12 | 58 | 26 | 24 | 32 |
| Sens 2013 | 18 | 46 | 32 | 22 | 23 |
| Sens 2020 | 36 | 111 | 59 | 27 | 34 |
| Sunyer et al. 2016 | 6 | 89 | 13 | 52 | 23 |
| Walcott and Sun 2010 | 22 | 72 | 34 | 18 | 29 |
| Harland et al. 2011 | 14 | 47 | 27 | 19 | 22 |
| Novikova et al. 2017 | 16 | 67 | 43 | 23 | 25 |
| Cao et al. 2015 | 15 | 97 | 38 | 43 | 22 |
| MacKay and Khadra 2019 | 36 | 108 | 76 | 36 | 32 |
| Klank et al. 2017 | 11 | 73 | 7 | 40 | 21 |
| Prahl et al. 2018 | 35 | 176 | 89 | 70 | 30 |
| DuChez et al. 2019 | 7 | 93 | 15 | 65 | 19 |
| Isomursu et al. 2022 | 18 | 168 | 29 | 56 | 26 |
| Anderson, Kelly and Odde 2024 | 11 | 108 | 37 | 51 | 29 |
| Adebowale et al. 2021 | 10 | 127 | 18 | 56 | 29 |

Model counts include the helper models the relation job added. "Data" counts
printed, measured and read values; earlier figure readings are kept but no
longer used. Agent cost: about $24 for reading, auditing and relating the
corpus, $7.40 for re-reading Bell's and Erdmann's figures by code, and $20.70
for Chan's second figure pass (measured data), about $52 in all. Bangasser
2013 cost $34.73: read $6.76, audit $4.91, digitize $20.83, three relation jobs
$2.23. All passed their gates first time. Andreu 2021 with its code and data
cost $46.38 as recorded (read $17.33, audit $0.63, digitize $16.73, code
$2.36, data $3.32, ten relation jobs $6.00), plus a few dollars not recorded for
attempts stopped before they reported their cost; read and data needed a second
attempt, both because of false alarms of the new write check (since fixed).

**The batch** (nine sources, two waves, run unattended with hourly check-ins, on
a machine that stops commands after two hours, so the run was restarted when
stopped): all 62 jobs passed, 60 at the
first attempt (a figure job and a relation job needed a second), and nothing
was parked. Wave 1 (Bangasser & Odde 2013 with the Odde lab code, Craig 2015,
Elosegui-Artola 2016) took about five and a half hours; wave 2 (Gardel 2008, Kong 2009, Elosegui-Artola
2014, Chaudhuri 2015, Gong 2018) about four and a half. Recorded cost: $86 and
$104. The ledger undercounts jobs that were stopped at the time limit and
resumed, because a stopped attempt never reports its cost; counted from the
agents' transcripts, priced at rates fitted to the 67 jobs that ran without
interruption (median error 1.8%), the waves cost about $93 and $136. A paper
cost $5-40 to read, audit and digitize, depending on how many figures plot
data; a relation job $0.3-1.6. After the batch: 204 findings, 59 relations,
two families, one cross-paper check (before rounded inputs, v0.9). The
current build has 140 findings (112 not reproduced, 16 that depend on an added
input, 11 that belong to the numerics, one cited value), 59 relations, two
families and one cross-paper check. The batch papers' findings are in
`build/motor_clutch/report.html` and have not yet been reviewed by a person.

Validations (v0.8): a validate job ran for each of the 48 related pairs, all
passed their gates ($39.42 in all, $0.3-1.6 a pair, plus one stopped call not
priced). They entered 18 validations, every one checked by the build, and for the other
pairs a question saying why none applies (most pairs are two theory papers, or
a measurement no model there predicts). Only two are tests, and neither
reproduces: Elosegui 2016's talin clutch model against Elosegui 2014's traction
under myosin inhibition (Fig. 1b, which rises and then falls with stiffness;
the model keeps rising) and its α5β1 retrograde flow (Fig. 4e). The other 16 are
fits, the model tuned to that data:

| Model | Against | Verdict |
|---|---|---|
| Bangasser 2013 simulation | Chan 2008 flow, 260 Pa and 57 kPa | both reproduced |
| Bangasser 2013b software | the same | 260 Pa not reproduced (49 against 78 ± 4 nm/s), 57 kPa close |
| Odde lab code | the same | 260 Pa not reproduced (43 against 78 ± 4 nm/s), 57 kPa reproduced |
| Andreu 2021 code | Andreu 2021 Fig. 1e-h, YAP and paxillin, four stretches | 1 reproduced, 3 close, 4 not reproduced |
| Chan 2008 model | Bangasser 2013 Fig. S1B | not reproduced |
| Bangasser 2013 Eq. 9 (catch-slip bond) | Kong 2009 Fig. 3A lifetimes | not reproduced: Kong's lifetimes first fall with force, Eq. 9's only rise then fall |

The two implementations that miss at 260 Pa may be run with parameters other
than the set fitted to Chan; a person should check. Craig 2015 against Gardel
2008 is not a test (Craig's parameters were chosen to match Gardel's cells) and
cannot be checked as a fit (per-cell scales are not printed): an open question
in Craig's record.

**Batch 3** (2026-11-19: Bangasser 2017 with its released CMS v1.0 code, Prahl
2020 with a C++ 1D simulator received with it): all 58 jobs passed, $92.42 as
recorded (reads $3-7, audits about $1.5, digitize $15-18, relation and
validation jobs $0.4-2), plus a few stopped calls not priced; about three and a
half hours at concurrency 7. Neither simulator can run here (MATLAB, C++, and
hours per simulated cell), so the records port their rules one by one and test
those against the papers' equations. Every rule of both codes (off-rate,
force-velocity, polymerization, nucleation, module allocation) is the same as
the papers' equations, and the slip-bond family now spans ten models. What
does not agree:

- **Prahl 2020:** the drag force (-6.5 pN) follows only from a cell speed in
  um/s; the measured 0.51 um/min gives -0.11 pN. The simulated speed (0.37 ±
  0.04 um/min) is called similar to the measured 0.51 ± 0.02; the motility
  coefficients differ 4.5-fold. Every parameter but the substrate spring and
  the polarity equals Bangasser 2017's base set. Legends disagree on the
  number of runs and swap the symbols of Fig. 2F.
- **Bangasser 2017:** the Fig. 1f legend swaps the low and high optima; the
  stated proportional shift of the optimum with motor-clutch numbers holds for
  one metric of the simulator (1x, 4x or 10x across metrics). Its single module
  is said to follow Chan 2008 and Bangasser 2013; ported, it differs from both by
  10-23% (stated relation, not verified), consistent with a different update order.
- **CMS v1.0 code:** sets the cell spring to 1,000 pN/nm where the paper and the
  readme print 10,000; fixes the module maxima at a tenth of the pools; weights
  the MSD fit by sem^-1/2, not as the paper says.
- **C++ 1D code:** postdates the paper, which says its simulations were run in
  MATLAB; does not compile as shipped and does not compute the paper's results
  (Record() is empty); has a hidden factor 0.2 on module retraction, a
  time-varying motor multiplier from unlabelled tables, a substrate spring of 1
  pN/nm (the paper's is 1000), and an unpolarized default (the paper's 0.9).


**Batch 4** (2026-11-21: Panzetta 2019 and 2023, Alonso-Matilla 2023, Shen 2025,
Liu 2025 with its MATLAB programs): all 94 jobs passed at the first attempt,
$204.51 as recorded (reads $1.7-14, audits $1-2.4, digitize $12-22, 39
relation jobs $37.10, 39 validation jobs $34.41), plus stopped calls not
priced. The machine restarted three times during the run; each time the run
was started again and resumed. What does not agree (not yet reviewed by a person):

- **Panzetta 2019:** prints no model inputs, so every curve of Figs. 9 and S13
  is run on inputs the reader added; none reproduces. Eq. 13 has dx_s/dt on
  both sides, and Eq. 11 is credited to a paper with no clutch model.
- **Panzetta 2023:** with Table 1 as printed, the record's model puts the
  soft-substrate optimum beyond the printed grid (near 320 clutches, against
  40) and the stiff one near 570 (against 445); the cause is not found
  (q_soft_optimum). Every flow curve misses. The "factor of 10" is 11.1, the
  printed 3% and "1 clutch" for the same increase disagree, and the Fig. 8
  colours look swapped.
- **Alonso-Matilla 2023:** Table 1's clutch and motor numbers (470, 550) follow
  from the printed densities as 487 and 566; the SI formula for n_c has the
  wrong units. The dashed "analytical" line of Fig. 2C has C1 = 0.30, not the
  printed 0.4. The optimal stiffness 2.7 computes as 3.19.
- **Shen 2025:** the characteristic force is printed 2.3033 kBT/nm; it is
  0.5591 kBT/nm, or 2.3033 pN. One entry of the Jacobian (A3) and Eq. 7 drop a
  factor Gamma/gamma, refuting the stated equality of A3 with the Jacobian of
  Eq. 18 at all 40 test points; Table II contradicts the text.
- **Liu 2025 and its code:** the code's alpha is 100 and 200 where the paper
  prints 2. Fitted to Elosegui-Artola 2016's traction and flow, the talin
  knockdown model is close and the wild-type model is not reproduced, in both
  the paper's record and the code's. The code's own fits miss Liu's Figs. 2c-d
  and Extended Data Fig. 5. Three results depend on added inputs (kBT at 310 K,
  the adhesion size, ly).


**Batch 5** (2026-11-21: fibrous matrices and collective migration; Baker 2015,
Cao 2017, Bagchi 2025 with its C++ files): all 38 jobs passed at the first
attempt, $85.70 as recorded (reads $2.6-7.6, audits $1.2-1.9, digitize
$13-17, 14 relation jobs $7.05, 14 validation jobs $10.59); about two hours.
Bagchi's code is kept without the Chaste framework (400 MB), so it is read,
not built. What does not agree (not yet reviewed by a person):

- **Cao 2017 against Baker 2015:** the planned cross-paper test could not be
  entered. The model Cao says predicts Baker's adhesion sizes is a COMSOL model
  that cannot be run; its bars exist only as a figure reading. Table S1 gives
  alpha and beta in Pa where Eq. S1 needs an inverse stress; the stable sizes
  of Fig. 5A at 7.5 and 12.5 kPa come out low unless the nucleus modulus is
  near the top of its printed range.
- **Baker 2015:** the printed membrane equation for indentation gives forces 20
  to 300 times smaller than Supp. Fig. 2k plots; the Methods and Fig. 2c
  disagree on the stiff gel's light dose; the DexMA concentration is g/ml in
  one place and mg/ml in another.
- **Bagchi 2025:** the cell spring profile of Eq. 11 with the tabulated
  parameters is about 81 times the plotted one (Figs. 8k, 9a), and the damping
  profile rises about nine times more than plotted; Eq. 11 gives a negative
  spring at the centre for the disconnected set; Eq. 13 as printed gives
  negative probabilities; one table entry is 10^-711. Results and Methods
  disagree on gel stiffness and alignment time.
- **Bagchi's code:** every driver exits before the simulation starts (an
  exit(0) left in for plotting), so as released it simulates nothing. The
  spring factor is 100 where the tables print 1,000 and 10,000; two versions
  run 5 cell nodes where the paper plots 36.

**Batch 6** (2026-11-22: the first 3D measurements; Mekhdjian 2017, Owen
2017): all 50 jobs passed at the first attempt, $81.76 as recorded (reads
$1.4-5.7, audits $1.4-1.7, digitize $12-18, 22 relation jobs $19.04, 22
validation jobs $23.14); a usage limit paused it twice. What does not agree
(not yet reviewed by a person):

- **2D clutch models against Owen's 3D speeds:** the clutch models of Chan
  2008, Bangasser 2013 (both), Elosegui-Artola 2016 and Mekhdjian 2017, run
  with their own parameters at the fibrin gel's bulk stiffness, give actin
  moving past its adhesion at 50-95 nm/s. Owen measures 58 ± 3.1 nm/min
  (about 1 nm/s) and an elongation rate of 0-3 nm/s: all 13 validations miss,
  by 20 to 90 times. None of those parameter sets is for fibroblasts in fibrin,
  so this says the 2D calibrations do not carry over, not that the mechanism
  fails; Owen's own reading is many more clutches per motor.
- **Owen 2017:** its own one-spring clutch model (eqn. 13) gives 1.7 nm/s,
  inside the 0-3 nm/s range but with generic inputs and a free force
  sensitivity, so it tests only the order of magnitude; its 220 nm/s case
  passes through a pole (negative bound clutches). The printed bending ratio
  κ ≈ 2.4 x 10^-6 does not follow from the printed inputs (about 1,700 times
  off); the fibre-network simulation cannot be rerun; the clutch model uses
  1 pN/nm while the network gives nodes up to about 24 nN/um. The claim of no
  continuous rearward flow rests on direction plots, not a tested number.
- **Mekhdjian 2017:** the adhesion radius that sets every model axis is not
  printed (550 nm inferred); the reinforced curves of Fig. S4c come out
  lower than plotted with the stated inputs; the text puts the TGFβ optimum at
  about 10 kPa where Fig. 5c peaks near 1-2 kPa; plotted total forces are 2-3
  times stress times area, against the legend; Eq. 8 mixes a length with a
  rate. Its model could not be tested against Chan's or Bangasser's data:
  every parameter set is for MCF10A cells.

**Batch 7** (2026-11-26: the bond theory beneath the clutch; Dembo 1988,
Evans & Ritchie 1997, Evans 2004, Pereverzev 2005): all 58 jobs passed at
the first attempt, $117.17 as recorded (reads $3.6-12.3, audits $1.0-1.8,
digitize $1.4-19.8, 23 relation jobs $13.80, 23 validation jobs $18.19).
What it shows (not yet reviewed by a person):

- **Where the corpus's off-rate laws come from:** the catch-slip law of
  Bangasser 2013 (Eq. 9) is Pereverzev 2005's two-pathway lifetime (Eq. 6)
  to machine precision, and so is Kong 2009's series-bond form; it reduces to
  Bell's law, Evans & Ritchie's sharp-barrier rate and Dembo's slip rate as its
  catch term goes to zero. Dembo's reverse rate is Bell's. Evans 2004's
  two-pathway rate matches Bell's lifetime where one pathway dominates.
- **Pereverzev 2005:** with Table 1's parameters at 300 K the rupture-force
  peak at 1400 pN/s is 105 pN against about 101 pN plotted in Fig. 5C and 5F;
  the Fig. 5 two-well off rate as printed lists five parameters and uses four,
  and with it the rupture-force peaks come out at 0-35 pN against 64-101 pN
  plotted; with the caption corrected they agree or come close. Its stated "same as" between its
  two-well rate and Evans 2004's two-pathway rate fails (they differ by about
  99%). kT is never stated; the printed critical forces need 299-300.5 K.
  Its Eq. 18 misses a lifetime read from Evans 2004's Fig. 5B (0.07-0.24 s
  computed against 0.28 s).
- **Evans 2004:** the Supporting Text defines the switch force as D x12/kBT
  (a 1/force) where the main text has kBT/Δx12; the Fig. 2 legend gives
  failure rates in pN/s; with the printed PSGL-1 midpoints its own equation
  keeps the most frequent rupture force at zero until about 650 pN/s, where
  the paper reports the jump at about 300 pN/s. The lifetimes it cites from
  Marshall for sPSGL-1 and PSGL-1 are missed by 9-34%.
- **Evans & Ritchie 1997:** the theory curves of Figs. 6-8 need the
  intrinsic repulsion fi in the off rate, which is given only in words; with
  the record's reading, f + fi, the Fig. 6A curve comes out close but the
  Fig. 7A and 8A curves are shifted by 1-2.5 units of ln(loading rate). kBT is not stated; one Fig. 10 check depends on 4.1
  rather than 4.0 pN nm.
- **Dembo 1988** (a scanned paper): 20 of 23 reproductions agree. The energy
  per lectin molecule is printed as 0.25-0.30 x 10^-4 erg, about ten orders
  of magnitude above what Eq. 26 gives with K_eq ≈ 0.1 (probably a misprinted
  exponent); the maximum-likelihood p1 is the upper end of its own 90%
  interval; Eq. 19 as printed gives catch-bond lifetimes far short of the
  claimed "age of the universe"; "β much less than one" fails at one corner
  of Table 1.

**Batch 8** (2026-11-26: clutches on viscous, plastic and nanopatterned
substrates; Oria 2017, Bennett 2018, Nam 2016, Grolman 2020,
Barcelona-Estaje 2024 and its source data): all 86 jobs passed, $179.96 as
recorded (reads $0.6-18.0, audits $0.7-1.4, digitize $4.4-14.5, 35 relation
jobs $25.40, 35 validation jobs $31.11); a usage limit paused it once and
four jobs ran again. None of the four clutch papers releases its code, so
every model was rebuilt from the text. What does not agree (not yet
reviewed by a person):

- **Reinforcement that cannot fire:** in Bennett 2018 and Barcelona-Estaje
  2024 the force on one clutch, by the printed force balance and parameters,
  stays below the printed 90 pN reinforcement threshold over the viscosities
  modelled (11 pN at 10^-4 N s/m in Bennett), yet both papers put adhesion
  growth by reinforcement at about 10^-4 N s/m. Either the threshold, the
  force sharing or the rule differs from what is printed.
- **Bennett 2018:** Eq. 1 at the 37 °C of the measurements gives membrane
  viscosities 0.88 times the printed ones for both lipids (the printed values
  match 0 °C). The rebuilt model follows the Fig. 4B line from 2 x 10^-5 to
  10^-3 N s/m but not above (64 against 19 nm/s at 5 x 10^-3). The SI cites
  references by numbers that do not fit the article's list.
- **Barcelona-Estaje 2024:** the cadherin off rate, 188 in Supplementary
  Table 1, reads as 188 times the catch-bond curve or (with the legend) 188
  times the integrin rate; the second matches the plots better. The plotted
  high-HAVDI flows depend on the 5 ms time step. The model's low-HAVDI
  ligand ratio is 1:1 where the experiment's is 10:1. Two sample sizes in the
  legends differ from the source data (Fig. 1f: 45 against 44 values;
  Fig. 3d: 25 against 15).
- **Oria 2017:** rebuilt from the Methods' words, its model reproduces none
  of the plotted model curves (e.g. traction 122 against 74 Pa, flow 39
  against 59 nm/s at 0.5 kPa). The printed ligand force equation gives a
  ligand a negative stiffness for every printed klink/ksub; Extended Data
  Table 1 gives no clutch stiffness and cites a review for the off rate where
  the Methods cite Kong 2009. Chan 2008 with its own parameters gives Oria's
  flows at 83-107 nm/s against 40-57 measured.
- **Grolman 2020:** no parameter of its clutch model is printed; the update
  it shows for its "kinetic Monte Carlo" model is deterministic; the
  substrate element is described three different ways; the intermediate
  modulus is 3.6 kPa in four places and 3.4 kPa in one.
- **Nam 2016:** no fitted parameter is printed; Eq. 5 has the wrong units
  unless N = 1; Supp. Fig. S3's time axes are labelled stress; for collagen,
  agarose and alginate the plotted model curves are not fits to the plotted
  data, and a Norton-Hoff fit to the collagen data gives N about 3.0 against
  about 2.1 for the paper's curve.

**Batch 9** (2026-11-28: single-molecule and cell measurements beneath the
clutch parameters; Yao 2014, Yao 2016 and its MATLAB code, Huang 2017,
Chen 2012, Ghibaudo 2008, Thievessen 2013): all 119 jobs passed, $192.86 as
recorded (reads $0.9-12.7, audits $1.0-2.2, digitize $1.7-17.7, 50 relation
jobs $32.75, 50 validation jobs $46.23). The disk filled once and a usage
limit paused it once; the interrupted jobs ran again. The kinetic laws relate
as expected: the Bell rates of Yao 2016, Huang 2017 and Chen 2012 are the same
as Bell 1978 and Evans & Ritchie 1997, and Huang's two-state catch bond
reduces to Bell and approximates Pereverzev's and Bangasser's. What does not
agree (not yet reviewed by a person):

- **Clutch models against pillar forces:** run on Ghibaudo 2008's pillar
  stiffnesses (1-130 nN/um), the clutch models of Chan 2008, Bangasser 2013,
  Alonso-Matilla 2023 and Mekhdjian 2017 give a nearly flat mean force of
  0.01-0.26 nN per pillar, where fibroblasts pull 3-11 nN, rising with
  stiffness. Each model is one adhesion with its own clutch number, so this
  is as much a question of scale as of the model.
- **Clutch models against actin flow:** Elosegui-Artola 2016's talin model
  gives 2.4 um/min on a rigid substrate against Thievessen 2013's measured
  0.46 (control) and 5.8 against 1.09 (vinculin knockout): the right
  direction, about five times too fast.
- **Yao 2016:** the refolding law is printed with no kBT in the exponent;
  the released code divides by kBT, and only that version follows the
  plotted Fig. 5e lines (within a factor of 1.6 for most domains, against
  one to twenty orders of magnitude as printed). The R7-R8 contour length is
  118.4 nm in the table and 91.6 nm in the code; the plotted line follows the
  code. The code's hold force in Fig. 6b is 6.3-6.4 pN against 5.6 ± 0.6.
- **Yao 2014 against Yao 2016:** the same R3 unfolding distance is 7.3 nm in
  Yao 2014 (7.2 refitted) and 5.7 ± 0.3 nm in Yao 2016, which cites Yao 2014
  without remarking on it.
- **Huang 2017:** Table 1's model gives a weak-state fraction of 88% (printed
  90%), a peak lifetime of 10.3 s (printed 12 s) and a peak ratio of 12
  (printed 10); the Fig. S4 fits at 6 pN differ from the Table 1 model by
  15-40%.
- **Chen 2012:** the binomial SEMs of Fig. 2 imply 590-5,000 measurements,
  against the caption's 70-300; three of the Fig. 6 Bell fits and two mean lifetimes do not reproduce.
- **Ghibaudo 2008:** Eq. 6 gives 153 and 93 kPa for the printed 150 and 90
  (rounded); the 130 nN/um force is 10.9 ± 0.4 nN on one page and ± 2.4 on
  the next.
- **Thievessen 2013:** the nascent-adhesion fractions of Fig. S4C sum to
  56% and 29% against Fig. 5D's 63% and 44%.

**Batch 10** (2026-11-29: independent analytical and stochastic clutch
formulations; Macdonald 2008, Li 2010, Sabass 2010, Novikova 2013, Sens 2013
and Sens 2020): all 136 jobs passed, $193.61 as recorded (reads $3.2-10.0,
audits $0.9-3.7, digitize $1.5-14.6, 59 relation jobs $43.11, 59 validation
jobs $45.44). Novikova 2013's Supporting Material was not available, so only
the article was read; Sens 2013 was read from its arXiv version
(1310.8165v1). The formulations relate cleanly: Sabass 2010's mean-field
friction law, Sens 2013's Eq. 6 and Alonso-Matilla 2023's rigid,
high-motor limit are the same function; Li 2010's two-pathway law, Novikova
2013's Eq. 1 and Sens 2020's catch bond are Bangasser 2013's Eq. 9; every
Bell rate here is Bell 1978's. What does not agree (not yet reviewed by a
person):

- **Li 2010:** with the printed friction coefficient (10 N s/m) unbound
  receptors relax at about 0.001 nm/s, and every steady-state result (Figs.
  2B-5, the 25% maximum bound fraction) is missed by two to four orders of
  magnitude; a value near 1e-5 N s/m gives the plotted size. The substrate
  stiffness estimate (1 kPa x 0.4 nm) is 4e-4 pN/nm, not the printed 1
  pN/nm. Fig. 2's dashed curve matches Fig. 4(B)'s kb = 0.5 curve, not the
  stated kb = 0.1.
- **Sens 2013:** Eq. 4 with the printed typical values gives F_max = 289 pN
  against the printed 200 (the exact Eq. 6 gives 212). Its optimal speed,
  93 nm/s, is about nine times Gardel 2008's measured 8-12 nm/s.
- **Sens 2020:** Table S1's D = k/zeta is 5-10 um^2/s from its own k and
  zeta (printed 1), and alpha_0 k_off is 10 Pa (printed 20); the clutch
  spring is 0.5 pN/nm, cited to Chan 2008, which prints 5. Eq. S24 has lost
  a factor 1/2: Fig. S6c follows half of it. The SI's maximum friction force
  uses W(r_on) where Sens 2013 and Fig. S6b have W(r_on/e).
- **Macdonald 2008:** the binding-cleft length gamma and the total actin
  concentration are not given; the Fig. 6 and 7 curves are missed with the
  values the reader chose, and the verdicts change when those are changed,
  so these are not counted against the paper.
- **Novikova 2013:** the Fig. 5 lifetimes are 5-8% below the plotted points;
  Fig. 9's verdicts depend on three inputs the article does not give.
- **Sabass 2010:** one of eleven points of Fig. 2(b) is 5% off; the rest
  reproduce.

**Batch 11** (2026-11-30: durotaxis, stress fibres and adhesion size;
Sunyer 2016, Walcott 2010, Harland 2011, Novikova 2017, Cao 2015 and MacKay
2019): all 104 jobs passed, $174.72 as recorded (reads $4.5-6.4, audits
$1.2-1.8, digitize $3.3-17.2, 43 relation jobs $28.86, 43 validation jobs
$36.83). Novikova 2017 was read with its erratum (2018), which withdraws Eq.
5; its Supplemental Material was not available. Most older papers' PDFs
were not at hand for this batch, so relation and validation jobs read their
records. Sunyer 2016's Eq. 12 is Novikova 2013's Eq. 1 and Bangasser 2013's
Eq. 9; MacKay 2019's bond lifetime reduces to Bell 1978's and Erdmann 2004's.
What does not agree (not yet reviewed by a person):

- **Sunyer 2016:** Eq. 7 with the tables' own values gives an initial
  modulus of 2.0e8 Pa, not the printed 3.05e6; the printed value follows
  with a time step of 2 s instead of the tabled 0.03 s. The simulated time is
  360 s in Table S2 against "10 hours" in every result. With the cited
  parameters Eq. 12's lifetime peaks near 16 pN at about 61 s, against Kong
  et al.'s measured 3 s near 30 pN, to which it is cited.
- **MacKay 2019:** Table S3's phi = 0.30 does not follow from its own
  definition and inputs (1.91); kbind = 2.58 1/s is not Kbind/tau = 5.87;
  Eq. 3's linear term lacks a -b Kon that its derivation gives.
- **Walcott 2010:** the SI's 1 < alpha < 0.5 has no solution (0.5 < alpha <
  1 is meant); kappa_c = 0.66 pi R E should be 0.67 with the printed alpha;
  the period sqrt(2 x 2.5^2 L/3) has L inside the root.
- **Harland 2011:** Eq. 8 as printed is not a velocity (3 kbar/C should be
  3/C); Fig. 3 saturates at p_max, not the p_max/2 that Eq. 13 gives; Eq.
  17's placement density integrates to 2.
- **Novikova 2017:** Fig. 4's curves, said to come from Eq. 5, are close to
  the erratum's corrected equations and not to Eq. 5 as printed.
- **Cao 2015:** Eq. 8's substrate displacement has the dimension of a
  length squared; Fig. 3B's force ratio above 1 cannot come from Table 1's
  values; the stiff-matrix length 5.177 um is quoted as 5.1.

**Batch 12** (2026-12-01: glioma migration, durotaxis and viscoelastic
substrates; Klank 2017, Prahl 2018, DuChez 2019, Isomursu 2022, Anderson
2024 and Adebowale 2021): all 122 jobs passed, $301.68 as recorded (reads
$6.7-16.9, audits $1.0-2.7, digitize $2.5-38.0, 52 relation jobs $50.87, 52
validation jobs $49.97). Klank 2017 was read with its published correction;
Anderson 2024's supplement is its figure legends only (the figures were not
at hand). The four pairs with `cms_code` first parked because the released
code was missing from the machine that ran them; they passed once it was
restored and matched its digest. Isomursu
2022's rate laws are those of Bangasser 2017, Klank 2017 and the CMS code;
Anderson 2024's simulator is Bangasser 2017's and Klank 2017's; Adebowale
2021's creep model is Gong 2018's. What does not agree (not yet reviewed by
a person):

- **Klank 2017:** Table S1 gives the clutch on-rate 0.3 1/s with the source
  Chan and Odde 2008, whose Table S1 prints 1 1/s; Fig. 2D's lower axis
  labels lack their minus signs.
- **Prahl 2018:** the microtubule moment 5.8e-31 m^4 is 16 times the polar
  moment of the stated 12 and 25 nm diameters (3.6e-32); it is the formula
  for radii with the diameters put in. Eq. 7 compares a uniform random
  number with sums of rates; Eq. 3 has one parameter but is fitted with two;
  Fig. S4 labels the same simulations nx-link 125 and 250.
- **DuChez 2019:** Eq. 2 gives angles from 0 to 180 degrees only, but the
  polar histograms span 0 to 360.
- **Anderson 2024:** 60 pN s/nm over 20 um is 3 kPa s, not the printed upper
  bound 15; the "65% decrease" in area and "63% decrease" in aspect ratio
  are the knockout-to-control ratios (the plotted decreases are 35-43%);
  Table 1 gives a damping coefficient the unit pN/nm.
- **Adebowale 2021:** Table 3's viscosities with tau = eta/k2 give 1.11 and
  111 s, not the printed 1-100 s; the first equation of SI Step 4 has the
  right end's clutches on both sides, which forces zero migration speed.

Findings:

1. **Bell 1978, Table 2 (p. 6):** log t at 4 x 10^-6 dyne is printed -14.7; Eq. 17
   and both forms of Eq. 22 give -4.7. The other rows reproduce.
2. **Erdmann & Schwarz 2004 (p. 3):** both printed lists of decay rates for
   N0 = 2, 5, 10, 15 match Eq. 5 and the master equation only in reverse order.
3. **Chan & Odde 2008 (SOM):** the simulated retrograde flow on soft substrates
   depends on the time step. At the paper's 5 ms it is 75.7 nm/s, matching the
   measured 78 ± 4 nm/s on 260 Pa gels; refined, it settles near 46.6 nm/s,
   which does not match. On stiff gels it holds at any step. This rests on the
   stepping rules the paper leaves partly unstated (recorded as q_binding_rule).
   With five seeds per point: 77.0 ± 0.8 at 5 ms (reproduced) and 45.0 ± 1.2
   refined (not reproduced), so the step dependence is not sampling noise.
4. **Sensitivities:** Bell's critical-force row depends on an unstated K N2;
   Chan's soft-gel validation depends on how the fit length enters Eq. 13.

5. **Chan & Odde 2008, measured data (Fig. 3D):** the six measured flow
   means with their SEM bars, read from the figure, against the model at the
   paper's settings: reproduced at 0.26, 0.73, 24 and 57 kPa; close at
   1.07 kPa (77.3 against 85.2 ± 2.4 nm/s); not reproduced at 1.30 kPa (81.0
   against 102 [97.3, 106.3] nm/s), the point where the paper's measured flow rises
   sharply and the model's has not yet. Fig. S8C (control and GFP-actin flow,
   error bars of unstated kind) is close for GFP-actin; the control on
   260 Pa is not reproduced.
6. **Chan & Odde 2008, figures against text:** the Fig. 3C bars come in
   multiples of 1/95, which ties n = 95 to the 260 Pa gel and leaves only the
   caption's "stiff"/"soft" swapped (q_fig3c_counts); Fig. S8C's GFP-actin
   260 Pa data (n = 77, ~84 nm/s) are not the Fig. 3C data (n = 95,
   78 ± 4 nm/s) and the paper does not say how they relate
   (q_figS8C_vs_fig3); failure frequency is said to rise "as predicted by the
   model" but no simulated failure rate is shown (q_failure_frequency_model).
7. **Re-reading by code** settled three of Erdmann's four "close" figure
   points as reading error at 300 dpi (Fig. 3(d)'s log N = 1 was placed 19 px
   off); Bell's curves moved at most 0.04 log units with intervals about a
   third narrower.

8. **Bangasser et al. 2013:** 175 comparisons reproduce, 11 are close, 13 are
   not reproduced (before rounded inputs, v0.9: 146, 37 and 16). Eq. 10 with the base parameter set gives a binding time
   about twice the dashed line of Fig. 6D (q_tbinding), the line on which the
   paper's explanation of the optimal stiffness rests. Four sensitivity
   products of Fig. 5C differ in the last digit from S x R (-0.75 printed,
   -0.732 computed). At the softest substrate (0.01 pN/nm) the simulated flow
   is about 10 nm/s in Figs. 2C and 3A where the figures read near zero.
   Smaller slips: the right axis of Fig. 6B is labelled nm/s for a spring
   constant, and the text lists nc among the motor parameters.

9. **Andreu et al. 2021, Supplementary Table 4:** prints the substrate spring
   constant as 1 µN/nm; the released code uses 1e-3 N/m (1 pN/nm), a millionfold
   less. With the printed value the model's Fig. 2e lines are flat (not
   reproduced); with the code's value they reproduce (q_ksub_unit).
10. **Andreu et al. 2021, code against paper:** every other parameter the paper
   prints agrees with the code. The code has what the paper does not state:
   talin refolding, active although a comment says it was not considered; a
   scaling of the model to the experiments (bl = 1.2, sc = 1.4); the catch- and
   slip-bond coefficients; and the rate tables' grids and cut-off. One script does
   not run as released (its rate lines are commented out). A Python port of the
   rate-table script reproduces the shipped tables; the port of the clutch model
   reproduces the paper's four Fig. 2e model curves; the paper's Methods model
   approximates the code only to 4.1%.

Chan's simulated curves read from Figs. 1D, 3D and S1 are mostly "not
reproduced": across 135 points the median gap is 3.6%, against a median
sampling error (2 SE) of 0.7% and reading half-width of 0.5%. The shapes
match; the levels sit a few percent apart. The printed curves are themselves
single noisy runs of unknown length and seed, and that noise is not in the
printed side's interval (see Known limits), so these are not yet findings.

ModelAtlas: Bell's loaded off-rate, Erdmann's single-bond rate and Chan's
clutch off-rate verify as one family; Bell's and Erdmann's critical-force
formulas verify as another. Erdmann's statement that its model is "a
stochastic version of the Bell model" is tested as an approximation and is
not verified within the stated 10% (the error reaches 63%). Bangasser's
catch-slip law reduces to Bell's, Chan's and Erdmann's slip-bond rates as the
catch term vanishes, and Erdmann's lifetime without rebinding reduces to
Bangasser's binding time (all verified). Bangasser's statement that its exact
simulation is "qualitatively similar" to Chan's fixed-step one is tested as an
approximation within a 10% tolerance the relator chose, and is not verified
(the paper itself says the shapes differ).

## The cardio corpus (v0.9-0.10)

A second review, kept as a corpus of its own in `corpora/cardio/`: 0D
(lumped-parameter) and 1D models of the cardiovascular system, from the heart
and the large arteries to the viscosity of blood in microvessels. Its overview
is published in `site/cardio/`.

Twenty-nine sources: 21 articles, two thesis chapters (Shi 2013, chapters 2 and
5), and six releases of code or data (four CellML models, the code of Smith
2004 as CellML, and the Boileau 2015 benchmark waveforms). All were read,
audited, figure-read, related and validated by agents in five batches. The
ledger (`corpora/cardio/completed.yaml`) lists 231 passed jobs: 29 read,
23 audit, 23 digitize, 78 relate and 78 validate. Recorded cost: $433.94
(read $123.44, audit $32.94, digitize $163.25, relate $55.92, validate
$58.39), about $14 a paper for reading, auditing and figures.

A sixth batch (coronary) added ten sources: Spaan 1981 (the intramyocardial
pump), Chilian 1986 (microvascular pressures in the beating heart), Kassab 1993
(pig coronary morphometry), Kim 2010 (coronary outflow boundary conditions),
Mynard 2014 and 2015 (a validated left coronary model; the whole adult
circulation in 1D), Schwarz 2020 (a human left coronary tree), and the released
data of Mynard 2014, Mynard 2015 and Schwarz 2020 (without the network file of
Schwarz 2020, which was too large to upload).

Three more batches followed (v0.10):

- **Batch 7, SimVascular codes and grown trees:** Menon 2025 and Yong 2025
  (0D closed-loop and coronary models), Sexton 2025 and the released
  svVascularize code (vascular trees grown by optimization, set against the
  human tree of Schwarz 2020 and the pig trees of Kassab 1993), and the
  released svZeroDSolver.
- **Batch 8, the 1D solver:** Wan 2002 and the released svOneDSolver, built and
  run on the 1D benchmarks of Boileau 2015 against its released 3D reference
  solutions. The paper's own formulation cannot be run with a resistance
  outlet in the release (it divides by a value the code never sets).
- **Batch 9, human coronary measurements:** Davies 2006, pressure and Doppler
  velocity in the left coronary arteries of 20 people, analysed by wave
  intensity. No model in the corpus predicts what it measured (the models
  that compute coronary wave intensity cannot be run, and the others give
  flow, not velocity); each pair says why. With curve ports, the paper's
  wave intensity analysis is rebuilt from its own plotted pressure and
  velocity traces and compared with its plotted wave intensities.

- **Batch 10, human capillaries:** Kaneko 2011 (one human capillary bed
  rebuilt in 3D from serial sections), Rakusan 1992 (capillary density and
  domain radius from infancy to adulthood, with and without pressure
  overload), Campbell 2011 (capillary length density and diffusion radius
  in men and women with coronary artery disease), Mohammed 2015 (capillary
  density in heart failure with preserved ejection fraction, from autopsy)
  and Vink 2024 (myocardial blood volume, CFR and hyperemic microvascular
  resistance in people with angina and non-obstructed coronary arteries,
  with its supplement). Their values are related to each other and to
  Kassab 1993, Schwarz 2020 and the coronary models.
- **Batch 11, an engineered microvascular network:** Pandian 2025
  (self-assembled human vessel networks in fibrin on a chip, segmented from
  confocal stacks and simulated with porous-wall CFD, with its supplement)
  and its released code (the MATLAB segmentation and COMSOL export, with one
  control stack and the network it exported). The figure pass rebuilds the
  paper's R2 values and permeability bars from its plotted points; the code's
  sample network has a median diameter of 28 um, inside the printed 20-40 um,
  and two of the code's choices differ from the paper's text. The printed
  fibrin permeability does not follow from the paper's own formula.
- **Batch 12, invasive indices of coronary microvascular function:**
  Fearon 2003 (the index of microcirculatory resistance, IMR, from a
  pressure wire and thermodilution, tested in pigs) and De Bruyne 2021
  (microvascular resistance reserve, MRR, from continuous thermodilution,
  with its supplement). Both indices are related to Spaan 1981, Chilian
  1986, Kassab 1993 and the coronary models of Mynard 2014 and 2015. 26
  jobs passed, $39.72 recorded; the pair with Yong 2025 is parked because
  the released svZeroDSolver, which Yong's results are computed with, was
  not on the machine that ran it. What does not agree (not yet reviewed by
  a person): De Bruyne 2021's Central Illustration prints MRR 2.62 where all
  four printed forms of MRR give 2.77-2.78 (2.62 is CFR x Pa,rest/Pa,hyper
  without the division by FFR); its text gives r = 0.88 with the 95% CI of
  r = 0.86 and, for MRR against CFR, r = 0.68 with the CI of r = 0.88.
  Fearon 2003's subgroup means and SDs do not pool to its printed group
  values (an SD of 3.8 U where about 13.8 would be needed), and its
  resistance unit is printed inverted.
- **Batch 13, coronary microvascular function in patients:** Meuwissen
  2001 (FFR, flow velocity reserve and hyperemic stenosis and microvascular
  resistance in intermediate lesions), Xaplanteris 2018 (absolute flow and
  microvascular resistance by continuous thermodilution), Morris 2021
  (absolute flow and resistance from angiography-based CFD with a pressure
  wire, with its supplement), Kobayashi 2015 (IMR, CFR and FFR in women and
  men with angina and no obstructive disease) and Rahman 2019 (CFR and
  resistance at rest, under adenosine and during exercise, with wave
  intensity and its supplement). Their indices are written as models and
  related to Fearon 2003 and De Bruyne 2021. All 65 jobs passed, $109.86
  recorded. What does not agree (not yet reviewed by a person):
  Xaplanteris 2018's Fig. 1 inset inverts the temperature ratio (as printed
  it gives about 3 mL/min, not the displayed 146), Table 2's 11 (18%) and 12
  (20%) of 80 are 14% and 15%, and the Bland-Altman SD of Pd/Pa, 0.67, is
  ten times what Fig. 4 draws; Morris 2021's resistances are printed in
  mmHg s/mL but are mmHg min/mL (60 times smaller), and several Table 1 cases
  share identical pressure sets; Rahman 2019's resting resistance of
  structural disease (6.9) less its hyperemic value (3.1) is 3.8, not the
  printed mean reduction 3.2, and two Table 1 counts stand in each other's
  columns; Meuwissen 2001's aortic pressures in the Results and the Table
  look swapped between groups; units of resistance printed with the wrong
  exponent recur in three of the papers.
- **Batch 14, microvascular and coronary structure and regulation**
  (2026-12-02): Dodge 1992 (normal human coronary lumen diameters by
  angiography), Kassab 1994 (pig coronary capillary network; a scan read from
  its page images), Pries 2001 (structural adaptation of microvascular
  networks), Cornelissen 2002 (myogenic, flow-dependent and metabolic control
  in a coronary arterial tree), Secomb 2004 (Green's function oxygen
  transport), Carlson 2008 (autoregulation) and Fry 2013 (capillary
  recruitment). Related to Pries 1990/1992/2005, Chilian 1986, Kassab 1993,
  Spaan 1981, Rakusan 1992, Schwarz 2020 and Mynard 2014. All 88 jobs passed,
  $136.23 recorded (read $35.90, audit $9.55, digitize $45.78, relate $18.45,
  validate $26.55). What does not agree (checked against the PDFs, not yet
  reviewed by a person): Dodge 1992 prints the LM middle segment of
  small-RCA-dominant men as 4.6±0.7 mm in Table 2 and 4.6±0.5 mm in Table 6;
  Kassab 1994's text gives 0.40 capillaries where Table 3 has 0.040±0.028;
  Cornelissen 2002 says a 10% smaller diameter raises resistance by 40%, where
  the inverse fourth power it invokes gives 52%, and its Eq. 2 prints the
  plasma viscosity 1.6e-3 inside the bracket, which makes the viscosity
  negative (corrected variants follow Pries et al.). The agents also flag
  Cornelissen's Eq. A3 sign and Eq. A4 offset against its Fig. 12, Carlson
  2008's C'tone sign and units, Pries 2001's PO2,ref and Fry 2013's Eq. 8
  (not checked here).
- **Batch 15, measuring myocardial perfusion and microvascular resistance**
  (2026-12-03): Vogel 2005 (absolute perfusion by contrast echocardiography,
  with its online appendix), Lortie 2007 (82Rb PET), Kellman 2017 (perfusion
  CMR), Nickander 2020 (sex differences in perfusion and blood volume by CMR)
  and Taylor 2023 (sex differences in CFD microvascular resistance, with its
  supplementary figure). Related to Vink 2024, Xaplanteris 2018, Morris 2021,
  Rahman 2019 and Kobayashi 2015. All 61 jobs passed, $104.70 recorded (read
  $34.10, audit $6.94, digitize $33.65, relate $11.56, validate $18.45). What
  does not agree (checked, not yet reviewed by a person): Taylor 2023's Table
  2 gives LVSD as 24 (37%) of 109 men and 5 (31%) of 35 women (22% and 14%),
  its Table 3 prints p = 0.920 for z = -0.11 (0.912) and z = 1.78 with p =
  0.0724 (the p of z = 1.80, which the text prints); Nickander 2020's stress
  blood volume of all 41 volunteers, 11.8%, is not the pooled 12.6% (n = 21)
  and 11.5% (n = 20), which give 12.0-12.1% at any rounding; Kellman 2017's
  abstract gives the stress SNR as 17.7 ± 6.6 where the Results give 21.8 ±
  7.6, and prints TE2 = 1.76 us for 1.76 ms; Vogel 2005's abstract gives
  stenoses up to 89%, its Table 2 up to 86%.
- **Batch 16, simulation tools, in silico data and in vitro vessels**
  (2026-12-03): Charlton 2019 (a database of simulated pulse waves over
  virtual subjects aged 25-75), Pfaller 2022 (automated 0D and 1D models
  from 3D models; the arXiv version), Polacheck 2019 (microfabricated vessels
  for permeability, a protocol, with its Supplementary Methods), Rota 2023
  (3D morphology and flow in microvasculature on a chip, with its figures)
  and Mathur 2024 (AngioMT, oxygen transport from 2D images). The released
  code and data of Charlton (pwdb), Polacheck and Mathur are not attached.
  59 jobs passed, $141.83 recorded (read $11.64, audit $5.88, digitize
  $91.00, relate $15.78, validate $17.53; the reads were cut short by
  container restarts and their first attempts are not counted). Six relation
  pairs are parked because the code they need was not on the machine that
  ran them (GitHub downloads were blocked there): Pfaller 2022 with
  svzerod_code, svoned_code, wan2002 and sexton2025, and Polacheck 2019 and
  Rota 2023 with sexton2025. What does not agree (checked, not yet reviewed
  by a person): Charlton 2019's "3% of 25 yr olds to 32% of 75 yr olds" are
  the shares of the 537 implausible subjects (17/537, 171/537), not of each
  age group (2.3% and 23.5%); Mathur 2024 prints the level 2/3 as 0.66, and
  its Rmax with its own D and domain depletes about 3e-11 mol/m3 against a
  KM of 1e-3 mol/m3; Rota 2023's deep-learning bias limits are centred on
  -3.35 and -5.7 um where the biases are printed positive. The agents also
  flag Pfaller 2022's Eq. 14 (sign and an unsquared term, against Eq. 17 and
  svOneDSolver), Polacheck 2019's Eq. S7 factor and device counts in Figs. 9
  and 11, and Mathur 2024's Eq. 9 sign (not checked here).
- **Batch 17, released code and data of Charlton, Mathur and Rota**
  (2026-12-04): the Pulse Wave Database's tables and geometry (pwdb_data;
  from Zenodo, the version not recorded on the copy), the pwdb scripts at
  release v.0.1.1 (pwdb_code), PulseAnalyse v.0.1.1 with the v0.10 the
  database used (pulse_analyse_code), AngioMT (angiomt_code) and muVES
  (muves_code). MATLAB is not installed, so the formulas were ported to
  Python and checked on the released files. 25 jobs passed, $53.54 by the
  run's summary. Reproduced: every mean and SD of Charlton 2019's Table 1,
  at every age, from the released tables, and the 537 implausible subjects
  (so the files are those of the published paper); the Table A2
  coefficients, Eq. 1, the Fig. A2 legends and the 19 Fig. 2 trend lines
  from the input code, which also rebuilds the released configurations to
  their last digit; the three "RMSE" plot titles of Rota 2023, which the
  script computes as mean absolute differences. What does not agree
  (checked, not yet reviewed by a person): the released windkessel
  compliances sum to a tenth of Table 1's PVC; PulseAnalyse v0.10 takes its
  fiducial points from the unfiltered wave, so the filtering the paper
  describes has no effect, and the database's PPG RI is that of the squared
  wave; AngioMT binarizes at 0.1 (paper 0.2), meshes in pixels with SI
  parameters, and has no Michaelis-Menten kinetics; muVES's eccentricity is
  0 for a circle, its tortuosity is the inverse of the paper's definition,
  and its pixel size is 1.6 um against the paper's 0.98 um.
- **Batches 18 and 19, Pfaller 2022 with the SimVascular solvers**
  (2026-12-04): svZeroDSolver and svOneDSolver were restored at their
  recorded commits and built (dependencies cloned with git at the versions
  their CMakeLists pin), and the parked pairs of Pfaller 2022 with
  svzerod_code, svoned_code and wan2002 passed (6 jobs). Two jobs stay
  parked: Pfaller 2022 with sexton2025, whose 81-page PDF (article and
  supplement) cannot be rebuilt byte for byte from its parts (its 94 quotes
  are all on their pages in a rebuilt copy, but a changed file re-reads the
  paper), and the validation of Boileau 2015 with svoned_code, whose gate
  cannot check svoned_code's benchmark validations against boileau_data, a
  third record.
- **Batches 20-22, Sexton 2025 and the data of Schwarz and Mynard read
  again** (2026-12-04/05): the Sexton PDF was rebuilt by joining the article
  and its Supplementary Materials (81 pages; its bytes differ from the first
  copy, its content does not), so the paper was read, audited and digitized
  again and its eight pairs related and validated, including the four that
  had parked. The released data of Schwarz 2020 was restored from the
  complete DataverseNL release (now with 'Topology data.xlsx' and
  termseg_density.xlsx) and Table S1 of Mynard 2014 from the journal's .xls;
  our derived copies (the plain-text copy of the Schwarz data guide, the .xlsx
  of Table S1) cannot be rebuilt byte for byte, so both records were read
  again against new copies (all 49 line citations of the guide corrected) and
  their 26 pairs related and validated again. Every job passed; about $50.

The corpus now has 83 sources and its ledger 858 passed jobs: 83 read,
65 audit, 65 digitize, 323 relate and 322 validate. Recorded cost: $1,468.88
(read $398.97, audit $96.87, digitize $520.04, relate $202.59, validate
$250.41); a job run again replaces its earlier cost in the ledger. With the
released data of Schwarz 2020 restored, the build and `site/cardio/` were run
again after batch 22.

The build (`build/cardio/synthesis.json`):

- 316 relations (237 verified, 25 not verified, 9 refuted, 2 ambiguous,
  43 unverifiable) and 30 families;
- 192 cross-paper runs checked (226 more could not be: 127 mappings that
  cannot be inverted for the inputs, 88 curves not yet carried across
  papers, 11 inversions over 30 s);
- 3040 cited values, 877 of them checked (827 reproduced, 5 close,
  24 not reproduced, 21 without a verdict);
- 397 validations of one paper's models against another paper's
  measurements: 348 tests (48 reproduced, 25 close, 273 not reproduced,
  two without a verdict) and 49 fits (17 reproduced, 4 close). Most measured
  curves are judged point by point at the precision of a figure reading;
- 1016 findings: 769 not reproduced, 145 that depend on an added input,
  56 family conflicts, 24 cited values, six refuted relations, 11 that
  belong to the numerics, five where the reader's model differs;
- 27 corrected variants of misprinted models.

Reproduction across the corpus: 2835 comparisons reproduced, 134 close,
923 not reproduced, 105 without a verdict, with the rounding of printed inputs
taken into account (DECISIONS, Rounded inputs in verdicts).

Corrected variants: Korakianitis and Shi 2006 as printed reproduces 2 of 117
results; its three evidently misprinted equations (an activation that gives
negative elastance, a reverse flow without its sign, a flow driven by the
wrong pressure) are corrected in a variant, which reproduces 21 and is close
on 10 of 246 comparisons, reported apart as "reproduction, corrected". Pries
1990's Eq. 7 has the wrong dimensions as printed; the variant with the factor
(D/(D - W))^4 reproduces all five Fig. 3 curves read.

The overview's seven case studies: Pries 1990's Eq. 7, a coronary tree solved
again, Boileau 2015's tables rebuilt from the released files (one entry of
Table VI: 12.95% printed, 2.95% computed), the human tree of Schwarz 2020
against the other papers, a grown tree against the human tree (Sexton 2025),
the 1D solver against its paper (Wan 2002 and svOneDSolver), and Olufsen's
asymmetry ratio across 1999, 2000 and 2012.
These findings have not yet been reviewed by a person.

## The instabilities corpus

A third review, in `corpora/instabilities/`: geometric instabilities of solids (buckling, wrinkling,
creasing, folding), from the classic surface instability of rubber to growth-driven folding of
tissues. The first batch has three sources: Biot 1963 (surface instability of a compressed rubber
half-space), Richman et al. 1975 (a layered buckling model of brain convolutions, compared with
human anatomy and pathology) and Cerda & Mahadevan 2003 (scaling laws for wrinkling). All 15 jobs
(read, audit and figure pass for each paper; a relation and a validation job for each pair) passed
first time, for $15.67 recorded.

The build: Biot's critical stretches (0.543 in plane strain, 0.444 in uniaxial compression), the
root of his characteristic equation and his critical loads are reproduced by running his equations;
two rows of his Table I are not. Richman's geometric checks are reproduced; its wavelength rests on
an analysis cited as unpublished, so the reader's thin-plate stand-in is marked reconstructed and its
comparisons with Fig. 4 are reported apart (two reader_model_differs findings). Cerda & Mahadevan's
four "~" laws carry an unknown prefactor: their estimates get no verdict and report the prefactor each
value implies (about 1.4 for the apple, 2.3 to 3.9 for Richman's brain measurements). Its equations
are related to each other (verified) and its deep-substrate law to Richman's plate model (same
exponents, verified). 5 findings, 7 relations.

The second batch adds four papers on stiff films on soft substrates: Bowden et al. 1998 (wrinkles in
metal films on PDMS), Stafford et al. 2004 (wrinkle wavelength as a measure of film modulus), Huang et
al. 2005 (wrinkling on substrates of finite depth) and Cao & Hutchinson 2012 (wrinkling with
prestretch). The third adds Tallinen & Biggins 2015 (folding of a growing layer bonded to a substrate
of similar stiffness), the first source on growth rather than applied compression. All 55 jobs passed;
two attempts stopped at the time limit and resumed. $56.70 recorded for the two batches, $72.37 for the
corpus.

The build: Huang's and Cao's closed forms and most of their figure curves are reproduced (40 and 27
values); three of Cao's figure curves are a few percent off. Bowden's, Stafford's and Huang's
stiff-film formula is related to Tallinen's stiff-layer asymptote and to Richman's plate model (the
same law, verified), and to Tallinen's full first-mode solution within 6%. Applied to the brain
measurements Richman quotes (8.5 and 7.5 mm), the stiff-film formula gives 9.4 to 16 mm, depending on
the cortical thickness taken (not reproduced). Tallinen's Biot threshold (gb = 1.839, eta_b = 0.525)
and its Fig. 1 curves are reproduced. Its printed width 7.54h at eta = 4 is reproduced only with the
relaxed thickness h = gz a, not the printed h = a/gz; the Fig. 2(b) curves agree with the same
correction. The thick curves of Fig. 4(d),(e) match neither reading of h. The finite-element results
cannot be rerun (code not released). 21 findings, 42 relations, 7 cross-paper checks.

The fourth batch adds growth-driven patterns outside tissue sheets: Moulton, Goriely & Chirat 2012 (ribs of
seashells from the mantle edge growing as an elastic rod on an elastic foundation), Chirat, Moulton &
Goriely 2013 (the same model for spines) and Radja et al. 2019 (pollen wall patterns as modulated phases on
a sphere). All 31 jobs passed, for $30.02 ($102.39 for the corpus).

The build: Moulton's rib curves in Fig. 5(b),(c) and its threshold line are reproduced; Fig. 5(a) is not
(the printed feedback gain k_phi = 15 gives 20 ribs where the panel shows 23; a trial with 20 reproduces
all 23, so "15" may be a misprint, q_kphi_fig5a), and the verdicts lean on two inputs the paper does not
print. Chirat's energy curve of Fig. 4 is reproduced; its
mode number comes from the reader's linearized rod (one close, one reproduced). Both rod models are the
plate-on-foundation wavelength of huang2005 (same law, verified) and scale as Cerda & Mahadevan's
lambda ~ (B/K)^(1/4) (verified once scales-as no longer needed the two outputs in one unit, DECISIONS).
Radja's likelihood-ratio tests and family counts are reproduced; the average wavelength differences for
spikes and holes (4.6% and 14%) do not follow from the Table 1 rows (10.5% and 18%), and Fig. 5 shows about
195 families where the text says 205. Its physics is phase separation, not buckling: no relation to the
elastic papers was found. 27 findings, 48 relations.

The fifth batch adds creasing and the gut: Hong, Zhao & Suo 2009 (the energy criterion for crease onset),
Trujillo, Kim & Hayward 2008 (creasing of swelling surface-attached gels), Diab et al. 2013 (ruga mechanics),
Wang & Zhao 2014 and 2015 (phase diagrams of wrinkles, creases, folds and delamination) and Shyer et al. 2013
and 2015 (chick and mouse gut villi). It ran seven jobs at a time: all 99 jobs passed on the first attempt in
2.5 hours, for $130.98 ($233.37 for the corpus).

The build: Hong's crease strain 0.35 and its curves are reproduced (8 values), and the relations tie Biot's
threshold to Hong, Diab and Trujillo and the film/substrate laws to Wang & Zhao (30 new relations, most
verified). Trujillo's thickness formula is Hong's gel threshold only within 26%, not the 5% stated (not
verified). Diab's M-point strain 0.272 does not follow from its own Eq. 2.11 (0.456); a corrected Eq. 2.12b
reproduces it. Wang & Zhao 2014's Eq. 5 as printed differs from the Cao & Hutchinson formula it cites by the
constant factor 2^(2/3) (a likely misprint of Lambda = (1 + lambda_p^2)/2), and its wrinkle-crease boundaries
fall with prestretch (1.54, 1.22, 1.14) where the linear analysis it follows gives 1.56 and then a higher
value at lambda_p = 3; its Fig. 14(b) curves are not reproduced for lambda_p > 1 and the paper does not say
how they were computed (q_boundary_prestretch). Shyer 2013's printed stress-free dimensions are consistent
with most of its geometry, but its spot expansion cannot both double the spot diameter and keep the endoderm
area constant, as the supplement says it does (q_area_conservation); its finite-element patterns cannot be
rerun. 34 findings, 78 relations.

The sixth batch adds shells and epithelial folding: Fierling et al. 2022 (Drosophila ventral furrow as buckling
of an active elastic shell, with its released data and Surface Evolver script as fierling_code), Qiu, Hutchinson &
Amir 2022 (Brazier bending instability of rod-shaped bacteria), Haas & Goldstein 2015 and 2021 (Volvox inversion
as shell bending) and Trushko et al. 2020 (an epithelium buckling inside a spherical capsule). It hit a usage
limit and a container restart and resumed after each; all jobs passed, for $92.27 priced (three interrupted
calls never reported their cost; $325.64 for the corpus).

The build: Qiu's critical curvature and torque formulas reproduce (26 values); its Fig. 2(b) crosses fit
alpha = 0.0045, not the caption's 0.005, and the "about 40%" drop in second moment is 30-34% for the printed
cross section. Haas & Goldstein 2021 reproduces (24 values), but its Eqs. 70a,b as printed are not the Eqs. 66
they say they rewrite: the correction terms lack the C h eps^3 and C h^3 eps^3 prefactors (refuted; with them,
the same law), and the Fig. 5 verdicts lean on an input the paper does not print. Three curves of Haas &
Goldstein 2015's Fig. 3(g),(h) are not reproduced at the larger invagination widths. Fierling's SI prestress
formula has the opposite sign to its released code and Figs. 2c and S1f, which the code reproduces (the
released numbers are used as data, and the simulation itself, weeks of Surface Evolver, is not rerun).
Trushko's capsule spring constant from Eq. S36 is about twice the measured one, its Eq. S18 fold amplitude lies
four times below its own numerics, and its friction force differs tenfold between text and Section 8. 43
findings, 99 relations (21 new: 18 verified, 2 refuted, 1 not verified).

The seventh batch was chosen to test open questions: Cao & Hutchinson 2012 (Proc R Soc A, record cao2011:
wrinkles to creases and imperfection sensitivity), Jin et al. 2015 (wrinkle and crease bifurcation diagrams
of bilayers), Hohn et al. 2015 (measured Volvox inversion, the data of the Haas models) and Savin et al. 2011
(gut looping). All 72 jobs passed, for $112.45 ($438.09 for the corpus).

The build: the new papers tie into the film/substrate laws (38 new relations; 33 verified). Jin's
wrinkle-crease boundary Gf/Gs = 1.65 does not follow from its own appendix equations, which give 1.54,
the value wang2014 prints without prestretch (q_boundary_165); two papers with the same definition print
different boundaries. Neither cao2011 nor jin2015 treats a prestretched substrate, so wang2014's falling
boundary with prestretch (q_boundary_prestretch) remains open, and neither holds a measurement that tests
wang2014. Jin's wavelengths do not scale as Stafford's and Cerda's stiff-film laws at moderate modulus ratios
(4 scales-as relations not verified), as expected outside the stiff-film limit. Cao & Hutchinson's
imperfection coefficient 17.84 does not follow from its Eq. 3.13 (9.7); a corrected form reproduces it.
Savin's scaling laws hold against its measurements (37 consistency checks reproduced); two printed values
(the tube bending stiffness 5e-11 and the upper end of a force range, 1) do not follow from its inputs.
Hohn's shell model is not runnable (the minimization is not given), so its shapes do not yet test the
Haas models. 59 findings, 137 relations.

The eighth batch (2026-12-16) adds ten papers in three groups. Thermal post-buckling of rods and
columns: Li & Cheng 2000 (shooting solutions for heated rods), Rao & Raju 2002 (an intuitive
Rayleigh-Ritz method), Solano & Vaz 2006 (elliptic-integral solutions with end springs) and Gupta et
al. 2009 (finite elements against the intuitive method, with shear). Film/substrate wrinkling:
Hutchinson 2013 (nonlinear substrate elasticity and post-bifurcation), Javili & Bakiler 2019 (a
displacement-based derivation) and Shen et al. 2024 (growing bilayers of similar moduli). Viscous
dynamics: Gosselin et al. 2014 (a beam extruded into viscous fluid), Wang et al. 2023 (wrinkling and
coarsening of floating sheets) and Draux et al. 2026 (an arXiv preprint on the same). Rao's first page
begins with the end of an unrelated note, which the reader skipped; Gosselin, Wang 2023, Shen and Draux
have no supplement. All 132 jobs passed, for $187.28 recorded (read $52.49, audit $11.58, figure pass
$54.50, relate $37.80, validate $30.91; one interrupted call never reported its cost; $625.37 for the
corpus). The run went through three container restarts and resumed after each.

The build was run with every source of the corpus present, so it also applies the batch 2 fit rule
here (8 of 13 fits now report residuals only). 96 relations touch the new papers: 81 verified, 9 not
verified, 4 ambiguous, 1 refuted, 1 unverifiable. The four rod papers reduce to the same Euler loads
(pi^2 and 4 pi^2) and approximate one another's post-buckling curves. Hutchinson's post-bifurcation analysis is the same
wrinkling onset as Cao 2012, Wang & Zhao 2014 and Jin 2015 (ambiguous only at a few of 40 points), and
Javili's and Shen's wrinkling conditions reduce to Huang's, Cao's and Tallinen's. Draux's static
wavelength scales as Cerda & Mahadevan's law and Wang 2023's; its scaling in muV differs from Wang
2023's by a log-slope of up to 0.17 (not verified). 156 findings, 233 relations, 59 cross-paper checks
for the corpus.

What does not agree (not yet reviewed by a person; the 24 possible errors were recomputed
independently: 17 hold, 6 are wording, 1 does not hold):

- li2000: the legends of Figs. 3 and 4 swap the simply supported and clamped curves (the dashed curves
  leave the axis at pi^2, the solid at 4 pi^2), so twelve figure curves are not reproduced as labelled;
  Tables 1 and 2 agree to the third digit. Its Fig. 2(b) labels, flagged by the reader, are correct
  values at m = 0.5, 1.0, 1.5 (does not hold).
- rao2002: gamma for the pinned-clamped column is printed 0.1504; its own Eqs. 18-19 give 0.150454.
- solano2006: one Fig. 7 label (k_s = 500, lambda = 50) reads 59.76 where Eq. 19 gives 59.66; every
  other label pair differs by exactly 750. The text's c = sin(beta) is a slip for sin(beta/2) (wording).
- gupta2009: Table 9 leaves theta(0) = 0 out of the C-G1 clamped end, and as printed the formulation
  gives a much lower load than Table 10; Eq. 15 lacks a factor L^2 (harmless only with L = 1). Its
  iteration counts are not reproduced (the convergence test is not given).
- hutchinson2013: eps_Biot = 0.458 does not follow from r_Biot = 3.383 (0.456); the printed K of
  Eq. 2.17 has the wrong sign for case 1 and, for case 2, a sign slip and D12/D22 for D12/D11 (Fig. 3
  plots the slipped forms); the closing formula for b is twice what its own expansion gives (a halved
  variant reproduces Fig. 6); Fig. 8 draws the Biot and crease marks 1-2% low. Two notational slips in
  the appendix (wording).
- gosselin2014: the trichocyst Reynolds number Re_d uses the radius where Re_d is defined with the
  diameter (2.6e-3 printed, 5.2e-3 with the diameter); the simulated force peaks are not reproduced, and
  the force does not converge in time step.
- javili2019: the Airy shear stress carries a factor 2 (Eqs. 6, 9, 54, 57, 58), Note 1's plane-stress
  substitution loses a factor 2 (it gives the limit 3/2, not Eq. 39's 8/5), and Eq. 58's shear strain
  has the wrong sign. Its closed forms all reproduce; the factor-2 relation and the refuted
  plane-strain/plane-stress relation record the slips.
- wang2023: the Laplace-method prefactor of Eq. 25 is half the value the two maxima give
  (w0^2/(16B) printed, w0^2/(8B) computed, checked by quadrature); the Airy profile's sign differs from
  Fig. 3 (wording).
- shen2024: the -2 log(J) term of Eq. 6 has no modulus, so the grown state is not stress free; Eq. 24
  prints +3/20 where Eqs. 20 and 27 give -27/20 at nu = 0.5; the kink ratios are g_s/g_f, not the
  printed g_f/g_s (wording). The printed local minima at r_g = 2 and 2.2 are not found.
- draux2026: nothing disagrees; its eight scaling and figure checks reproduce.

## The action potential corpus (v0.12)

A fourth review, in `corpora/action_potential/`: models of the action potential, from Hodgkin's
three classes of excitability (1948) and the five Hodgkin–Huxley papers (1952) through FitzHugh
(1961), Nagumo (1962), Morris–Lecar (1981), Connor and Stevens (1971, 1977) and Izhikevich (2003);
pharmacology and gating (tetrodotoxin, TEA, gating currents, sodium inactivation, Shaker kinetic
models, subunit stoichiometry and the structure of KcsA); and fitted models of cell types and their
inference (Prinz 2003, Pospischil 2008, Drion 2015, Gouwens 2018, Teeter 2018, Gonçalves 2020, Wahl
2026). Thirty-one papers read as one batch, then six more with nine released code and data sources
(batches 3 and 4), then six on the squid axon (batch 6): fifty-two sources.

**Batch 1** (2026-12-09 to 12-10). All 375 jobs passed: 31 read, 31 audit, 31 figure, 141 relate and
141 validate. $702.09 recorded: read $143.71, audit $41.61, figures $310.61, relate $78.36, validate
$127.80; two calls stopped before reporting their cost. The pre-1980 papers are scans: their
equations were checked against the page images. Gouwens's and Teeter's supplements are read with
their articles; the Allen Cell Types data and code they rest on are not attached, so their fits are
checked only against what the papers print. Excitability classes and other categorical results are
recorded as text, since verdicts are numerical only (Next).

The build: 1636 comparisons (627 reproductions reproduced, 108 close, 154 not reproduced; 257
consistency checks reproduced), 57 relations (42 verified, 2 not verified, 13 unverifiable), 10
families, 37 cross-paper checks, 117 validations against other papers' measurements and 183
findings. Within the series of 1952 the parts agree where they meet: the final model's e-fold of
charge per conductance gives 4.17 against the sodium paper's 4 mV, and Nagumo's leak at rest gives
Hodgkin and Huxley's mean leak potential. Run on the rise in resting potential in low-sodium
solutions, Hodgkin and Huxley's final rates, their inactivation curve and Connor and Stevens'
shifted gates all give a peak-current factor of 1.15 to 1.16 against the printed 1.20 (30% sodium)
and 1.22 against 1.33 (10%); the time constant of inactivation at rest separates the models
(Vandenberg and Bezanilla 11.4 ms, close; Connor and Stevens 10.4 ms, not reproduced; printed 12).
The Nernst and Goldman-Hodgkin-Katz equations both predict a sodium reversal shift of about 55 mV
in Armstrong and Binstock's solutions, against the 51 mV they print. Fitted models (fit quality)
mostly missed the curves they were fitted to at the precision those curves can be read (19
reproduced, 14 close, 77 not reproduced); batch 2 found that the bar, not the fits, was wrong.

**Batch 2** (2026-12-11), a revision. Three changes to BoxGraph came first (DECISIONS: Fit quality,
Shared code of a corpus, Categorical results): a fit is judged only on values that print an
uncertainty, and otherwise reports its residuals without a verdict; a corpus may keep shared code in
`shared/` that its models import (here `spikes.py`: spike times, rates, adaptation, threshold, width,
rheobase, f–I slope and Hodgkin's three classes, defined once); and a printed label (a class, a
firing pattern, an oscillation regime) is compared with a label the model's code computes, with no
"close". Then 12 audits revised the records that detect spikes or print a class (hodgkin1948,
hodgkin1952d, connor1971c, connor1977, morris1981, clay2008, drion2015, izhikevich2003,
pospischil2008, prinz2003, gouwens2018, teeter2018), and the 82 validate jobs of their pairs ran
again. All 94 passed; $89.39 recorded (audits $28.06, validate $61.33). Where a record's own spike
count agreed with the shared definition it now calls the shared code (checked to give the same
numbers); where the paper defines its own (Hodgkin and Huxley's Table 4 features, Izhikevich's spike
at reset, Prinz's voltage maxima) the paper's stays and a shared-code variant sits beside it.

The build now: 1736 comparisons (1006 reproduced, 184 close, 366 not reproduced, 180 no verdict),
of which 94 compare labels (61 reproduced, 29 not reproduced, 4 no verdict) and 115 are fits (95
print no uncertainty and so give residuals only; of the 20 that do, 12 reproduced, 6 close, 2 not
reproduced); 76 validation results. The labels that disagree are findings, consistent with the
records' numbers:

- morris1981: the Fig. 9 and 10 parameter sets, run as printed or per ms, do not oscillate by the
  paper's own eigenvalue rule; with the per-ms rate and V2 = +15 every Fig. 10 set is a limit cycle
  except 10b, a stable focus whose trace still oscillates (q_f10b_focus). The traces say the same.
- connor1977: gbar_K = 10 and τ_B × 3 (Fig. 11) still give class I, printed class II; at 7.4 and
  8.16 µA/cm² the membrane fires repetitively where the paper prints one spike and a subthreshold
  response, as its spike counts already showed.
- prinz2003: 7 of the 22 activity labels differ, mostly "irregular burster" against "bursting".
- clay2008: the Hodgkin–Huxley model is type 2 against the axon's type 3, the paper's own point;
  hodgkin1952d: the model fires at the 98 mV depolarization that Fig. 12 shows as subthreshold.

The fit rule holds in every corpus. The cardio site was rebuilt with it, and only fits moved: its
129 fits went from 44 reproduced, 13 close, 69 not reproduced and 3 no verdict to 9, 2, 2 and 116
(residuals only), and 49 of its 397 validation results moved to no verdict for the same reason
(65/29/301/2 to 48/25/273/51). The motor_clutch and instabilities sites were not rebuilt: their
papers, code and data are not on the machine that ran batch 2, and a build without them leaves out
their code and data records (nine in motor_clutch, fierling_code in instabilities). Their sites
show the earlier rule until they are built where `corpus/` holds their sources. (The instabilities
site was rebuilt with every source present on 2026-12-16, with batch 8.)

What does not agree (not yet reviewed by a person; 73 possible errors were recomputed independently,
62 confirmed, 3 cannot be checked, 2 are matters of wording):

- hodgkin1948: the safety factor 52.9/7.4 is 7.15, the text says 7.4 (Table 2, not Table 1).
- hodgkin1952_hhk: axon 29's series resistance follows as 4.99 Ω cm² from its own row, printed 6.4.
- hodgkin1952_components: the Table 3 average is 11.0, the text says 13.
- hodgkin1952_inact: Fig. 3's −8 mV curve ends near 0.61, Table 1 implies 0.74.
- hodgkin1952d: φ = 3^1.22 is 3.82, printed 3.84 (0.5%).
- narahashi1964: one group mean of the conductance ratio is printed 0.224, the rows give 0.49, and
  the overall mean carries it; two other ratios do not follow from their conductances.
- connor1971c: Table 1 prints C = 14 pF where the text and the cell's time constant need 14 nF;
  Fig. 4's axes and a Fig. 7 tick label are misplaced.
- morris1981: Fig. 6's caption has the oscillating and the damped parameter sets swapped
  (simulated); Eq. 6's sign makes the calcium current outward everywhere; leak terms misprinted in
  Eqs. 1 and 11; Fig. 9's V2 = −15 where the other figures print 15; a rate constant's units.
- vandenberg1991: a χ² test with 5 degrees of freedom where its rule and additivity give 10; the
  Fig. 13 voltages differ between text and legend.
- zagotta1994: class A's printed constants put the midpoint at −68 mV, where Fig. 3 and the other
  classes put it near −44 mV (class A does not reproduce Fig. 3, classes B to D do).
- izhikevich2003: the thalamo-cortical cell of Fig. 2 run with I = 10 fires 58 spikes in 200 ms,
  not the 4 drawn.
- pospischil2008: a resting potential of −85 mV that the stated leak reversal (−70) cannot give;
  10 RS-inh cells in the table, 11 in the text; gT 0.8 or 0.4 mS/cm².
- teeter2018: the sign of the voltage reset differs between the main text and the supplement; the
  Table 3 brackets are the 5% and 95% quantiles, not the quartiles named.
- gouwens2018: the explained-variance formula as printed is identically 1; Sst and Htr3a
  accuracies swapped between text and Fig. 7a; 11 features listed for "12".
- goncalves2020, clay2008, armstrong1973, armstrong1977, connor1977, drion2015, fitzhugh1961,
  hoshi1990, wahl2026: smaller slips of sign, subscript, label or count, each in the record's
  questions.


**Batches 3 and 4** (2026-12-16 to 12-17), the papers and code behind the claim that a model is a
distribution, not a single fit. Batch 3 read six papers: Golowasch et al. 2002 (averaging the
conductances of many neurons gives a model that fires like none of them), Goldwyn and Shea-Brown 2011
(where to add channel noise to the Hodgkin–Huxley equations), Brette 2015 (single-compartment models of
spike initiation), Beattie et al. 2018 (an 8-second sine-wave protocol fitted to hERG currents, with its
supplement), Schröder and Macke 2024 (inferring a model's components with its parameters) and Bernaerts
et al. 2025 (Hodgkin–Huxley models of 955 mouse motor-cortex and V1 neurons fitted by simulation-based
inference, with its supplement). All 112 jobs passed: 6 read, 6 audit, 6 figure, 47 relate and 47
validate; $220.81 recorded (read $66.84, audit $8.47, figures $91.72, relate $21.74, validate $32.03).
Batch 4 read nine released sources: the code and data of Beattie, Bernaerts and Schröder; a Python port
of Goldwyn and Shea-Brown's code (ModelDB 144499); the code of Gonçalves 2020 and of Pospischil 2008
(NEURON files, run here as a Python port of their equations); the Hodgkin–Huxley model in CellML; the
ModelSMC release of Wahl 2026; and the Allen Cell Types recordings of the ten cells that Gonçalves and
Wahl fit. All 63 jobs passed: 9 read, 27 relate and 27 validate; $106.67 recorded (read $61.45, relate
$20.25, validate $24.97); six calls stopped before reporting their cost. Not attached, and so not
checked: Bernaerts's raw Patch-seq recordings and simulated training sets, the two repositories
Schröder's method imports, and Beattie's licence page for the data (the code's licence is there). No
SBI network was retrained, no `.pkl` file was opened, and nothing that needs an API key was run.

The build now: 2530 comparisons (1575 reproduced, 222 close, 536 not reproduced, 197 no verdict), 110
relations (67 verified, 8 not verified, 1 refuted, 1 ambiguous, 33 unverifiable), 13 families, 116
cross-paper checks, 170 validations and 333 findings. What the released sources show:

- The CellML Hodgkin–Huxley model matches the 1952 rates except β_n, whose exponent has lost its minus
  sign (relation refuted). With the sign restored its rates are the same as Hodgkin and Huxley's and its
  response to a shock approximates theirs; as released it does not (35% off).
- Goldwyn and Shea-Brown's system-size noise, run in the Python port, misses the paper's interspike
  intervals by 74–89%; with the port's three slips fixed (an elementwise matrix square root, a missing
  2β_n in the potassium drift, one wrong diffusion entry) the error falls to 36% and one of the two
  comparisons holds. Its deterministic rates are Hodgkin and Huxley's.
- Beattie's release gives back the paper's fitted parameters (95 consistency checks hold) except Cell
  4's P1 (6.414e-4 against 6.741e-4 printed). Its sine-wave models predict the Pr3 peak-tail I–V
  within a few percent of the peak at most voltages but up to 10–18% at one or two, so every whole
  curve counts as not reproduced at the precision its points can be read: 39 of 40 validations.
- Pospischil's code, ported, reproduces the paper's geometry and pulse responses (relations verified);
  its IB demo sets a leak reversal of −85 mV where the caption prints −70.
- Bernaerts's simulators reproduce 57 of 95 of the paper's numbers; its relations to Pospischil and
  Gonçalves are unverifiable (the fitted posteriors are not printed as numbers). ModelSMC's recorded
  results give back 86 of 93 printed values, and the Allen recordings 30 of 40 of the features the
  papers quote.
- Golowasch's averaged model, run by the reader, gives 8 of 12 of its printed behaviours.

What does not agree (not yet reviewed by a person; 34 possible errors were recomputed independently,
23 confirmed, of which 5 sit in code that is never run, and 10 are matters of wording):

- hh1952_cellml: β_n = 0.125·exp(+(V+75)/80), so potassium deactivation grows with depolarization.
- goldwyn_code: the square root of the diffusion matrix is taken elementwise (S·Sᵀ misses D_Na by
  96% of its largest entry), A_K's second row lacks the +2β_n inflow, and D_K[1,1] is 18% too large
  at rest.
- bernaerts2025: the V1 prior row of Table 1 repeats the MOp row's values (the released notebook
  gives a 60.1% failure rate, not 52.29%); the printed gate equation has +β·x and the injected current
  enters with a sign that would hyperpolarize (the code has both right); a value in bold is not the
  column's best; Fig. S11b's bars fit 50 neurons × 10 runs, not "all 955".
- bernaerts_code: the third-spike features test the log-transformed spike count, so 3 or 4 spikes
  count as a failure; "Vm SD" is the variance (mV²); the noise added in NPE-N uses ε·SD as a
  covariance; the V1 simulator uses E_K = −101.3 mV, not Gouwens's −101.1.
- schroder2024: the "exponentially collapsing" boundary θ1 − exp(−t/θ2) rises with time; the
  decision rule is printed on the drift, not the state.
- beattie2018 and beattie_code: Table F12's column heads swap protocols 4 and 5; Cell 4's P1 differs
  by 5% between Table F11 and the release; the release scales two literature models to the sine-wave
  trace where its comment says the action-potential trace.
- pospischil_code: the IB demo's leak reversal (−85 mV) against the caption's −70 mV.
- modelsmc_code: the six model families printed sum to 1436 of the 1445 models in the release; two
  families (9 models) are left out.
- brette2015, beattie2018, schroder2024, schroder_code: figure references, captions and labels (Fig.
  3C for 3B, "left" twice, 5 lines for 6, Pr6 for Pr7).

**Batch 6** (2026-12-23), six squid axon papers that two of the modeling questions had asked for and seen only as abstracts:
Adelman and Palti 1969, Bezanilla and Armstrong 1977 (part I; part II was already here), Gillespie and Meves 1980, White and
Bezanilla 1985, Clay 1986 and Clay 2005. All 132 jobs passed at the first attempt, $284.90 recorded: read $33.80, audit $11.60,
digitize $38.50, 54 relate $65.70, 54 validate $135.30.

| Record | Models | Data | Comparisons | Figure readings | Questions |
|---|---|---|---|---|---|
| adelman1969 | 24 | 169 | 96 | 98 | 46 |
| bezanilla1977 | 18 | 119 | 57 | 39 | 47 |
| gillespie1980 | 15 | 188 | 88 | 54 | 48 |
| white1985 | 28 | 85 | 55 | 30 | 29 |
| clay1986 | 19 | 70 | 37 | 37 | 37 |
| clay2005 | 49 | 302 | 167 | 122 | 74 |

What does not agree (each of these was checked on the page or by arithmetic; none has been reviewed by a person):

- **adelman1969**: Eq. 5 is printed with E - 40. At -120 mV and 5 mM K it gives 2.46 per ms, where Fig. 7, said to be drawn from it,
  has 0.66. With E + 80 it gives 0.63.
- **bezanilla1977** says Hodgkin and Huxley saw no lag because their shortest prepulse was 2 ms. Fig. 3 of that paper has points
  near 1 ms, on a simple exponential.
- **gillespie1980** finds inactivation after conditioning pulses of 0.1 ms when a gap separates the pulses, against the lag
  of several hundred microseconds in bezanilla1977, whose pulses are not said to be separated.
- **white1985**: by their own time bar the currents of Fig. 2 are about twice as slow as the time constants of Fig. 5 for the same step.
  Fig. 8 has the opposite problem against the printed model (from the record's fits; not recomputed in the review).
- **clay2005**: Eqs. A.2 and A.10 leave the open state out of the sum and A.3 takes the loss of C3 from C2, so the printed
  sodium model does not follow from its diagram. Corrected variants run beside the printed ones.

*Build* (52 records, 4,834 units, complete, 14 minutes on four cores with a warm cache): no existing verdict lost or changed; 500 new
in the six papers (3,397 in all) and 212 new validations (412). Of the 212, one is reproduced, 9 are close, 48 are not reproduced and 154
have no verdict word, because the data are curves or ranges or the inputs differ. 122 of 190 relations are verified and 3 are refuted.

## Known limits

- One reading per paper (plus an audit). Two independent readings compared
  with each other would measure reading reliability.
- A printed simulated curve is one run with sampling noise of its own; the
  verdict counts our sampling error but not the paper's. Design 02 does not
  yet say how to treat it.
- Erdmann Fig. 2(d): Eq. 6 as printed gives p0 = 1 against a reading of 0.58,
  while Eq. 1 reproduces all four points. The reading is sound; the open
  question is Eq. 6's printed form (q_eq6_exponent).
- Cross-paper checks run stochastic models once, not with repeated seeds.
- Cross-paper checks do not yet carry curves across papers.
- Relations between models with curve ports are not tested (the atlas
  samples single values); they are reported unverifiable.
- Traces read from a printed figure limit what can be rebuilt from them: a
  10 ms reading step smooths narrow peaks, and finer steps pick up the
  image's pixel staircase (Davies 2006, q_wia_grid).
- The evaluation corpus is one synthetic paper; the figure-reading test is
  eight real panels.
- **Costs of stopped attempts are not priced**: an attempt stopped at a time
  limit never reports its cost, so the ledger undercounts resumed jobs (by
  about a quarter in wave 2). `--status` lists their tokens from the transcripts.
- **Source data with samples only:** Andreu's spreadsheet gives per-sample
  values, not the means and SEMs the figures plot, so no figure reading could be
  measured against it. That needs a processing step (mean and SEM of a sample
  table) that the engine does not have yet.
- **MATLAB is not run here:** code in other languages is checked through a
  Python port and its parameters, and the port is the reader's own model.
- Chan Fig. S12E points against its fitted curve, and overflow bars ("More",
  "100+"), are read but not compared.
- The finding for Chan 2008 depends on the reader's stepping rules; a person
  should look at `corpora/motor_clutch/records/chan2008/models/motor_clutch/model.py` and the SOM.

## Next

1. A person reviews the findings and the validations against the papers, the
   batch's first.
2. A person reviews the cardio corpus's corrected variants and findings
   against the papers.
3. A processing step for sample tables, so source data measures figure readings.
4. More synthetic evaluation papers, one per finding kind.
5. Second independent readings of the figures that validations rest on (the comparison is built;
   see Second readings).
6. A person reviews the action potential labels that disagree (Morris–Lecar's
   Fig. 10, Connor and Stevens' Fig. 11, Prinz's irregular bursters).
7. Rebuild the motor_clutch site where its sources are in `corpus/`, so it shows
   the batch 2 fit rule (instabilities was rebuilt with batch 8).
