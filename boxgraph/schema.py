"""The BoxGraph schema: the kinds of thing a record can hold.

Generic by construction (principle 12): nothing here names a field, a
model, a quantity or a paper. A paper fills this schema; it never extends it.

Authored records are YAML files in records/<source-id>/. Everything that is
computed (run outputs, comparisons, verdicts, families) is derived and lives
in the build, never in the record (principle 5).
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------
# Vocabularies (fixed by the design)
# --------------------------------------------------------------------------


class SourceKind(str, Enum):
    article = "article"
    preprint = "preprint"
    thesis = "thesis"
    book = "book"
    dataset = "dataset"
    software = "software"
    personal_communication = "personal_communication"
    this_work = "this_work"


class Origin(str, Enum):
    """How a datum came to exist (02-boxgraph.md, Origins)."""

    measured = "measured"
    fitted = "fitted"
    estimated = "estimated"
    assumed = "assumed"
    reported = "reported"
    predicted = "predicted"
    derived = "derived"
    run = "run"  # by a source's own software
    assessed = "assessed"


AUTHORED_ORIGINS = {
    Origin.measured,
    Origin.fitted,
    Origin.estimated,
    Origin.assumed,
    Origin.reported,
    Origin.run,
    Origin.predicted,  # a prediction *printed by the paper* is authored
    Origin.derived,  # a derived value *printed by the paper* is authored
}


class ModelRole(str, Enum):
    model = "model"
    fit = "fit"
    processing = "processing"
    comparison = "comparison"


ROLE_OUTPUT_ORIGIN = {
    ModelRole.model: Origin.predicted,
    ModelRole.fit: Origin.fitted,
    ModelRole.processing: Origin.derived,
    ModelRole.comparison: Origin.assessed,
}


class ComparisonPurpose(str, Enum):
    validation = "validation"  # against independent data
    fit_quality = "fit_quality"
    reproduction = "reproduction"  # of the paper's own result
    consistency = "consistency"  # two values that should agree
    approximation = "approximation"  # how good an approximation is
    prediction = "prediction"  # forward prediction without an empirical target yet


class ContrastOperator(str, Enum):
    """Operator computed from a paired (perturbed, baseline) evaluation."""

    ratio = "ratio"
    difference = "difference"
    relative_change = "relative_change"
    sign = "sign"
    invariance = "invariance"


class QuestionKind(str, Enum):
    """Principle 10."""

    possible_error = "possible_error"
    unstated_input = "unstated_input"
    unstated_model = "unstated_model"
    unexplained_difference = "unexplained_difference"
    overstated_claim = "overstated_claim"
    reading = "reading"
    choice = "choice"
    numerics = "numerics"
    bookkeeping = "bookkeeping"  # a note about the record itself ("no validation was entered"): not an open question


class RelationKind(str, Enum):
    same_as = "same_as"
    reduces_to = "reduces_to"
    derived_from = "derived_from"
    scales_as = "scales_as"
    approximated_by = "approximated_by"


class Provenance(str, Enum):
    stated = "stated"
    proposed = "proposed"


# --------------------------------------------------------------------------
# Citations
# --------------------------------------------------------------------------


class Citation(Strict):
    """Where something is printed. `page` is the PDF page (1-based). A source that is not a paged
    document is cited by `file` and `lines` (code) or by `sheet` and `cells` (a spreadsheet)."""

    page: int | None = None
    printed_page: str | None = None  # the journal's own page label, if visible
    file: str | None = None  # a file of a code source, relative to its folder
    lines: str | None = None  # "12" or "12-14", 1-based, in `file`
    sheet: str | None = None  # a sheet of a spreadsheet source
    cells: str | None = None  # "B2" or "B2:B8": one cell, or one row or column
    quote: str | None = None  # verbatim text from the page or lines, as short as identifies it
    where: str | None = None  # "Eq. 16", "Table 2", "Fig. 7", "text"
    none: str | None = Field(
        default=None, description="explicit statement that there is no citation, and why"
    )

    @model_validator(mode="after")
    def _has_place_or_none(self) -> Citation:
        if self.none is None and self.page is None and self.file is None and self.sheet is None:
            raise ValueError("a citation needs a page (or a file and lines, or a sheet and cells), "
                             "or `none` saying why there is none")
        if (self.file is None) != (self.lines is None):
            raise ValueError("a citation of code needs both `file` and `lines`")
        if (self.sheet is None) != (self.cells is None):
            raise ValueError("a citation of a spreadsheet needs both `sheet` and `cells`")
        return self


# --------------------------------------------------------------------------
# Record contents
# --------------------------------------------------------------------------


class Reader(Strict):
    """Who read the paper into this record (principle 13)."""

    kind: Literal["human", "agent"]
    name: str
    model: str | None = None
    prompt_version: str | None = None
    date: str


class Source(Strict):
    id: str
    kind: SourceKind
    title: str
    authors: list[str] = []
    year: int | None = None
    venue: str | None = None
    doi: str | None = None
    file: str | None = None  # path under corpus/: a PDF, a code folder, a spreadsheet
    url: str | None = None  # where it is published (a repository, a journal's supplement)
    version: str | None = None  # code and data: 'sha256:...' of the contents read, or a commit
    licence: str | None = None  # code and data: SPDX id, or 'none stated'
    language: str | None = None  # code: e.g. python, matlab
    pages: dict[int, str] | None = None  # pdf page -> printed page label
    page_range: list[int] | None = Field(
        default=None, description="[first, last] PDF pages that belong to this source"
    )
    reader: Reader
    notes: str | None = None


class Convention(Strict):
    """How a quantity's values are printed: printed = sign * (absolute - reference). A record whose values of
    a quantity are relative to something (a resting level, a holding value) says so here, and names the datum
    or added input that is the reference, so that the values can be compared with another record's
    (DECISIONS, Sign and reference conventions)."""

    sign: Literal[1, -1] = 1
    reference: Literal["absolute", "relative", "difference"] = "absolute"  # difference: a change or a gap between two values
    relative_to: str | None = None  # the datum or added input that holds the reference, in the quantity's dimension
    note: str | None = None

    @model_validator(mode="after")
    def _reference(self) -> Convention:
        if self.reference != "relative" and self.relative_to is not None:
            raise ValueError("convention: `relative_to` goes with reference: relative")
        return self


class Quantity(Strict):
    """What a datum measures. `dimension` is a pint dimensionality, e.g.
    '[force]', '[length] ** 2 / [time]', or 'dimensionless'."""

    id: str
    name: str
    dimension: str
    description: str | None = None
    canonical: str | None = None  # the id of the corpus registry's quantity this is (corpora/<name>/quantities.yaml)
    canonical_none: str | None = None  # or: why the registry holds no quantity for it
    convention: Convention | None = None  # the sign and reference its values are printed in, where not plain

    @model_validator(mode="after")
    def _canonical_or_none(self) -> Quantity:
        if self.canonical is not None and self.canonical_none is not None:
            raise ValueError(f"quantity {self.id}: give `canonical` or `canonical_none`, not both")
        return self


class CanonicalQuantity(Strict):
    """One quantity of a corpus's registry: what a field measures, under one id for every record."""

    id: str
    name: str
    group: str  # the part of the field it belongs to; products are grouped by it
    dimension: str | None = None  # if given, every record quantity mapped here must have it
    requires: list[str] = []  # canonical ids of the conditions every value of it must name
    description: str | None = None


class SpecimenLabel(Strict):
    record: str
    label: str  # as the record's data and runs carry it in `specimen`


class Specimen(Strict):
    """One specimen of a corpus (a cell, a sample, a preparation): what it is, and the label each record
    gives it. Listed in corpora/<name>/specimens.yaml (DECISIONS, Specimen identity)."""

    id: str
    what: str
    preparation: str | None = None
    treatment: str | None = None
    labels: list[SpecimenLabel] = []


_Text = Annotated[str, BeforeValidator(lambda x: str(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else x)]


class Spread(Strict):
    """The spread a value is printed with, as printed: exactly one kind (DECISIONS, Kind of value)."""

    sd: _Text | None = None  # a standard deviation
    sem: _Text | None = None  # a standard error of the mean
    range: list[_Text] | None = None  # [lowest, highest] observed
    ci95: list[_Text] | None = None  # [lower, upper] of a 95% confidence interval

    @model_validator(mode="after")
    def _one_kind(self) -> Spread:
        given = [k for k in ("sd", "sem", "range", "ci95") if getattr(self, k) is not None]
        if len(given) != 1:
            raise ValueError("spread: give exactly one of `sd`, `sem`, `range`, `ci95`")
        for k in ("range", "ci95"):
            if getattr(self, k) is not None and len(getattr(self, k)) != 2:
                raise ValueError(f"spread: `{k}` is [lower, upper]")
        return self

    @property
    def kind(self) -> str:
        return next(k for k in ("sd", "sem", "range", "ci95") if getattr(self, k) is not None)


class TableData(Strict):
    """A table or a curve as one datum: values indexed by a condition."""

    index_quantity: str
    index_unit: str
    index: list[str]  # printed index values
    values: list[str]  # printed values, same length
    spread: list[str] | None = None  # optional paired spread/dispersion values, same length and unit
    spread_kind: Literal["sd", "sem", "iqr", "mad", "variance"] | None = None

    @model_validator(mode="after")
    def _same_length(self) -> TableData:
        if len(self.index) != len(self.values):
            raise ValueError("table index and values must have the same length")
        if self.spread is not None and len(self.spread) != len(self.index):
            raise ValueError("table spread must have the same length as index and values")
        return self


class AxisCalibration(Strict):
    """An axis of a figure: what it measures, and marks (pixel, printed label).
    The pixel is a coordinate within the reading's crop: a column for the x
    axis, a row for the y axis."""

    quantity: str
    unit: str
    scale: Literal["linear", "log10"] = "linear"
    marks: list[tuple[float, str]] = []  # at least two, except for a reading by the record's own code


class ReadingRequest(Strict):
    """A figure reading asked for and not yet made (DECISIONS, Fetching sources): which figure, which region of
    its page, what to read. It waits until the source's pages are there; a reading whose id is the request's
    answers it. With `second_of` it asks for a second, independent reading of a figure already read."""

    id: str  # the id the reading will have
    page: int
    where: str  # "Fig. 3(a)"
    what: str  # which curve or which points, in words
    region: list[float] | None = None  # [x0, y0, x1, y1] on the page as rendered by `boxgraph figure page`, if known
    second_of: str | None = None
    why: str | None = None  # what rests on it


class FigureReading(Strict):
    """A calibrated reading of a figure (02-boxgraph.md, Values read from figures).
    The build renders the page region and reads it again every time."""

    id: str
    page: int
    where: str  # "Fig. 3(a)"
    what: str  # which curve or which points, in words
    second_of: str | None = None  # a second, independent reading of the figure another reading reads (DECISIONS, Second readings)
    dpi: int = 300
    crop: tuple[float, float, float, float]  # x0, y0, x1, y1 on the page, in pixels at dpi
    box: tuple[float, float, float, float] | None = None  # plot interior within the crop: c0, r0, c1, r1
    x: AxisCalibration
    y: AxisCalibration
    mode: Literal["curve", "markers", "bars", "code"] = "curve"  # bars: bar charts and histograms;
    # code: read by the record's own code, `code`, which every build runs on the rendered crop
    code: str | None = None  # path within the record, e.g. figures/fig3a.py, defining read(image, at)
    color: str = "#000000"
    tol: float | None = None  # colour tolerance; by default 60% of the colour's contrast with the paper
    seed: tuple[float, float] | None = None  # a point (column, row) on the chosen curve, within the crop
    at: list[str] = []  # curve: printed x positions to read
    min_area: int = 4  # markers: smallest blob in pixels
    max_area: int | None = None
    # error bars on markers or bars: what they are, as the paper says, and where it says so
    error_bars: Literal["sem", "sd", "ci95", "range", "unstated"] | None = None
    error_bars_citation: Citation | None = None
    bar_color: str | None = None  # colour of the error bars, if not the markers' or bars' own


class MissingDataset(Strict):
    """The data a result would need to be rerun, which the corpus does not hold (DECISIONS, Reported only)."""

    dataset: str  # its name, as the source gives it
    location: str | None = None  # where it is: an archive, a URL, a person's machine
    digest: str | None = None  # 'sha256:...', if known
    note: str | None = None


class Datum(Strict):
    id: str
    quantity: str
    unit: str
    origin: Origin
    printed: str | None = None  # scalar, exactly as printed
    table: TableData | None = None  # or a table / curve
    figure: str | None = None  # or read from a figure: the id of a FigureReading
    scale: Literal["linear", "log10", "ln"] = "linear"
    citation: Citation
    conditions: dict[str, str] = {}  # condition quantity id -> printed value with unit
    tuned_to: str | None = None  # datum id this value was set by hand to match
    fitted_to: list[str] = []  # the data this value was fitted to: datum ids, or '<record>/<datum>'
    basis: str | None = None  # a value the authors set for a model, not measured or fitted: what they say it rests on
    reported_only: MissingDataset | None = None  # a result the corpus can only repeat: the data it would need
    specimen: str | None = None  # the specimen it was measured on, as the source labels it (DECISIONS, Specimen identity)
    stat: Literal["single", "mean", "median"] | None = None  # what kind of value it is: one specimen's, or a summary of n
    n: int | None = None  # how many specimens or trials it summarises
    spread: Spread | None = None  # the spread it is printed with, where `printed` holds the value alone
    from_source: str | None = None  # "reports, indirectly": source id it says it comes from
    from_datum: str | None = None  # optional: the datum in that source, if in the record
    note: str | None = None
    category: str | None = None  # or a label, exactly as printed, from `categories` (unit "category")
    categories: list[str] = []  # the closed set of labels it is one of

    @model_validator(mode="after")
    def _scalar_table_or_figure(self) -> Datum:
        if sum(x is not None for x in (self.printed, self.table, self.figure, self.category)) != 1:
            raise ValueError(f"datum {self.id}: exactly one of `printed`, `table`, `figure` or `category`")
        if self.spread is not None and self.printed is None:
            raise ValueError(f"datum {self.id}: `spread` goes with a `printed` value (a table has its own spread column)")
        return self


class Added(Strict):
    """An input the paper does not state, labelled as added (principle 3).
    It behaves as a datum with origin `assumed` wherever it is used."""

    id: str
    quantity: str
    unit: str
    printed: str  # the value chosen, written as a printed value
    basis: str  # what it rests on
    alternatives: list[str] = []  # other values it could reasonably take
    fitted_to: list[str] = []  # the data this value was chosen to match: datum ids, or '<record>/<datum>'
    stands_for: str | None = None  # the symbol / thing in the paper it fills in
    conditions: dict[str, str] = {}
    scale: Literal["linear", "log10", "ln"] = "linear"


class CurveAxis(Strict):
    """The x axis of a curve port: the quantity a curve is indexed by, in the unit the model wants it."""

    quantity: str
    unit: str


class Bound(Strict):
    """One end of a range: the datum (or added input) that gives it, and what kind of evidence that is."""

    datum: str  # a datum or added id of the record, or '<record>/<id>'; one printed as a range gives the matching end
    kind: Literal["physical_limit", "independent_measurement", "other_preparation", "author_fit"]
    note: str | None = None


class InputRange(Strict):
    """The values a model input may plausibly take (DECISIONS, Ranges and referents). Every bound cites a datum."""

    lower: Bound
    upper: Bound
    scale: Literal["linear", "log"] = "linear"  # how the range is to be covered: evenly, or evenly in the logarithm


class Referent(Strict):
    """What a model parameter stands for, and how its value is known."""

    what: str
    known: Literal["measured", "mapped", "fitted", "assumed"]
    note: str | None = None


class Port(Strict):
    quantity: str
    unit: str
    scale: Literal["linear", "log10", "ln"] = "linear"
    range: InputRange | None = None  # an input only: the values it may plausibly take
    referent: Referent | None = None  # an input only: what the parameter stands for and how it is known
    curve: CurveAxis | None = None  # the port takes or gives a whole curve, {"x": [...], "y": [...]}, indexed by this
    categories: list[str] | None = None  # an output that is a label from this closed set (unit "category"), or None
    description: str | None = None


class Correction(Strict):
    """One evident misprint a variant model corrects: never applied to the printed model itself."""

    equation: str  # which printed equation, e.g. "Eq. 3"
    change: str  # what the variant changes
    evidence: str  # why the printed form is evidently a misprint: the paper's own figure, text or code, or a sign or dimension argument


class Transition(Strict):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    from_: str = Field(alias="from")
    to: str
    rate: str  # the rate from `from` to `to`, as an expression in symbols the check points give


class Scheme(Strict):
    """The state graph of a kinetic model: its states, the rate of each step, and the points at which
    the build checks each closed cycle for detailed balance (DECISIONS, Cycle consistency)."""

    states: list[str]
    transitions: list[Transition]
    at: list[dict[str, float]]  # values of the symbols the rates use, one mapping per point
    driven_by: str | None = None  # what drives its cycles, where they are not meant to balance


class Protocol(Strict):
    """One protocol of a corpus (corpora/<name>/protocols.yaml): an input varied over stated values and an
    output observed, both named by canonical quantity (DECISIONS, Protocols)."""

    id: str
    title: str
    vary: str  # canonical quantity of the input that is varied
    unit: str
    values: list[_Text]
    observe: str  # canonical quantity of the output that is reported
    set: dict[str, str] = {}  # canonical quantity -> value with unit, held fixed where a model has the input
    note: str | None = None


class Model(Strict):
    """A model as the paper states it. It computes; it holds no values."""

    id: str
    name: str
    role: ModelRole = ModelRole.model
    stated: Citation
    equation: str | None = None  # the equation as printed, in the paper's symbols
    inputs: dict[str, Port]
    outputs: dict[str, Port]
    settings: dict[str, Any] = {}  # numerical settings with the paper's defaults
    built_from: list[str] = []  # model ids
    # the data that set constants built into the model's code: datum ids, or '<record>/<datum>'
    fitted_to: list[str] = []
    described_from: str | None = None  # "describes, indirectly": source it says the model is from
    runnable: bool = True
    not_runnable_reason: str | None = None
    from_words: bool = False  # made runnable from a description in words
    stochastic: bool = False
    software: bool = False  # runs the source's own code (a software record): its outputs have origin run
    variant_of: str | None = None  # the printed model this one corrects; its verdicts are reported apart
    corrections: list[Correction] = []  # what a variant corrects, each with its evidence
    # a scaling law printed with "~" and no prefactor: its values are judged on their shape only
    prefactor: Literal["stated", "unknown"] = "stated"
    # the reader's stand-in for an analysis the paper does not give (why): its verdicts are reported apart
    reconstructed: str | None = None
    scheme: Scheme | None = None  # its state graph and rates, where it is a kinetic scheme

    @model_validator(mode="after")
    def _reason_if_not_runnable(self) -> Model:
        if not self.runnable and not self.not_runnable_reason:
            raise ValueError(f"model {self.id}: not runnable needs a reason")
        if self.reconstructed is not None and not self.reconstructed.strip():
            raise ValueError(f"model {self.id}: reconstructed needs the reason the paper's own analysis cannot be used")
        return self


class AlignX(Strict):
    """Explicit bounded shift along a curve's x axis, with its stated basis (principle 4)."""

    max_shift: str  # value with unit (e.g. "0.5 s") matching the curve's x dimension
    basis: str  # citation or reason why this bounded shift is justified


class PipelineStage(Strict):
    """One stage of a multi-stage pipeline wiring existing models without copying equations."""

    id: str
    model: str  # local model id or '<record>/<model>'
    inputs: dict[str, str] = {}  # input symbol -> '<stage>.<port>', '$<pipeline_input>', local id, or '<record>/<id>'
    sweep: dict[str, str] = {}
    settings: dict[str, Any] = {}
    replicates: int | None = None
    quantities: dict[str, str] = {}  # optional '<record>/<quantity>' -> local quantity id


class FixedPoint(Strict):
    """Explicit bounded fixed-point iteration for coupled stages containing a feedback cycle."""

    stages: list[str]  # stage ids participating in the cycle
    variables: dict[str, str]  # '<stage>.<output_port>' -> initial datum/added/external id
    max_iter: int = 50
    tol: str = "1e-6"  # relative ("0.1%") or absolute convergence tolerance
    damping: float = 1.0  # relaxation factor in (0, 1]; 1.0 is plain Picard iteration


class Pipeline(Strict):
    """A composable multi-stage model wired across models or records by their typed Ports."""

    id: str
    name: str
    stages: list[PipelineStage]
    inputs: dict[str, Port] = {}  # optional exposed pipeline-level input ports
    outputs: dict[str, str]  # exposed output symbol -> '<stage>.<output_port>'
    quantities: dict[str, str] = {}  # '<record>/<quantity>' -> local quantity id
    fixed_point: FixedPoint | None = None
    basis: str | None = None
    note: str | None = None


class Run(Strict):
    """One model (or local pipeline), run once, on recorded inputs and settings."""

    id: str
    model: str | None = None
    pipeline: str | None = None
    inputs: dict[str, str] = {}  # input symbol -> datum, added, output, or '<stage_or_run>.<port>' id
    settings: dict[str, Any] = {}
    outputs: dict[str, str] = {}  # output symbol -> id for the produced datum
    sweep: dict[str, str] = {}  # input symbol -> table datum id whose *index* it takes, one run per point
    replicates: int | None = None  # a model with randomness: how many seeds (default 5); 1 otherwise
    specimen: str | None = None  # the specimen its outputs are of, where its inputs do not say (DECISIONS, Specimen identity)
    note: str | None = None


class Comparison(Strict):
    """A comparison is a run of the one model BoxGraph owns."""

    id: str
    purpose: ComparisonPurpose
    computed: str  # datum id (usually a run output)
    printed: str  # datum id (as printed)
    conditions_ok: str | None = None  # label: why differing conditions may still be compared
    align_x: AlignX | None = None  # optional explicit bounded shift along x for curve comparisons
    explained_by: str | None = None  # the question, or the corrected model, that explains its miss (DECISIONS, Tallies by cause)
    reported_only: MissingDataset | None = None  # cannot be rerun here: the data it would need; it gets no verdict
    note: str | None = None


class Refinement(Strict):
    """A refinement series over a numerical setting (Figure 5)."""

    id: str
    run: str
    setting: str
    factors: list[float] = [1, 2, 4, 8]
    mode: Literal["divide", "multiply"] = "divide"  # step size: divide; sample count: multiply
    output: str  # which output symbol to watch
    tolerance: str  # e.g. "1%" (relative) or "0.01" (absolute, output unit)
    tolerance_basis: str  # the paper's, or why it was chosen (labelled as added)
    tolerance_added: bool = True


class Question(Strict):
    id: str
    kind: QuestionKind
    about: list[str]  # ids of nodes it is about
    text: str
    citation: Citation | None = None
    # review by a person (DECISIONS, Review state): anything but `open` says who looked, and when
    status: Literal["open", "confirmed", "dismissed", "fixed_upstream"] = "open"
    reviewed_by: str | None = None
    reviewed_on: str | None = None  # the date, as written
    note: str | None = None  # what the reviewer found

    @model_validator(mode="after")
    def _reviewed(self) -> Question:
        if self.status != "open" and not (self.reviewed_by and self.reviewed_on):
            raise ValueError(f"question {self.id}: status {self.status} needs reviewed_by and reviewed_on")
        return self

    @property
    def is_open(self) -> bool:
        return self.status == "open" and self.kind != QuestionKind.bookkeeping


class Reference(Strict):
    id: str  # e.g. "ref-44"
    label: str  # the paper's own reference number or key
    text: str
    source: str | None = None  # source id, if it is in the record


class Relation(Strict):
    """A relation between two models (ModelAtlas). Model ids are global:
    '<source-id>/<model-id>'."""

    id: str
    kind: RelationKind
    a: str
    b: str
    mapping: dict[str, str] = {}  # b's symbol -> expression in a's symbols
    output_map: dict[str, str] = {}  # b's output symbol -> a's output symbol
    regime: dict[str, list[float]] = {}  # a's input symbol -> [lo, hi] for sampling
    limit: dict[str, str] = {}  # reduces_to: a's symbol -> value it tends to ("0", "oo")
    steps: list[str] = []  # derived_from: steps as the paper gives them
    provenance: Provenance
    citation: Citation | None = None  # stated: quote + page
    reason: str | None = None  # proposed: why
    assumptions: list[str] = []
    tolerance: float = 1e-6

    @model_validator(mode="after")
    def _prov(self) -> Relation:
        if self.provenance == Provenance.stated and (self.citation is None or not self.citation.quote):
            raise ValueError(f"relation {self.id}: stated relations need a quote and page")
        if self.provenance == Provenance.proposed and not self.reason:
            raise ValueError(f"relation {self.id}: proposed relations need a reason")
        return self


class CitedLink(Strict):
    """Which value of the cited source a cited datum is, named after both are in the record.
    It adds a link; the datum itself, as printed, is not changed."""

    datum: str  # a datum of this record
    from_source: str | None = None  # the source it comes from, if the datum itself does not say
    from_datum: str  # the datum in the cited source's record
    negated: bool = False  # the two papers print the value with opposite signs, by their own conventions
    evidence: str


class ContrastTarget(Strict):
    """One output target in a multi-output validation or paired-contrast bundle."""

    output: str
    operator: ContrastOperator | None = None
    against: str | None = None
    baseline_against: str | None = None
    perturbed_against: str | None = None
    expected_sign: Literal["+", "-", "0"] | None = None
    tolerance: str | None = None
    align_x: AlignX | None = None


class CrossValidation(Strict):
    """A model (or pipeline) of this record judged against a measurement or paired contrast printed
    in another record, or run as a forward prediction (04-synthesis, 05-building). Nothing of the
    other record is copied here: its values are read at build time."""

    id: str
    model: str | None = None  # a model of this record
    pipeline: str | None = None  # or a pipeline of this record
    inputs: dict[str, str] = {}  # input -> local id, '<record>/<datum>', or '<record>/<run>.<port>'
    baseline: dict[str, Any] | None = None  # reference condition inputs/settings for a paired contrast
    perturbed: dict[str, Any] | None = None  # perturbed condition overrides relative to baseline
    baseline_settings: dict[str, Any] = {}
    perturbed_settings: dict[str, Any] = {}
    operator: ContrastOperator | None = None  # contrast computed from (out_perturbed, out_baseline)
    sweep: dict[str, str] = {}  # input -> a table (here or '<record>/<datum>') whose index it takes
    settings: dict[str, Any] = {}
    replicates: int | None = None
    output: str | None = None  # the output symbol that predicts the measurement (omit when using targets)
    against: str | None = None  # '<record>/<datum>': scalar, curve, or printed contrast datum
    baseline_against: str | None = None  # '<record>/<datum>': empirical baseline datum for paired contrast
    perturbed_against: str | None = None  # '<record>/<datum>': empirical perturbed datum for paired contrast
    expected_sign: Literal["+", "-", "0"] | None = None  # qualitative directional or null-effect target
    tolerance: str | None = None  # explicit invariance tolerance when no empirical interval is given
    targets: list[ContrastTarget] = []  # optional multi-output / multi-series bundle checked jointly
    joint_envelope: bool = False  # if True, evaluate Cartesian corners of Added.alternatives
    align_x: AlignX | None = None  # optional explicit bounded shift along x for curve comparisons
    purpose: ComparisonPurpose = ComparisonPurpose.validation  # validation, fit_quality, or prediction
    quantities: dict[str, str] = {}  # '<record>/<quantity>' there -> the quantity here it is the same as
    conditions_ok: str | None = None  # label: why differing conditions may still be compared
    explained_by: str | None = None  # the question, or the corrected model, of this record that explains its miss
    reported_only: MissingDataset | None = None  # cannot be rerun here: the data it would need; it gets no verdict
    basis: str  # why this model is expected to predict that measurement or contrast
    note: str | None = None


# --------------------------------------------------------------------------
# One record = one source, read once
# --------------------------------------------------------------------------


class Declined(Strict):
    """A link a relate or validate job looked for and did not enter, with the reason (DECISIONS, Sources with
    no tested link). `with` names the other record, where there is one."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str
    job: Literal["relate", "validate"] | None = None
    with_: str | None = Field(default=None, alias="with")
    cause: Literal["no_shared_port", "no_shared_quantity", "no_citation", "other"]
    reason: str


class Record(Strict):
    source: Source
    quantities: list[Quantity] = []
    data: list[Datum] = []
    added: list[Added] = []
    models: list[Model] = []
    pipelines: list[Pipeline] = []
    runs: list[Run] = []
    comparisons: list[Comparison] = []
    refinements: list[Refinement] = []
    questions: list[Question] = []
    references: list[Reference] = []
    figures: list[FigureReading] = []
    reading_requests: list[ReadingRequest] = []
    relations: list[Relation] = []
    cited: list[CitedLink] = []
    validations: list[CrossValidation] = []
    declined: list[Declined] = []
