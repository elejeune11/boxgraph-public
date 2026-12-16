# 4 · The Synthesis

The Synthesis is the new literature review. It holds what every paper
states and measures, what checks out, and what follows across the
literature. A written review is generated from it, and every sentence in
that review traces back to the records.

## What it holds

- **Verdicts:** for each paper, what reproduces, what doesn't, and what
  can't be checked, at the precision the paper printed.
- **Cross-paper checks:** one paper's model run on another paper's inputs,
  wherever a verified relation makes that possible. Each such run lists the
  quantity correspondences and added inputs it rests on.
- **Consistency of cited values:** a value one paper says it takes from
  another is compared with what that paper printed, whenever the cited
  paper is in the record, at the cited paper's precision. This needs no
  relation. A value that travelled wrongly is a finding. The same check
  holds a paper against its own released code and data: a value the paper
  prints is compared with the one written in its code or its source data,
  and a figure the paper plots is compared, value by value at each shared
  condition, with the data it was plotted from. Where two sources print a
  value by different conventions (opposite signs), the link says so and
  the check applies and shows it.
- **Models against other papers' measurements:** a model or pipeline of one
  paper, run on the conditions of a measurement printed in another, judged at
  that measurement's precision. The record says why the model should predict it,
  and names every quantity of the other paper it takes as the same as one of
  its own. A paper written to explain another's data is checked against that
  data. Validations also support:
  - **Paired contrasts and null-effect checks:** running one model on a
    `baseline` and a `perturbed` input/setting state and comparing their
    `ratio`, `difference`, `relative_change`, `sign`, or `invariance` against a
    printed contrast datum, a pair of printed datums (`baseline_against` and
    `perturbed_against`, with propagated empirical precision), or an explicit
    `expected_sign` (`+`, `-`, `0`). Multiple coupled outputs may be bundled
    into one joint test under the same perturbation. Forward predictions
    (`purpose: prediction`) run without an empirical target to surface what a
    model predicts before a measurement exists.
  - **Cross-record parameter envelopes:** whenever a validation uses an added
    input (local, external, or upstream in a pipeline) that declares
    `alternatives`, the Synthesis runs those alternatives (one at a time by
    default, or over Cartesian corners when `joint_envelope` is set) and
    records the resulting envelope `[min, max]` and whether the verdict depends
    on the added input.
  - **Degeneracy signals:** when two or more validations in a record test
    different single-input perturbations of the same model against the same
    target set and both reproduce, the Synthesis emits an informational
    non-identifiability signal flagging that those parameters cannot be told
    apart by that observable set.
- **Findings:** a value that doesn't follow from its own inputs, a result
  that depends on an added input, a stated relation that is refuted, a
  result that belongs to its numerics rather than its model, a conflict
  inside a family, a cited value that travelled wrongly. Each traces to the
  page and to the parts of the record behind it. A corrected variant of a
  misprinted model (see [BoxGraph](02-boxgraph.md)) makes no finding of its
  own; its results are reported apart, and say which correction explains a
  miss.
- **Implications:** what a finding puts in doubt elsewhere: every result
  that runs through it, in the same paper and in others — including downstream
  pipeline stages and cross-record validations that inherit upstream added,
  tuned, or failing nodes.
- **Model-competition matrices:** an overview may declare matrices placing
  competing models or pipelines (columns) against measured tests and
  unmeasured predictions (rows). Every cell displays its live build verdict (or
  predicted sign and value) beside its degrees-of-freedom badge, and an
  automatic **discriminator summary** highlights the rows where currently
  surviving models disagree.
- **References:** every work the papers cite, whether it is in the record,
  and which open questions it would settle, so the most useful paper to
  read next is known.

## Kinds of check

![Kinds of check](figures/fig7-two-checks.svg)

*Figure 7. A paper against itself needs only that paper. A paper against
another needs a verified relation that lets one paper's model run on the
other's inputs. A model against another paper's measurement needs the
quantities the two share, named; where the model was fitted to that
measurement, it is reported as a fit.*

| | Needs | Gives |
|---|---|---|
| **A paper against itself** | only that paper | the paper's verdicts |
| **A paper against another** | a verified relation in ModelAtlas | findings across papers |
| **A model against another's measurement** | the shared quantities, named | a test of the model, or the quality of a fit |
| **A paired contrast across conditions** | baseline & perturbed inputs, an operator, and a target | a directional, magnitude, or invariance test |

**Linked is not checked.** Papers are linked wherever a verified relation
connects their models. A cross-paper check exists only where the link lets
one paper's model run on another's inputs. A cited value is checked
without any relation: it only needs both papers in the record. So is a
model against another paper's measurement: it needs the model, the
measurement, and the stated correspondence of their quantities.

**Entering never requires reproducing.** A paper enters the Synthesis when
its record is sound. Whether its results follow from its inputs is what the
Synthesis reports, not a condition for being in it.
