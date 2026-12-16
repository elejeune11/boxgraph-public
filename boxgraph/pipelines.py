"""Composable multi-stage model pipelines and cross-record port wiring (02-boxgraph.md, 04-synthesis.md).

Generic by construction (principle 12): wires models across stages and records
strictly by their typed Ports with full unit/scale conversion, explicit quantity
correspondences, deterministic topological execution, DAG cycle detection, and
optional bounded fixed-point iteration for coupled feedback stages.
"""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path
from typing import Any

import networkx as nx

from . import precision as P
from .engine import Builder, Value, parse_tolerance
from .schema import Pipeline, Run
from .store import LoadedRecord, model_by_id


class PipelineError(ValueError):
    """Any error in wiring, validating, or executing a pipeline (recorded as unchecked/problem, never crashes)."""


def stage_graph(pipeline: Pipeline) -> nx.DiGraph:
    """Directed graph of stage-to-stage dependencies within a pipeline."""
    G = nx.DiGraph()
    stage_ids = {s.id for s in pipeline.stages}
    for s in pipeline.stages:
        G.add_node(s.id)
    for s in pipeline.stages:
        for ref in (*s.inputs.values(), *s.sweep.values()):
            if isinstance(ref, str) and "." in ref and "/" not in ref and not ref.startswith("$"):
                up = ref.split(".", 1)[0]
                if up in stage_ids:
                    G.add_edge(up, s.id)
    return G


def find_stage_cycles(pipeline: Pipeline) -> list[tuple[str, ...]]:
    """Canonical sorted list of simple cycles among pipeline stages."""
    G = stage_graph(pipeline)
    cycles = {tuple(c[c.index(min(c)):] + c[:c.index(min(c))]) for c in nx.simple_cycles(G)}
    return sorted(cycles)


def validate_pipeline(
    pipeline: Pipeline,
    lr: LoadedRecord,
    node_ids: set[str],
    quantity_ids: set[str],
    check_unit,
) -> list[str]:
    """Static soundness checks for a Pipeline definition; returns error messages."""
    errs: list[str] = []
    where = f"pipeline {pipeline.id}"
    rec = lr.record
    models_by_id = {m.id: m for m in rec.models}
    for sym, port in pipeline.inputs.items():
        check_unit(f"{where} input port {sym}", port.unit, port.quantity)
    if not pipeline.stages:
        errs.append(f"{where}: must declare at least one stage")
        return errs
    if not pipeline.outputs:
        errs.append(f"{where}: must declare at least one output")

    stage_ids: set[str] = set()
    stages_by_id: dict[str, Any] = {}
    for st in pipeline.stages:
        if st.id in stage_ids:
            errs.append(f"{where}: duplicate stage id {st.id!r}")
        stage_ids.add(st.id)
        stages_by_id[st.id] = st
        if "/" in st.model:
            if st.model.count("/") != 1 or not st.model.split("/")[0] or not st.model.split("/")[1]:
                errs.append(f"{where} stage {st.id}: external model must be '<record>/<model>' (got {st.model!r})")
        else:
            if st.model not in models_by_id:
                errs.append(f"{where} stage {st.id}: unknown local model {st.model!r}")
        for there, here in st.quantities.items():
            if there.count("/") != 1:
                errs.append(f"{where} stage {st.id}: quantities: {there!r} must be '<record>/<quantity>'")
            if here not in quantity_ids:
                errs.append(f"{where} stage {st.id}: quantities: {here!r} is not a quantity of this record")

    for there, here in pipeline.quantities.items():
        if there.count("/") != 1:
            errs.append(f"{where}: quantities: {there!r} must be '<record>/<quantity>'")
        if here not in quantity_ids:
            errs.append(f"{where}: quantities: {here!r} is not a quantity of this record")

    # Validate stage input wires
    for st in pipeline.stages:
        swhere = f"{where} stage {st.id}"
        local_m = models_by_id.get(st.model) if "/" not in st.model else None
        if local_m is not None:
            given = set(st.inputs) | set(st.sweep)
            missing = sorted(set(local_m.inputs) - given)
            unknown = sorted(given - set(local_m.inputs))
            if missing or unknown:
                errs.append(f"{swhere}: inputs do not match model {local_m.id}: missing {missing}, unknown {unknown}")
        for sym, ref in {**st.inputs, **st.sweep}.items():
            if ref.startswith("$"):
                psym = ref[1:]
                if psym not in pipeline.inputs:
                    errs.append(f"{swhere}: input {sym} refers to unknown pipeline input {psym!r}")
            elif "/" in ref:
                if ref.count("/") != 1 or not ref.split("/")[0] or not ref.split("/")[1]:
                    errs.append(f"{swhere}: input {sym} external ref must be '<record>/<id>' (got {ref!r})")
            elif "." in ref:
                up_s, _, up_p = ref.partition(".")
                if up_s in stage_ids:
                    up_m_id = stages_by_id[up_s].model
                    if "/" not in up_m_id and up_m_id in models_by_id:
                        if up_p not in models_by_id[up_m_id].outputs:
                            errs.append(f"{swhere}: input {sym} refers to unknown output {up_p!r} of stage {up_s!r}")
                elif ref not in node_ids:
                    errs.append(f"{swhere}: input {sym} refers to unknown {ref!r}")
            elif ref not in node_ids and ref not in pipeline.inputs:
                errs.append(f"{swhere}: input {sym} refers to unknown {ref!r}")

    # Validate exposed outputs
    for osym, wire in pipeline.outputs.items():
        if "." not in wire:
            errs.append(f"{where}: output {osym} must name '<stage>.<output_port>' (got {wire!r})")
            continue
        st_id, _, port_sym = wire.partition(".")
        if st_id not in stage_ids:
            errs.append(f"{where}: output {osym} refers to unknown stage {st_id!r}")
        else:
            st_m_id = stages_by_id[st_id].model
            if "/" not in st_m_id and st_m_id in models_by_id and port_sym not in models_by_id[st_m_id].outputs:
                errs.append(f"{where}: output {osym} refers to unknown port {port_sym!r} of stage {st_id!r}")

    # Cycle detection & bounded fixed-point checks
    cycles = find_stage_cycles(pipeline)
    fp = pipeline.fixed_point
    if cycles and fp is None:
        for c in cycles:
            errs.append(f"{where}: stages form a cycle: {' -> '.join([*c, c[0]])}; "
                        "declare an explicit fixed_point block with max_iter and tol")
    if fp is not None:
        if fp.max_iter < 1:
            errs.append(f"{where}: fixed_point max_iter must be >= 1 (got {fp.max_iter})")
        if not (0.0 < fp.damping <= 1.0):
            errs.append(f"{where}: fixed_point damping must be in (0, 1] (got {fp.damping})")
        try:
            parse_tolerance(fp.tol)
        except ValueError as e:
            errs.append(f"{where}: fixed_point {e}")
        unknown_fp = sorted(set(fp.stages) - stage_ids)
        if unknown_fp:
            errs.append(f"{where}: fixed_point names unknown stages {unknown_fp}")
        for c in cycles:
            uncovered = sorted(set(c) - set(fp.stages))
            if uncovered:
                errs.append(f"{where}: cycle {' -> '.join([*c, c[0]])} has stages not covered by fixed_point: {uncovered}")
        if not fp.variables:
            errs.append(f"{where}: fixed_point needs at least one initial variable in `variables`")
        for var_key, init_ref in fp.variables.items():
            if "." not in var_key or var_key.split(".", 1)[0] not in stage_ids:
                errs.append(f"{where}: fixed_point variable {var_key!r} must be '<stage>.<port>'")
            if "/" not in init_ref and init_ref not in node_ids and init_ref not in pipeline.inputs:
                errs.append(f"{where}: fixed_point initial value {init_ref!r} for {var_key} is unknown")
    return errs


def resolve_external_value(
    records: dict[str, LoadedRecord],
    sound: set[str],
    evaluated: dict,
    key: str,
    overrides: dict[str, str] | None = None,
) -> tuple[Value, str]:
    """Resolve '<record>/<datum>' or '<record>/<run>.<port>' to (Value, canonical_local_id)."""
    if "/" not in key:
        raise PipelineError(f"external reference must be '<record>/<id>' (got {key!r})")
    rid, _, did = key.partition("/")
    if rid not in sound or rid not in evaluated:
        raise PipelineError(f"{rid} is not in the Synthesis")
    vals_map = evaluated[rid][0]
    ext = vals_map.get(did)
    canon = did
    if ext is None and "." in did and rid in records:
        run_id, _, port_sym = did.partition(".")
        run = next((r for r in records[rid].record.runs if r.id == run_id), None)
        if run is not None:
            oid = run.outputs.get(port_sym, did)
            ext = vals_map.get(oid)
            canon = oid
    if ext is None:
        raise PipelineError(f"{rid} has no datum or run output {did!r}")
    if overrides and key in overrides:
        try:
            p = P.parse(overrides[key])
        except P.PrintedError as e:
            raise PipelineError(f"invalid override {overrides[key]!r} for {key}: {e}") from None
        ext = replace(ext, value=p.value, printed=p)
    return ext, canon


def _match_quantity(
    src_rec: str,
    src_qty: str,
    dst_rec: str,
    dst_qty: str,
    owner_rec: str,
    qmap: dict[str, str],
    notes: list[str],
) -> None:
    """Verify quantity correspondence between src_rec/src_qty and dst_rec/dst_qty via owner_rec's qmap."""
    if src_rec == dst_rec and src_qty == dst_qty:
        return
    # Map both sides into owner_rec's quantity namespace
    src_in_owner = src_qty if src_rec == owner_rec else qmap.get(f"{src_rec}/{src_qty}")
    dst_in_owner = dst_qty if dst_rec == owner_rec else qmap.get(f"{dst_rec}/{dst_qty}")
    if src_in_owner is not None and dst_in_owner is not None and src_in_owner == dst_in_owner:
        if src_rec != owner_rec:
            notes.append(f"{src_rec}/{src_qty} = {owner_rec}/{src_in_owner}")
        if dst_rec != owner_rec:
            notes.append(f"{dst_rec}/{dst_qty} = {owner_rec}/{dst_in_owner}")
        return
    raise PipelineError(
        f"say how {src_rec}/{src_qty} matches {dst_rec}/{dst_qty} in `quantities`"
    )


def execute_pipeline(
    sid: str,
    lr: LoadedRecord,
    pipeline: Pipeline,
    records: dict[str, LoadedRecord],
    sound: set[str],
    evaluated: dict,
    *,
    pipeline_inputs: dict[str, Value] | None = None,
    pipeline_input_refs: dict[str, str] | None = None,
    pipeline_sweep: dict[str, Value] | None = None,
    settings_override: dict[str, Any] | None = None,
    extra_quantities: dict[str, str] | None = None,
    overrides: dict[str, str] | None = None,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    """Execute a Pipeline in topological order (with optional bounded fixed-point SCC solving).

    Returns {
        "outputs": {out_sym: Value},
        "notes": list[str],
        "added_inputs": list[str],
        "upstream_refs": list[str],
        "fixed_point": dict | None,
    }.
    """
    stages_by_id = {s.id: s for s in pipeline.stages}
    G = stage_graph(pipeline)
    notes: list[str] = []
    added_inputs: set[str] = set()
    upstream_refs: set[str] = set()
    if pipeline_input_refs:
        upstream_refs.update(pipeline_input_refs.values())
    qmap_base = {**pipeline.quantities, **(extra_quantities or {})}
    p_ins = dict(pipeline_inputs or {})
    p_sweeps = dict(pipeline_sweep or {})
    ov = dict(overrides or {})

    # Deterministic SCC condensation in topological order
    sccs = [sorted(c) for c in nx.strongly_connected_components(G)]
    sccs.sort(key=lambda c: c[0])
    node_to_scc = {n: idx for idx, comp in enumerate(sccs) for n in comp}
    cond = nx.DiGraph()
    for idx in range(len(sccs)):
        cond.add_node(idx)
    for u, v_ in G.edges():
        su, sv = node_to_scc[u], node_to_scc[v_]
        if su != sv:
            cond.add_edge(su, sv)
    ordered_sccs: list[list[str]] = []
    done_scc: set[int] = set()
    while len(done_scc) < len(sccs):
        ready = sorted(
            (i for i in range(len(sccs)) if i not in done_scc and set(cond.predecessors(i)) <= done_scc),
            key=lambda i: sccs[i][0],
        )
        if not ready:
            raise PipelineError(f"pipeline {pipeline.id}: internal cycle ordering failure")
        for i in ready:
            ordered_sccs.append(sccs[i])
            done_scc.add(i)

    # Map '<stage>.<port>' -> (Value, producing_record_id)
    stage_vals: dict[str, tuple[Value, str]] = {}

    def _resolve_stage_model(st) -> tuple[str, LoadedRecord, Any]:
        if "/" in st.model:
            rid, _, mid = st.model.partition("/")
            if rid not in sound or rid not in records:
                raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: record {rid!r} is not in the Synthesis")
            tlr = records[rid]
            tm = model_by_id(tlr, mid)
            if tm is None:
                raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: {rid} has no model {mid!r}")
            return rid, tlr, tm
        tm = model_by_id(lr, st.model)
        if tm is None:
            raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: unknown local model {st.model!r}")
        return sid, lr, tm

    def _resolve_raw_ref(ref: str) -> tuple[Value, str]:
        if ref.startswith("$"):
            psym = ref[1:]
            if psym not in p_ins:
                raise PipelineError(f"pipeline {pipeline.id}: missing pipeline input {psym!r}")
            return p_ins[psym], sid
        if ref in stage_vals:
            return stage_vals[ref]
        if "/" in ref:
            rid = ref.split("/", 1)[0]
            vobj, canon = resolve_external_value(records, sound, evaluated, ref, overrides=ov)
            upstream_refs.add(f"{rid}/{canon}")
            if vobj.kind == "added":
                added_inputs.add(f"{rid}/{canon}")
            return vobj, rid
        # Bare ref: pipeline input or local value
        if ref in p_ins and ref not in evaluated[sid][0]:
            return p_ins[ref], sid
        if ref in evaluated[sid][0]:
            vobj = evaluated[sid][0][ref]
            if ref in ov:
                try:
                    p = P.parse(ov[ref])
                except P.PrintedError as e:
                    raise PipelineError(f"invalid override {ov[ref]!r} for {ref}: {e}") from None
                vobj = replace(vobj, value=p.value, printed=p)
            upstream_refs.add(f"{sid}/{ref}")
            if vobj.kind == "added":
                added_inputs.add(ref)
            return vobj, sid
        if ref in p_ins:
            return p_ins[ref], sid
        raise PipelineError(f"pipeline {pipeline.id}: unknown reference {ref!r}")

    def _run_stage(st) -> None:
        target_sid, target_lr, target_model = _resolve_stage_model(st)
        qmap = {**qmap_base, **st.quantities}
        local_vals: dict[str, Value] = {}
        run_inputs: dict[str, str] = {}
        run_sweep: dict[str, str] = {}
        for sym, ref in st.inputs.items():
            if sym not in target_model.inputs:
                raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: model {st.model} has no input {sym!r}")
            want_port = target_model.inputs[sym]
            # Check if ref is swept via pipeline_sweep
            if ref.startswith("$") and ref[1:] in p_sweeps:
                sv = p_sweeps[ref[1:]]
                _match_quantity(sid, sv.index_quantity or sv.quantity, target_sid, want_port.quantity, sid, qmap, notes)
                key_s = f"__sweep_{sym}"
                local_vals[key_s] = replace(sv, id=key_s, index_quantity=want_port.quantity)
                run_sweep[sym] = key_s
                continue
            vobj, src_rec = _resolve_raw_ref(ref)
            _match_quantity(src_rec, vobj.quantity, target_sid, want_port.quantity, sid, qmap, notes)
            upd: dict[str, Any] = {"quantity": want_port.quantity}
            if want_port.curve and vobj.index_quantity:
                _match_quantity(src_rec, vobj.index_quantity, target_sid, want_port.curve.quantity, sid, qmap, notes)
                upd["index_quantity"] = want_port.curve.quantity
            key_i = f"__in_{sym}"
            local_vals[key_i] = replace(vobj, id=key_i, **upd)
            run_inputs[sym] = key_i
        for sym, ref in st.sweep.items():
            if sym not in target_model.inputs:
                raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: model {st.model} has no sweep input {sym!r}")
            want_port = target_model.inputs[sym]
            vobj, src_rec = _resolve_raw_ref(ref)
            _match_quantity(src_rec, vobj.index_quantity or "", target_sid, want_port.quantity, sid, qmap, notes)
            key_s = f"__sweep_{sym}"
            local_vals[key_s] = replace(vobj, id=key_s, index_quantity=want_port.quantity)
            run_sweep[sym] = key_s

        st_settings = dict(st.settings)
        if settings_override:
            for k, val in settings_override.items():
                if k in target_model.settings:
                    st_settings[k] = val
        out_map = {osym: f"{st.id}.{osym}" for osym in target_model.outputs}
        b = Builder(target_lr, cache_dir=cache_dir)
        rr, new = b._do_run(
            Run(id=f"pipeline {pipeline.id} stage {st.id}", model=target_model.id,
                inputs=run_inputs, sweep=run_sweep, settings=st_settings,
                outputs=out_map, replicates=st.replicates),
            local_vals,
        )
        if not rr.ok:
            raise PipelineError(f"pipeline {pipeline.id} stage {st.id}: {rr.error or 'stage failed'}")
        for oid in out_map.values():
            stage_vals[oid] = (new[oid], target_sid)

    fp_info: dict[str, Any] | None = None
    for comp in ordered_sccs:
        is_cyclic = len(comp) > 1 or G.has_edge(comp[0], comp[0])
        if not is_cyclic:
            _run_stage(stages_by_id[comp[0]])
            continue
        fp = pipeline.fixed_point
        if fp is None or not (set(comp) <= set(fp.stages)):
            raise PipelineError(f"pipeline {pipeline.id}: stages {comp} form a cycle without a covering fixed_point block")
        if fp.max_iter < 1 or not (0.0 < fp.damping <= 1.0):
            raise PipelineError(f"pipeline {pipeline.id}: invalid fixed_point settings")
        try:
            is_rel, tval = parse_tolerance(fp.tol)
        except ValueError as e:
            raise PipelineError(f"pipeline {pipeline.id}: fixed_point {e}") from None
        # Seed initial variables
        for var_key, init_ref in sorted(fp.variables.items()):
            vobj, src_rec = _resolve_raw_ref(init_ref)
            stage_vals[var_key] = (vobj, src_rec)
        converged = False
        last_err = float("inf")
        iters = 0
        for it in range(1, fp.max_iter + 1):
            iters = it
            prev = {}
            for vk in sorted(fp.variables):
                pv = stage_vals[vk][0]
                if pv.is_table or pv.value is None or not math.isfinite(pv.value):
                    raise PipelineError(f"pipeline {pipeline.id}: fixed_point variable {vk} is not a finite scalar")
                prev[vk] = pv.value
            for st_id in comp:
                _run_stage(stages_by_id[st_id])
            max_err = 0.0
            for vk in sorted(fp.variables):
                cur_val, cur_rec = stage_vals[vk]
                if cur_val.is_table or cur_val.value is None or not math.isfinite(cur_val.value):
                    raise PipelineError(f"pipeline {pipeline.id}: fixed_point produced non-finite value for {vk}")
                old_v = prev[vk]
                new_v = fp.damping * cur_val.value + (1.0 - fp.damping) * old_v
                if fp.damping < 1.0:
                    stage_vals[vk] = (replace(cur_val, value=new_v), cur_rec)
                err = abs(new_v - old_v) / max(abs(new_v), 1e-300) if is_rel else abs(new_v - old_v)
                max_err = max(max_err, err)
            last_err = max_err
            if max_err <= tval:
                converged = True
                break
        if not converged:
            raise PipelineError(
                f"pipeline {pipeline.id}: fixed-point iteration did not converge in {fp.max_iter} iterations "
                f"(residual {last_err:.3g} > tol {fp.tol})"
            )
        fp_info = {"converged": True, "iterations": iters, "residual": last_err, "tol": fp.tol}

    # Expose outputs in owner record's quantity namespace
    out_vals: dict[str, Value] = {}
    for osym, wire in pipeline.outputs.items():
        if wire not in stage_vals:
            raise PipelineError(f"pipeline {pipeline.id}: output {osym} wire {wire!r} was not produced")
        vobj, src_rec = stage_vals[wire]
        if src_rec != sid:
            local_q = qmap_base.get(f"{src_rec}/{vobj.quantity}")
            if local_q:
                notes.append(f"{src_rec}/{vobj.quantity} = {sid}/{local_q}")
                vobj = replace(vobj, quantity=local_q)
            if vobj.index_quantity:
                local_iq = qmap_base.get(f"{src_rec}/{vobj.index_quantity}")
                if local_iq:
                    notes.append(f"{src_rec}/{vobj.index_quantity} = {sid}/{local_iq}")
                    vobj = replace(vobj, index_quantity=local_iq)
        out_vals[osym] = vobj

    return {
        "outputs": out_vals,
        "notes": sorted(set(notes)),
        "added_inputs": sorted(added_inputs),
        "upstream_refs": sorted(upstream_refs),
        "fixed_point": fp_info,
    }
