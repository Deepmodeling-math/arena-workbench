#!/usr/bin/env python3
"""
Roadmap v2 Recursive AND-OR Reduction Tree Verifier & Closure Evaluator.

Extends Deepmodeling-math's `scripts/verify_pr.py` (v1) with:
  1. Backward-compatibility guarantee: verifies `canonical_roadmap_bindings_hash` stays
     100% invariant when Roadmap v2 metadata/subgoals/routes are added to v1 roadmap.json.
  2. Multi-level recursive AND-OR reduction validation (milestones AND subgoals can each
     declare competing OR routes, and each route's AND children can be proved directly or
     reduced recursively).
  3. Global cycle detection across milestone dependencies + reduction parent→child trees.
  4. Recursive anti-vacuity static checks (rejects empty children, `False`/`True`, forbidden
     tokens, self-reference to target Prop, duplicate children).
  5. Lean 4 kernel probe generator (`example : (C1) → ... → (Target) := red_decl` and
     independent subgoal proof checks `example : SubTarget := sub_proof`) ready to plug into
     `verify_pr.py` when Lean 4.34.1 runs in CI.
  6. Exact AND-OR closure & weighted progress evaluation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


CHILD_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_'.]*$")
FORBIDDEN_CHILD_NAMES = {"False", "True"}
FORBIDDEN_PROOF_TOKENS = {
    "sorry",
    "sorryAx",
    "admit",
    "axiom",
    "unsafe",
    "implemented_by",
    "extern",
    "native_decide",
    "bv_decide",
    "ofReduceBool",
    "trustCompiler",
    "macro",
    "macro_rules",
    "elab",
    "elab_rules",
    "syntax",
    "declare_syntax_cat",
}


def canonical_roadmap_bindings_hash(roadmap_data: dict) -> str:
    """Exact replica of verify_pr.py's immutable binding hash (ignoring live graph-only blueprint_decomp nodes)."""
    immutable = {
        "repo": roadmap_data.get("repo"),
        "lean_toolchain": roadmap_data.get("lean_toolchain"),
        "spec_files": roadmap_data.get("spec_files", []),
        "milestones": [
            {
                "id": m.get("id"),
                "file": m.get("file"),
                "declarations": m.get("declarations", []),
                "bindings": m.get("bindings", []),
            }
            for m in roadmap_data.get("milestones", [])
            if not m.get("blueprint_decomp")
        ],
    }
    payload = json.dumps(immutable, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def canonical_roadmap_bindings_hash_frontier(roadmap_data: dict) -> str:
    """
    Exact replica of Track A Frontier-Dominated verify_pr.py hash (e.g. t3-qinfo-zauner),
    locking tier_id, weight, depends_on, allow_disproof, disproof_decl, dominates_all.
    """
    immutable_milestones = []
    for m in roadmap_data.get("milestones", []):
        if m.get("blueprint_decomp"):
            continue
        norm_bindings = []
        for b in m.get("bindings", []):
            norm_bindings.append(
                {
                    "target_prop": b.get("target_prop"),
                    "proof_decl": b.get("proof_decl"),
                    "proof_aliases": b.get("proof_aliases", []),
                    "allow_disproof": bool(b.get("allow_disproof", m.get("allow_disproof", False))),
                    "disproof_decl": b.get("disproof_decl", m.get("disproof_decl")),
                    "disproof_aliases": b.get("disproof_aliases", []),
                    "dominates_all": bool(b.get("dominates_all", m.get("dominates_all", False))),
                    "reduction_decls": b.get("reduction_decls", []),
                }
            )
        immutable_milestones.append(
            {
                "id": m.get("id"),
                "tier_id": m.get("tier_id"),
                "weight": m.get("weight"),
                "file": m.get("file"),
                "depends_on": m.get("depends_on", []),
                "declarations": m.get("declarations", []),
                "allow_disproof": bool(m.get("allow_disproof", False)),
                "disproof_decl": m.get("disproof_decl"),
                "dominates_all": bool(m.get("dominates_all", False)),
                "bindings": norm_bindings,
            }
        )
    immutable = {
        "repo": roadmap_data.get("repo"),
        "lean_toolchain": roadmap_data.get("lean_toolchain"),
        "spec_files": roadmap_data.get("spec_files", []),
        "milestones": immutable_milestones,
    }
    payload = json.dumps(immutable, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def validate_reduction_children(
    node_id: str,
    target_prop: str,
    red_decl: str,
    children: object,
) -> list[str]:
    """Statically validate that a reduction's children list is non-empty, safe, and non-vacuous."""
    errors: list[str] = []
    if not isinstance(children, list) or len(children) == 0:
        return [
            f"Reduction `{red_decl}` ({node_id}) must register a non-empty `children` list."
        ]

    target_stripped = (target_prop or "").strip()
    target_short = target_stripped.rsplit(".", 1)[-1] if CHILD_IDENT_RE.match(target_stripped) else None
    seen: set[str] = set()

    for idx, child in enumerate(children):
        if not isinstance(child, str) or not child.strip():
            errors.append(f"Reduction `{red_decl}` ({node_id}) child #{idx + 1} must be a non-empty string.")
            continue
        c = child.strip()
        if not CHILD_IDENT_RE.match(c):
            errors.append(
                f"Reduction `{red_decl}` ({node_id}) child `{c}` must be a qualified Lean Prop identifier."
            )
            continue
        bad_toks = sorted(set(c.split(".")).intersection(FORBIDDEN_PROOF_TOKENS))
        if bad_toks:
            errors.append(f"Reduction `{red_decl}` ({node_id}) child `{c}` contains forbidden token(s): {bad_toks}.")
            continue
        short = c.rsplit(".", 1)[-1]
        if c in FORBIDDEN_CHILD_NAMES or short in FORBIDDEN_CHILD_NAMES:
            errors.append(
                f"Reduction `{red_decl}` ({node_id}) forbids trivial/vacuous child `{c}` (`False`/`True`)."
            )
            continue
        if target_stripped and (c == target_stripped or (target_short is not None and short == target_short)):
            errors.append(
                f"Reduction `{red_decl}` ({node_id}) forbids self-referential child `{c}` matching target `{target_stripped}`."
            )
            continue
        if c in seen:
            errors.append(f"Reduction `{red_decl}` ({node_id}) lists duplicate child `{c}`.")
            continue
        seen.add(c)

    return errors


def detect_cycles(adj: dict[str, list[str]]) -> list[list[str]]:
    """Detect directed cycles in an adjacency list using DFS; return unique cycle paths."""
    color: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    stack: list[str] = []
    cycles: list[list[str]] = []

    def dfs(u: str) -> None:
        color[u] = 1
        stack.append(u)
        for v in adj.get(u, []):
            st = color.get(v, 0)
            if st == 1:
                idx = stack.index(v)
                cycles.append(stack[idx:] + [v])
            elif st == 0:
                dfs(v)
        stack.pop()
        color[u] = 2

    for node in sorted(adj.keys()):
        if color.get(node, 0) == 0:
            dfs(node)
    return cycles


def validate_roadmap_v2(
    roadmap: dict,
    base_v1_roadmap: dict | None = None,
    available_decls: set[str] | None = None,
) -> dict[str, Any]:
    """
    Validate a Roadmap v2 document (or merged v1+overlay document).

    Checks:
      - v1 canonical_roadmap_bindings_hash preservation (if base_v1_roadmap provided)
      - Unique node IDs across milestones + subgoals
      - Valid milestone `depends_on` references and DAG acyclicity
      - Recursive AND-OR reductions on both milestones and subgoals (anti-vacuity, route IDs, child links)
      - Acyclicity of reduction parent→child graph (prevents circular reductions A→B→A)
      - Optional presence check against `available_decls` for non-PROPOSED routes/proofs
    """
    errors: list[str] = []
    warnings: list[str] = []

    # 1. v1 binding hash compatibility check
    head_hash = canonical_roadmap_bindings_hash(roadmap)
    base_hash = canonical_roadmap_bindings_hash(base_v1_roadmap) if base_v1_roadmap else None
    bindings_compatible = (base_hash is None) or (head_hash == base_hash)
    if not bindings_compatible:
        errors.append(
            f"Roadmap v2 modifies immutable v1 milestone bindings: "
            f"{head_hash[:12]} != {base_hash[:12]}"
        )

    milestones = roadmap.get("milestones", [])
    subgoals = roadmap.get("subgoals", [])
    if not isinstance(milestones, list) or not milestones:
        errors.append("`milestones` must be a non-empty list.")
        return {
            "ok": False,
            "errors": errors,
            "warnings": warnings,
            "bindings_hash": head_hash,
            "bindings_compatible": bindings_compatible,
        }

    # 2. Index nodes & verify unique IDs
    milestone_by_id: dict[str, dict] = {}
    subgoal_by_id: dict[str, dict] = {}
    subgoal_by_prop: dict[str, dict] = {}
    all_nodes: dict[str, dict] = {}

    for m in milestones:
        mid = m.get("id")
        if not mid:
            errors.append("Milestone missing `id`.")
            continue
        if mid in all_nodes:
            errors.append(f"Duplicate node id `{mid}`.")
            continue
        milestone_by_id[mid] = m
        all_nodes[mid] = m

    for sg in subgoals:
        sid = sg.get("id")
        if not sid:
            errors.append("Subgoal missing `id`.")
            continue
        if sid in all_nodes:
            errors.append(f"Duplicate node id `{sid}`.")
            continue
        subgoal_by_id[sid] = sg
        all_nodes[sid] = sg
        tprop = (sg.get("target_prop") or "").strip()
        if tprop:
            subgoal_by_prop[tprop] = sg

    # 3. Milestone dependency graph acyclicity
    dep_adj: dict[str, list[str]] = {nid: [] for nid in all_nodes}
    for nid, node in all_nodes.items():
        for dep in node.get("depends_on", []) or []:
            if dep not in all_nodes:
                errors.append(f"Node `{nid}` depends_on unknown node `{dep}`.")
            else:
                dep_adj[dep].append(nid)

    for cyc in detect_cycles(dep_adj):
        errors.append(f"Dependency cycle detected: {' → '.join(cyc)}")

    # 4. Recursive reduction tree checks (both milestones and subgoals)
    red_adj: dict[str, list[str]] = {nid: [] for nid in all_nodes}
    seen_route_ids: set[str] = set()
    reduction_checks: list[dict] = []
    subgoal_proof_checks: list[dict] = []

    def check_node_reductions(nid: str, node: dict, is_milestone: bool) -> None:
        default_target = ""
        if is_milestone:
            bindings = node.get("bindings", []) or []
            if bindings:
                default_target = bindings[0].get("target_prop", "")
        else:
            default_target = node.get("target_prop", "")

        for r_idx, route in enumerate(node.get("reductions", []) or []):
            if not isinstance(route, dict):
                errors.append(f"Node `{nid}` reduction #{r_idx} must be an object.")
                continue
            decl = (route.get("decl") or "").strip()
            if not decl:
                errors.append(f"Node `{nid}` reduction #{r_idx} missing `decl`.")
                continue
            rid = route.get("route_id") or f"{nid}::route-{r_idx + 1}"
            if rid in seen_route_ids:
                errors.append(f"Duplicate route_id `{rid}`.")
            seen_route_ids.add(rid)

            target_prop = (route.get("target_prop") or default_target).strip()
            children = route.get("children")
            child_errs = validate_reduction_children(nid, target_prop, decl, children)
            errors.extend(child_errs)

            route_status = str(route.get("status", "VERIFIED_REDUCTION")).upper()
            if available_decls is not None and route_status not in {"PROPOSED", "DRAFT"}:
                if decl not in available_decls:
                    errors.append(
                        f"Active/verified reduction `{decl}` ({nid}/{rid}) not found in Lean Proofs declarations."
                    )

            child_ids = route.get("child_ids") or []
            if child_ids and isinstance(children, list) and len(child_ids) != len(children):
                errors.append(
                    f"Reduction `{decl}` ({nid}/{rid}) has {len(child_ids)} `child_ids` != {len(children)} `children`."
                )

            resolved_child_ids: list[str] = []
            for idx_c, c_prop in enumerate(children or []):
                cid = child_ids[idx_c] if idx_c < len(child_ids) else None
                if cid:
                    if cid not in subgoal_by_id:
                        errors.append(f"Reduction `{decl}` ({nid}/{rid}) references unknown subgoal id `{cid}`.")
                    else:
                        resolved_child_ids.append(cid)
                        red_adj[nid].append(cid)
                elif c_prop in subgoal_by_prop:
                    cid = subgoal_by_prop[c_prop]["id"]
                    resolved_child_ids.append(cid)
                    red_adj[nid].append(cid)

            if not child_errs:
                reduction_checks.append(
                    {
                        "node_id": nid,
                        "route_id": rid,
                        "status": route_status,
                        "target_prop": target_prop,
                        "decl": decl,
                        "children": [c.strip() for c in children],
                        "child_ids": resolved_child_ids,
                    }
                )

    for mid, m in milestone_by_id.items():
        check_node_reductions(mid, m, is_milestone=True)

    for sid, sg in subgoal_by_id.items():
        parent_id = sg.get("parent_id")
        if parent_id and parent_id not in all_nodes:
            errors.append(f"Subgoal `{sid}` references unknown parent_id `{parent_id}`.")
        check_node_reductions(sid, sg, is_milestone=False)

        sg_status = str(sg.get("status", "OPEN")).upper()
        pdecl = sg.get("proof_decl")
        tprop = (sg.get("target_prop") or "").strip()
        if sg_status == "DONE":
            if not pdecl:
                errors.append(f"Subgoal `{sid}` is marked DONE but has no `proof_decl`.")
            else:
                subgoal_proof_checks.append({"node_id": sid, "target_prop": tprop, "proof_decl": pdecl})
                if available_decls is not None and pdecl not in available_decls:
                    errors.append(f"Subgoal `{sid}` DONE proof_decl `{pdecl}` not found in Lean Proofs.")

    for cyc in detect_cycles(red_adj):
        errors.append(f"Reduction tree cycle detected: {' → '.join(cyc)}")

    # 5. Evaluate recursive AND-OR closure & progress
    closure = evaluate_and_or_tree(roadmap)

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "bindings_hash": head_hash,
        "bindings_compatible": bindings_compatible,
        "reduction_checks": reduction_checks,
        "subgoal_proof_checks": subgoal_proof_checks,
        "closure": closure,
    }


def evaluate_and_or_tree(roadmap: dict) -> dict[str, Any]:
    """
    Compute recursive AND-OR closure, route progress, topological layers,
    unlocked frontier, and critical path for a Roadmap v2 tree.
    """
    milestones = roadmap.get("milestones", [])
    subgoals = roadmap.get("subgoals", [])
    milestone_by_id = {m["id"]: m for m in milestones if "id" in m}
    subgoal_by_id = {s["id"]: s for s in subgoals if "id" in s}
    subgoal_by_prop = {
        (s.get("target_prop") or "").strip(): s for s in subgoals if s.get("target_prop")
    }
    all_nodes: dict[str, dict] = {**milestone_by_id, **subgoal_by_id}

    memo_prog: dict[str, float] = {}
    memo_closed: dict[str, bool] = {}
    visiting: set[str] = set()

    def resolve_route_children(route: dict) -> list[str]:
        cids = route.get("child_ids") or []
        if cids:
            return [c for c in cids if c in all_nodes]
        out: list[str] = []
        for cp in route.get("children") or []:
            sg = subgoal_by_prop.get(str(cp).strip())
            if sg:
                out.append(sg["id"])
        return out

    def eval_node(nid: str) -> tuple[bool, float]:
        if nid in memo_prog:
            return memo_closed[nid], memo_prog[nid]
        if nid in visiting:
            return False, 0.0
        visiting.add(nid)
        node = all_nodes[nid]
        st = str(node.get("status", "OPEN")).upper()
        if st == "DONE":
            memo_closed[nid] = True
            memo_prog[nid] = 1.0
            visiting.remove(nid)
            return True, 1.0

        best_prog = 0.0
        any_verified_route_closed = False
        for route in node.get("reductions", []) or []:
            r_status = str(route.get("status", "VERIFIED_REDUCTION")).upper()
            cids = resolve_route_children(route)
            if not cids:
                continue
            total_w = 0.0
            done_w = 0.0
            all_children_closed = True
            for cid in cids:
                c_closed, c_prog = eval_node(cid)
                w = float(all_nodes[cid].get("weight", 1.0) or 1.0)
                total_w += w
                done_w += w * c_prog
                if not c_closed:
                    all_children_closed = False
            route_prog = (done_w / total_w) if total_w > 0 else 0.0
            # Only verified/active routes count toward formal closure; proposed routes still report planning coverage separately
            if r_status in {"VERIFIED_REDUCTION", "ACTIVE", "CLOSED"}:
                if route_prog > best_prog:
                    best_prog = route_prog
                if all_children_closed:
                    any_verified_route_closed = True

        memo_closed[nid] = any_verified_route_closed
        memo_prog[nid] = 1.0 if any_verified_route_closed else round(best_prog, 4)
        visiting.remove(nid)
        return memo_closed[nid], memo_prog[nid]

    node_eval: dict[str, dict] = {}
    for nid in all_nodes:
        closed, prog = eval_node(nid)
        node_eval[nid] = {"closed": closed, "progress": prog}

    # Topological layering on top-level milestones
    m_layers: dict[str, int] = {}

    def get_layer(mid: str, seen: set[str]) -> int:
        if mid in m_layers:
            return m_layers[mid]
        if mid in seen:
            return 0
        seen.add(mid)
        deps = [d for d in (milestone_by_id[mid].get("depends_on") or []) if d in milestone_by_id]
        layer = 0 if not deps else 1 + max(get_layer(d, seen) for d in deps)
        m_layers[mid] = layer
        return layer

    for mid in milestone_by_id:
        get_layer(mid, set())

    # Unlocked frontier: OPEN milestones whose hard dependencies are all DONE/closed
    unlocked_frontier: list[str] = []
    for m in milestones:
        mid = m["id"]
        st = str(m.get("status", "OPEN")).upper()
        if st in {"DONE"} or node_eval[mid]["closed"]:
            continue
        deps = [d for d in (m.get("depends_on") or []) if d in milestone_by_id]
        if all(str(milestone_by_id[d].get("status", "")).upper() == "DONE" or node_eval[d]["closed"] for d in deps):
            unlocked_frontier.append(mid)

    # Critical path: longest chain of unclosed milestones ending at a sink (typically M5)
    cp_memo: dict[str, list[str]] = {}

    def best_open_path_to(mid: str, seen: set[str]) -> list[str]:
        if mid in cp_memo:
            return cp_memo[mid]
        if mid in seen:
            return []
        seen.add(mid)
        is_closed = node_eval[mid]["closed"]
        deps = [d for d in (milestone_by_id[mid].get("depends_on") or []) if d in milestone_by_id]
        best_pre: list[str] = []
        for d in deps:
            cand = best_open_path_to(d, set(seen))
            if len(cand) > len(best_pre):
                best_pre = cand
        res = best_pre if is_closed else best_pre + [mid]
        cp_memo[mid] = res
        return res

    # Prefer sinks (milestones nobody else depends on)
    depended_by = {d for m in milestones for d in (m.get("depends_on") or [])}
    sinks = [m["id"] for m in milestones if m["id"] not in depended_by] or list(milestone_by_id.keys())
    critical_path: list[str] = []
    for s in sinks:
        cand = best_open_path_to(s, set())
        if len(cand) > len(critical_path):
            critical_path = cand

    # Strict milestone vs weighted AND-OR summary
    m_total = len(milestones)
    m_done = sum(1 for m in milestones if str(m.get("status", "")).upper() == "DONE")
    total_weight = sum(float(m.get("weight", 1.0) or 1.0) for m in milestones)
    verified_weight = sum(
        float(m.get("weight", 1.0) or 1.0) * node_eval[m["id"]]["progress"]
        for m in milestones
    )

    return {
        "node_eval": node_eval,
        "milestone_layers": m_layers,
        "unlocked_frontier": unlocked_frontier,
        "critical_path": critical_path,
        "strict_done": m_done,
        "strict_total": m_total,
        "weighted_progress": round((verified_weight / total_weight) if total_weight > 0 else 0.0, 4),
    }


def audit_reduction_hygiene(
    roadmap: dict,
    proof_sources: dict[str, str] | None = None,
) -> dict[str, Any]:
    """
    Deterministic Red-Team Reduction Hygiene Auditor (ProofMesh parity).

    Checks structural anti-gaming / vacuity flaws across all milestones & subgoals:
      - SINGLE_CHILD_SPLIT: reduction lists only 1 child (degenerate rename / pass-through)
      - DUPLICATE_CHILD: reduction lists the same child Prop multiple times
      - CHILD_EQUALS_PARENT: child Prop duplicates parent target_prop
      - GLUE_UNUSED_CHILD: when `proof_sources` maps `decl -> Lean code`, checks that every
        child hypothesis binder (`h1`, `h2`, ... or child short name) is referenced in the proof body
      - DEPENDS_ON_CYCLE: cycle in milestone/subgoal depends_on graph
    """
    findings: list[dict[str, Any]] = []
    sources = proof_sources or {}

    milestones = roadmap.get("milestones", []) or []
    subgoals = roadmap.get("subgoals", []) or []
    all_nodes: list[tuple[dict, bool]] = [(m, True) for m in milestones] + [(s, False) for s in subgoals]
    node_ids = {n["id"] for n, _ in all_nodes if isinstance(n, dict) and "id" in n}

    # Cycle check on depends_on
    dep_adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    for n, _ in all_nodes:
        nid = n.get("id")
        if not nid:
            continue
        for d in n.get("depends_on", []) or []:
            if d in dep_adj:
                dep_adj[d].append(nid)
    for cyc in detect_cycles(dep_adj):
        findings.append({
            "code": "DEPENDS_ON_CYCLE",
            "severity": "error",
            "node_id": cyc[0],
            "detail": f"Dependency cycle detected: {' → '.join(cyc)}",
        })

    for node, is_ms in all_nodes:
        nid = node.get("id", "?")
        default_target = ""
        if is_ms:
            bs = node.get("bindings", []) or []
            if bs and isinstance(bs[0], dict):
                default_target = (bs[0].get("target_prop") or "").strip()
        else:
            default_target = (node.get("target_prop") or "").strip()

        for r_idx, route in enumerate(node.get("reductions", []) or []):
            if not isinstance(route, dict):
                continue
            rid = route.get("route_id") or f"{nid}::route-{r_idx + 1}"
            decl = (route.get("decl") or "").strip()
            target_prop = (route.get("target_prop") or default_target).strip()
            target_short = target_prop.rsplit(".", 1)[-1] if CHILD_IDENT_RE.match(target_prop) else ""
            children = [str(c).strip() for c in (route.get("children") or []) if str(c).strip()]

            if len(children) == 1:
                findings.append({
                    "code": "SINGLE_CHILD_SPLIT",
                    "severity": "warning",
                    "node_id": nid,
                    "route_id": rid,
                    "decl": decl,
                    "detail": f"Reduction `{decl}` splits `{nid}` into only 1 child (`{children[0]}`): degenerate single-child split.",
                })

            seen: set[str] = set()
            for c in children:
                if c in seen:
                    findings.append({
                        "code": "DUPLICATE_CHILD",
                        "severity": "error",
                        "node_id": nid,
                        "route_id": rid,
                        "decl": decl,
                        "detail": f"Reduction `{decl}` lists duplicate child `{c}`.",
                    })
                seen.add(c)
                c_short = c.rsplit(".", 1)[-1] if CHILD_IDENT_RE.match(c) else c
                if target_prop and (c == target_prop or (target_short and c_short == target_short)):
                    findings.append({
                        "code": "CHILD_EQUALS_PARENT",
                        "severity": "error",
                        "node_id": nid,
                        "route_id": rid,
                        "decl": decl,
                        "detail": f"Reduction `{decl}` child `{c}` matches parent target `{target_prop}`.",
                    })

            # Glue body unused-child inspection when Lean source is supplied
            src = sources.get(decl) or sources.get(decl.rsplit(".", 1)[-1])
            if src and children:
                # Split signature and proof body at first `:=`
                parts = src.split(":=", 1)
                if len(parts) == 2:
                    sig, body = parts[0], parts[1]
                    # Extract named binders `(hName : ChildProp)` from signature OR `fun h1 h2 => body`
                    binder_pairs = re.findall(r"\(\s*([A-Za-z_][A-Za-z0-9_']*)\s*:\s*([^)]+)\)", sig)
                    used_by_binder = False
                    for bname, btype in binder_pairs:
                        if any(c in btype or c.rsplit(".", 1)[-1] in btype for c in children):
                            used_by_binder = True
                            if bname == "_" or not re.search(rf"\b{re.escape(bname)}\b", body):
                                findings.append({
                                    "code": "GLUE_UNUSED_CHILD",
                                    "severity": "error",
                                    "node_id": nid,
                                    "route_id": rid,
                                    "decl": decl,
                                    "detail": f"Glue proof `{decl}` never uses child hypothesis binder `{bname}` ({btype.strip()}) in its proof body.",
                                })
                    if not used_by_binder:
                        # Check `fun h1 h2 => ...` style
                        fun_m = re.match(r"\s*fun\s+([^=]+)=>(.*)", body, flags=re.DOTALL)
                        if fun_m:
                            fparams = [p for p in re.split(r"\s+", fun_m.group(1).strip()) if p]
                            fbody = fun_m.group(2)
                            for idx_p, pname in enumerate(fparams[: len(children)]):
                                if pname == "_" or not re.search(rf"\b{re.escape(pname)}\b", fbody):
                                    findings.append({
                                        "code": "GLUE_UNUSED_CHILD",
                                        "severity": "error",
                                        "node_id": nid,
                                        "route_id": rid,
                                        "decl": decl,
                                        "detail": f"Glue proof `{decl}` lambda parameter `{pname}` for child #{idx_p + 1} (`{children[idx_p]}`) is unused in body.",
                                    })

    error_count = sum(1 for f in findings if f["severity"] == "error")
    return {
        "ok": error_count == 0,
        "error_count": error_count,
        "warning_count": len(findings) - error_count,
        "findings": findings,
    }


def generate_lean_verification_probe(
    modules: list[str],
    validation_report: dict,
    include_proposed: bool = False,
) -> str:
    """
    Generate a Lean 4 verification file checking exact arrow types, anti-vacuity
    constraints, and subgoal proof bindings across arbitrary reduction depth.
    """
    lines = [f"import {m}" for m in modules]
    lines.append("")
    lines.append("/- Auto-generated Roadmap v2 Recursive AND-OR Verification Probe -/")
    lines.append("")

    for chk in validation_report.get("subgoal_proof_checks", []):
        lines.append(f"-- Direct subgoal proof binding ({chk['node_id']})")
        lines.append(f"example : ({chk['target_prop']}) := {chk['proof_decl']}")
        lines.append("")

    for rchk in validation_report.get("reduction_checks", []):
        if rchk["status"] in {"PROPOSED", "DRAFT"} and not include_proposed:
            continue
        target_prop = rchk["target_prop"]
        children = rchk["children"]
        red_decl = rchk["decl"]
        lines.append(f"-- Recursive AND-OR reduction ({rchk['node_id']} / {rchk['route_id']})")
        for c in children:
            lines.append(f"example : Prop := ({c})")
            lines.extend(
                [
                    "example : True := by",
                    f"  fail_if_success (suffices _ : ({c}) = ({target_prop}) from trivial; exact rfl)",
                    f"  fail_if_success (suffices _ : ({c}) → ({target_prop}) from trivial; exact fun h => h)",
                    f"  fail_if_success (suffices _ : ({c}) = False from trivial; exact rfl)",
                    f"  fail_if_success (suffices _ : ({c}) → ({target_prop}) from trivial; exact fun h => False.elim h)",
                    "  trivial",
                ]
            )
        arrow_chain = " → ".join([f"({c})" for c in children] + [f"({target_prop})"])
        lines.append(f"example : {arrow_chain} := {red_decl}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate Roadmap v2 AND-OR reduction trees.")
    ap.add_argument("roadmap", type=Path, help="Path to roadmap.json or v2 overlay JSON")
    ap.add_argument("--base-v1", type=Path, default=None, help="Optional v1 roadmap.json to verify binding-hash invariance")
    ap.add_argument("--emit-probe", type=Path, default=None, help="Optional path to write Lean 4 verification probe")
    ap.add_argument("--module", action="append", default=[], help="Lean module(s) to import in generated probe")
    args = ap.parse_args()

    doc = json.loads(args.roadmap.read_text(encoding="utf-8"))
    base = json.loads(args.base_v1.read_text(encoding="utf-8")) if args.base_v1 else None
    report = validate_roadmap_v2(doc, base_v1_roadmap=base)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.emit_probe:
        probe = generate_lean_verification_probe(args.module or ["Main"], report)
        args.emit_probe.write_text(probe, encoding="utf-8")
        print(f"[OK] Wrote Lean probe to {args.emit_probe}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
