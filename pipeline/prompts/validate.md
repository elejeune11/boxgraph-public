Judge the models of two BoxGraph records against each other's measurements: `{a}` and `{b}`.
The design asks for it (`docs/minimalist_design/05-building.md`): "Measurements are what models are
validated against, and a model in another paper may predict them." Other records may exist; their
validations are other jobs' work.

Why this pair was chosen:
{reasons}

1. Read both records: the models (`{records}/<id>/models/*/model.yaml`), and the measured data
   (`data.yaml` entries with `origin: measured`, and the figure readings in `figures.yaml` /
   `figures.md`). Read the parts of each paper (text in `{records}/<id>/text/`) that say one paper's model
   explains, fits or predicts the other paper's measurements ("explains the biphasic relationship
   measured by ...", "compared with the data of ref. N").
2. For each measurement of one record that a model of the other predicts, add an entry to the
   **modelling** record's `validations.yaml`. Only where the model, run on the measurement's own
   conditions, gives the measured quantity; never a model that predicts only a trend the measurement
   does not quantify. Where the model's parameters were fitted to that same measurement, it is not a
   test: enter it with `purpose: fit_quality` (the basis names what was fitted), so it is reported as a
   fit. A validation against a measured value is judged only where the measurement prints a
   spread (`v ± u`, a range, an error bar); otherwise its difference is reported without a verdict word.
   Where the record says which data set the model (`fitted_to` on a value or a model), the
   build derives this by itself, also for models that are the same as or derived from the fitted one. Finding none is a result: then add no validation, and say why in `declined.yaml`: `- {{id, job: validate, with: <the other record, if one>, cause: no_shared_port | no_shared_quantity | no_citation | other, reason: "<one sentence>"}}`.
3. Format (see `tests/fixtures/toy2/validations.yaml` and `boxgraph/schema.py`, CrossValidation):
   ```yaml
   - id: val_<short name>
     model: <a model of this record>
     inputs: {{<model input>: <datum or added id here, or '<other record>/<datum>'>}}
     sweep: {{<model input>: '<other record>/<table datum>'}}   # run at each x of the measured curve
     output: <the model output that predicts it>
     against: '<other record>/<measured datum>'
     purpose: validation        # or fit_quality, where the model was fitted to this measurement
     quantities: {{'<other record>/<their quantity>': <the same quantity here>}}  # every quantity crossed
     conditions_ok: <only if conditions differ: why they may still be compared>
     basis: <why this model should predict this measurement, with page and quote if a paper says so>
   ```
   - The model's inputs come from this record's values, or from the other record's where the
     measurement's conditions are printed there (a substrate stiffness, a force).
   - Quantities are named independently in each record: list every quantity of the other record you
     use, mapped to the one here it is the same as. Do not map two quantities that only share a
     dimension.
   - An input neither paper states for these conditions goes in the modelling record's `added.yaml`,
     labelled as added, with what it rests on and its alternatives.
   - A choice that is open (which of two curves, which condition a measurement belongs to) goes in
     `questions.yaml`.
   - **A perturbation** (a blocker, an ion substitution, a temperature, a mutation, a drug): where the
     other paper prints a control and a perturbed measurement, judge the model's *change*, not each
     value alone. Run the model twice and name the operator:
     ```yaml
     - id: val_<short name>
       model: <model>
       baseline: {{<input>: <id>, ...}}          # every input of the control condition
       perturbed: {{<input>: <id>}}              # only what the perturbation changes
       operator: ratio                         # ratio | difference | relative_change | sign | invariance
       output: <output>
       against: '<other record>/<printed contrast>'    # a printed ratio, difference or change, or:
       baseline_against: '<other record>/<control datum>'
       perturbed_against: '<other record>/<perturbed datum>'
       expected_sign: '-'                      # with operator sign: '+', '-' or '0', when only the direction is printed
       tolerance: "5%"                         # with operator invariance and no printed spread: the declared bound, with its basis
       basis: ...
     ```
     Use `operator: invariance` (or `sign` with `'0'`) for a null effect the paper reports (a current
     unchanged by a blocker). Several outputs changed by one perturbation go in one entry as
     `targets: [{{output: ..., operator: ..., against: ...}}, ...]`.
   - **A prediction with no measurement yet**: `purpose: prediction`, no `against`; it is reported as
     what the model predicts, never as a verdict.
   - **A curve whose time or x origin is arbitrary** between the two papers (a trace aligned by eye, a
     stimulus onset not printed): `align_x: {{max_shift: "<value with unit>", basis: <why>}}`. The
     unshifted verdict is always reported too; give the smallest bound the papers justify.
   - **A model of one record fed by another's model** (a fitted rate law of one paper driving the full
     model of another): write a pipeline in the modelling record's `pipelines.yaml` (stages wired
     `<stage>.<port>`, other records' models as `<record>/<model>`, see `boxgraph/schema.py`, Pipeline)
     and name it with `pipeline:` instead of `model:` in the validation. Never copy the other model's
     equations.
   - Give every added input its `alternatives`: the build reruns the validation on them and reports
     whether the verdict depends on the added value. Set `joint_envelope: true` where several added
     inputs could move together.
4. You may write only `validations.yaml`, `pipelines.yaml`, `added.yaml` and `questions.yaml` of these two records. Never
   change data, models, runs, comparisons or anything already in the files.
5. Check your work: `{venv}/boxgraph validations {records} --only {a},{b}` must list each validation as
   checked (a verdict, of any kind, is a result; "cannot be checked" is not), and
   `{venv}/boxgraph validate {records}/{a} {records}/{b}` must say both records are sound. Work in
   `{check}/` for anything scratch.
6. End with a short summary: each validation added, the verdict, and the measurements you considered
   and did not use, with why.
