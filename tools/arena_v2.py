#!/usr/bin/env python3
"""
Unified Arena v2 Data Aggregator.

Combines:
  1. Live production telemetry from `https://math.verifytask.cn/api/arena` (or cached fallback)
  2. Local cloned Deepmodeling-math repositories (`t0-ekr`, `t1-goldbach`, `t2-crypto`):
     - Frozen `Spec.lean` & verified `Proofs/*.lean` exact source snippets
     - SHA-256 spec integrity verification against `scripts/spec_checksums.json`
     - Static proof-term reference provenance across files/declarations
  3. Roadmap v2 AND-OR decomposition overlays (`overlays/*.v2.json`) and
     Multi-Agent Collaboration Experiment specs (`overlays/experiments-t0.json`)

Every overlaid/proposed item carries an explicit `origin` field so the dashboard can
cleanly distinguish Live Verified Progress from Blueprint v2 Proposals & Experiment Telemetry.
"""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .lean_parser import scan_repo_lean
from .verify_reduction_tree import (
    canonical_roadmap_bindings_hash,
    canonical_roadmap_bindings_hash_frontier,
    evaluate_and_or_tree,
    validate_roadmap_v2,
)

LIVE_API_URL = "https://math.verifytask.cn/api/arena"

TRACK_DEFAULTS = {
    "t0-ekr": {
        "code": "T0",
        "tier": "calibration",
        "tier_label_en": "Calibration / Testbed",
        "tier_label_zh": "校准压测通道",
        "title_en": "Huang–Zhang d-degree Erdős–Ko–Rado Theorem",
        "title_zh": "Huang–Zhang d-度 Erdős–Ko–Rado 定理",
        "subtitle_en": "arXiv:2407.14091 · Extremal Combinatorics & Kneser Spectrum",
        "subtitle_zh": "arXiv:2407.14091 · 极值组合与 Kneser 谱方法（内测校准，不占主奖池）",
        "points_per_milestone": 50,
        "repo_full": "Deepmodeling-math/t0-ekr",
        "repo_url": "https://github.com/Deepmodeling-math/t0-ekr",
        "playground_url": "https://play.bohrium.com/challenges/formal-math-collaboration-arena-t0-calibration-hua-25cb2bc0",
    },
    "t1-goldbach": {
        "code": "T1",
        "tier": "main",
        "tier_label_en": "Main Track · Number Theory",
        "tier_label_zh": "主赛道 · 解析数论",
        "title_en": "Goldbach Conjecture & Chen's Theorem (1 + 2)",
        "title_zh": "哥德巴赫猜想与陈景润定理（1+2）",
        "subtitle_en": "Analytic Number Theory · Linear Sieve & Conditional Reductions",
        "subtitle_zh": "解析数论 · 线性筛法与模块化条件归约树",
        "points_per_milestone": 200,
        "repo_full": "Deepmodeling-math/t1-goldbach",
        "repo_url": "https://github.com/Deepmodeling-math/t1-goldbach",
        "playground_url": None,
    },
    "t2-crypto": {
        "code": "T2",
        "tier": "main",
        "tier_label_en": "Main Track · Lattice Crypto",
        "tier_label_zh": "主赛道 · 后量子格密码",
        "title_en": "Post-Quantum Lattice Cryptography (SIS / LWE)",
        "title_zh": "后量子格密码（SIS / LWE 基础与规约）",
        "subtitle_en": "Short Integer Solution & Learning With Errors Reductions",
        "subtitle_zh": "短整数解（SIS）与带错学习（LWE）形式化基础及最坏情况格归约",
        "points_per_milestone": 200,
        "repo_full": "Deepmodeling-math/t2-crypto",
        "repo_url": "https://github.com/Deepmodeling-math/t2-crypto",
        "playground_url": None,
    },
    "t3-qinfo-zauner": {
        "code": "T3-A",
        "tier": "main",
        "tier_label_en": "Track A · Quantum Info (Lean 4)",
        "tier_label_zh": "Track A · 量子信息（Lean 4）",
        "title_en": "Zauner's Conjecture: Weyl–Heisenberg SIC-POVM",
        "title_zh": "Zauner 猜想：Weyl–Heisenberg SIC-POVM",
        "subtitle_en": "Track A (Lean 4) · arXiv:2405.14123 & 2501.03970 · 4-Tier Frontier-Dominated Architecture",
        "subtitle_zh": "Track A（Lean 4）· 4 阶前沿主导架构（d=2 基准 / Bos–Waldron 充要性 / Zauner 开放猜想）",
        "points_per_milestone": 200,
        "repo_full": "Deepmodeling-math/t3-qinfo-zauner",
        "repo_url": "https://github.com/Deepmodeling-math/t3-qinfo-zauner",
        "playground_url": "https://play.bohrium.com/challenges/zauner-s-conjecture-weyl-heisenberg-sic-povm-fiduc-d09f80e1",
    },
    "t3-apn-walsh": {
        "code": "T3-B",
        "tier": "main",
        "tier_label_en": "Track B · Exact Algebraic Witness",
        "tier_label_zh": "Track B · 二次 APN Walsh 谱",
        "title_en": "Walsh Amplitude Distributions of Quadratic APN Functions over 𝔽_{2}^{n}",
        "title_zh": "𝔽_{2}^{n} 上二次 APN 函数的 Walsh 振幅分布",
        "subtitle_en": "Track B (Exact Zero-Float FWHT) · arXiv:2510.12008 · 4 Pairwise-Disjoint Witness Tiers",
        "subtitle_zh": "Track B（零浮点精确 FWHT 校验）· arXiv:2510.12008 · 4 阶互斥见证架构",
        "points_per_milestone": 200,
        "repo_full": None,
        "repo_url": None,
        "playground_url": "https://play.bohrium.com/challenges/walsh-amplitude-distributions-of-quadratic-apn-fun-018d7fea",
    },
    "t4-pubkey-ecc": {
        "code": "T4",
        "tier": "blueprint",
        "tier_label_en": "Crypto Blueprint · Public-Key & ECC",
        "tier_label_zh": "密码蓝图 · 公钥密码与椭圆曲线",
        "title_en": "Modern Public-Key Cryptography & Elliptic Curves",
        "title_zh": "现代公钥密码与椭圆曲线基础",
        "subtitle_en": "RSA / CRT / Diffie–Hellman / Elliptic Curve Group Law & Pairings",
        "subtitle_zh": "RSA / CRT / Diffie–Hellman / 椭圆曲线群律与双线性配对",
        "points_per_milestone": 200,
        "repo_full": None,
        "repo_url": None,
        "playground_url": None,
    },
    "t5-sym-zk": {
        "code": "T5",
        "tier": "blueprint",
        "tier_label_en": "Crypto Blueprint · Symmetric & ZK",
        "tier_label_zh": "密码蓝图 · 对称密码与零知识证明",
        "title_en": "Symmetric Ciphers, Hashing & Zero-Knowledge Soundness",
        "title_zh": "对称密码、哈希与零知识证明可靠性",
        "subtitle_en": "AES S-Box / Wide Trail / Merkle–Damgård / Schwartz–Zippel / Sigma & FRI",
        "subtitle_zh": "AES S 盒 / 宽轨迹 / 哈希绑定 / Schwartz–Zippel / Sigma 与 FRI",
        "points_per_milestone": 200,
        "repo_full": None,
        "repo_url": None,
        "playground_url": None,
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_live_arena(timeout: float = 6.0) -> tuple[dict | None, str]:
    """Fetch live production JSON from math.verifytask.cn/api/arena with verified TLS."""
    req = urllib.request.Request(
        LIVE_API_URL,
        headers={"User-Agent": "Deepmodeling-Math-Arena-Workbench/2.1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=min(2.5, timeout)) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw), "live"
    except Exception as exc:
        # Fallback to system curl (uses OS native CA store on macOS where Python OpenSSL lacks certs)
        try:
            proc = subprocess.run(
                ["curl", "-fsSL", "--max-time", str(max(2, int(timeout))), LIVE_API_URL],
                capture_output=True,
                text=True,
                check=True,
            )
            return json.loads(proc.stdout), "live"
        except Exception:
            return None, f"offline ({exc})"


def check_local_spec_integrity(repo_dir: Path) -> dict:
    """Verify Spec.lean, Suggested.lean, and roadmap bindings SHA-256 against spec_checksums.json."""
    manifest_path = repo_dir / "scripts" / "spec_checksums.json"
    roadmap_path = repo_dir / "roadmap.json"
    if not manifest_path.is_file():
        return {"checked": False, "ok": False, "reason": "spec_checksums.json not found"}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = manifest.get("files", {})
    mismatches: list[str] = []
    verified_files: list[dict] = []

    for rel, expected in sorted(files.items()):
        fp = repo_dir / rel
        if not fp.is_file():
            mismatches.append(f"missing:{rel}")
            continue
        actual = sha256_file(fp)
        ok = actual == expected
        if not ok:
            mismatches.append(f"mismatch:{rel}")
        verified_files.append({"file": rel, "sha256_prefix": actual[:12], "ok": ok})

    roadmap_ok = True
    roadmap_hash = None
    expected_rm_hash = manifest.get("roadmap_bindings_sha256")
    if expected_rm_hash and roadmap_path.is_file():
        rm = json.loads(roadmap_path.read_text(encoding="utf-8"))
        roadmap_hash = canonical_roadmap_bindings_hash(rm)
        frontier_hash = canonical_roadmap_bindings_hash_frontier(rm)
        if roadmap_hash == expected_rm_hash:
            roadmap_ok = True
        elif frontier_hash == expected_rm_hash:
            roadmap_hash = frontier_hash
            roadmap_ok = True
        else:
            roadmap_ok = False
            mismatches.append("mismatch:roadmap_bindings_sha256")

    return {
        "checked": True,
        "ok": len(mismatches) == 0,
        "protected_file_count": len(verified_files),
        "roadmap_bindings_sha256": (roadmap_hash or "")[:12],
        "roadmap_bindings_ok": roadmap_ok,
        "mismatches": mismatches,
        "files": verified_files,
    }


def _build_local_fallback_arena(workspace_root: Path) -> dict:
    """Build a baseline math-arena-v1 payload solely from local cloned repos when offline."""
    tracks = []
    total_m = 0
    done_m = 0
    for tid, meta in TRACK_DEFAULTS.items():
        rdir = workspace_root / tid
        rm_path = rdir / "roadmap.json"
        if not rm_path.is_file():
            continue
        rm = json.loads(rm_path.read_text(encoding="utf-8"))
        ms = rm.get("milestones", [])
        done = sum(1 for m in ms if str(m.get("status", "")).upper() == "DONE")
        total_m += len(ms)
        done_m += done
        tracks.append(
            {
                "id": tid,
                **meta,
                "private": True,
                "lean_toolchain": rm.get("lean_toolchain", "leanprover/lean4:v4.34.1"),
                "spec_files": rm.get("spec_files", []),
                "milestones": ms,
                "milestone_counts": {"done": done, "total": len(ms)},
                "main_ci": None,
                "pr_count": 0,
                "latest_commit": None,
            }
        )

    return {
        "schema_version": "math-arena-v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "org": "Deepmodeling-math",
        "org_url": "https://github.com/Deepmodeling-math",
        "site_url": "https://math.verifytask.cn",
        "rh_board_url": "https://riemann.verifytask.cn",
        "summary": {
            "track_count": len(tracks),
            "total_milestones": total_m,
            "done_milestones": done_m,
            "total_prs": 0,
            "ci_passed": 0,
            "ci_rejected_or_failed": 0,
            "contributor_count": 0,
        },
        "tracks": tracks,
        "leaderboard": [],
        "submissions": [],
        "ci_runs": [],
    }


def _enrich_milestone_with_lean(milestone: dict, lean_info: dict) -> dict:
    """Attach exact frozen Spec.lean target code and Proofs/*.lean implementation code."""
    decls = lean_info.get("declarations", {})
    spec_snippets: list[dict] = []
    proof_snippets: list[dict] = []

    for b in milestone.get("bindings", []) or []:
        tp = (b.get("target_prop") or "").strip()
        if tp in decls:
            spec_snippets.append(decls[tp])
        pd = (b.get("proof_decl") or "").strip()
        if pd in decls:
            proof_snippets.append(decls[pd])

    for dname in milestone.get("declarations", []) or []:
        if dname in decls and all(p["fqn"] != dname for p in proof_snippets):
            proof_snippets.append(decls[dname])

    m_file = milestone.get("file", "")
    file_decls = [d for d in decls.values() if d["file"] == m_file]

    milestone["lean_evidence"] = {
        "spec_snippets": spec_snippets,
        "proof_snippets": proof_snippets,
        "proof_file_exists": len(file_decls) > 0,
        "proof_decl_count": len(file_decls),
        "proof_line_count": sum(d["line_count"] for d in file_decls),
        "proof_token_count": sum(d["token_count"] for d in file_decls),
    }
    return milestone


def _merge_v2_overlay(
    track: dict,
    overlay: dict | None,
    lean_info: dict,
    local_v1_roadmap: dict | None,
) -> dict:
    """
    Merge a Roadmap v2 overlay onto a live track WITHOUT mutating frozen bindings or
    faking verified live status. Computes dual metrics (live_strict vs blueprint_v2).
    """
    merged = copy.deepcopy(track)
    milestones = merged.get("milestones", [])
    m_by_id = {m["id"]: m for m in milestones if "id" in m}

    for m in milestones:
        m["origin"] = "live_blueprint" if m.get("blueprint_decomp") else "live"
        m["live_status"] = str(m.get("status", "OPEN")).upper()
        m.setdefault("reductions", [])
        m.setdefault("active_claims", [])
        m.setdefault("handoffs", [])
        _enrich_milestone_with_lean(m, lean_info)

    # Extract live proof-term provenance from local Lean files (defensive for non-Lean & blueprint_decomp bindings)
    decl_to_node: dict[str, tuple[str, str | None]] = {}
    for m in milestones:
        for d in m.get("declarations", []) or []:
            if isinstance(d, str) and d.strip():
                decl_to_node[d.strip()] = (m["id"], m.get("owner"))
        for b in m.get("bindings", []) or []:
            if not isinstance(b, dict):
                continue
            pd = (b.get("proof_decl") or "").strip()
            if pd:
                decl_to_node[pd] = (m["id"], m.get("owner"))
            dd = (b.get("disproof_decl") or "").strip()
            if dd:
                decl_to_node[dd] = (m["id"], m.get("owner"))
            tp = (b.get("target_prop") or "").strip()
            if tp and tp in lean_info.get("declarations", {}):
                decl_to_node[tp] = (m["id"], None)

    live_provenance_edges: list[dict] = []
    seen_prov: set[tuple[str, str, str]] = set()
    for ref in lean_info.get("references", []):
        from_file = ref["from_file"]
        to_file = ref["to_file"]
        from_node, from_author = decl_to_node.get(
            ref["from_decl"],
            ("Spec" if from_file.endswith("Spec.lean") else from_file, None),
        )
        to_node, to_author = decl_to_node.get(ref["to_decl"], (to_file, None))
        key = (from_node, ref["from_decl"], ref["to_decl"])
        if key in seen_prov:
            continue
        seen_prov.add(key)
        live_provenance_edges.append(
            {
                "from_node": from_node,
                "from_decl": ref["from_decl"],
                "from_author": from_author,
                "to_node": to_node,
                "to_decl": ref["to_decl"],
                "to_author": to_author,
                "kind": "proof_term_ref" if ref["is_proof_reuse"] else "spec_ref",
                "cross_file": ref["cross_file"],
                "verified": True,
                "origin": "live",
            }
        )

    subgoals: list[dict] = []
    stage_proposals: list[dict] = []
    boundary_regressions: list[dict] = []
    planned_provenance_edges: list[dict] = []

    if overlay:
        merged["spec_version"] = overlay.get("spec_version", {})
        boundary_regressions = overlay.get("spec_version", {}).get("boundary_regressions", [])
        merged["track_audit"] = overlay.get("track_audit", {})

        ov_milestones = {m["id"]: m for m in overlay.get("milestone_overlays", []) if "id" in m}
        for mid, ov in ov_milestones.items():
            if mid not in m_by_id:
                continue
            target = m_by_id[mid]
            for field in (
                "title_zh",
                "difficulty",
                "tier",
                "is_crux",
                "max_concurrent_claims",
                "paradigm_axis",
                "weight",
                "paper_ref",
                "math_summary",
                "math_summary_zh",
                "soft_depends_on",
                "axioms",
                "verified_commit",
                "verified_pr",
                "audit_note",
                "audit_note_zh",
            ):
                if field in ov:
                    # Preserve fractional Track A/B live weights (e.g. 0.15, 0.45) unless missing
                    if field == "weight" and target.get("weight") is not None:
                        target["overlay_weight"] = ov[field]
                    else:
                        target[field] = ov[field]

            # Append overlay reductions (marked as origin=blueprint_v2) without erasing live ones
            live_decls = {r.get("decl") for r in target.get("reductions", []) if isinstance(r, dict)}
            for r in ov.get("reductions", []) or []:
                if r.get("decl") not in live_decls:
                    rc = copy.deepcopy(r)
                    rc.setdefault("origin", "blueprint_v2")
                    target["reductions"].append(rc)

            # Attach demo/planned claims & handoffs explicitly tagged with origin
            for cl in ov.get("active_claims", []) or []:
                clc = copy.deepcopy(cl)
                clc.setdefault("origin", "blueprint_v2")
                target["active_claims"].append(clc)

            for ho in ov.get("handoffs", []) or []:
                hoc = copy.deepcopy(ho)
                hoc.setdefault("origin", "blueprint_v2")
                target["handoffs"].append(hoc)

        for sg in overlay.get("subgoals", []) or []:
            sgc = copy.deepcopy(sg)
            sgc.setdefault("origin", "blueprint_v2")
            subgoals.append(sgc)

        stage_proposals = copy.deepcopy(overlay.get("stage_proposals", []) or [])
        merged["l4_tasks"] = copy.deepcopy(overlay.get("l4_tasks", []) or [])
        for pe in overlay.get("planned_provenance", []) or []:
            pec = copy.deepcopy(pe)
            pec.setdefault("origin", "blueprint_v2")
            planned_provenance_edges.append(pec)

    merged["subgoals"] = subgoals
    merged["stage_proposals"] = stage_proposals
    merged["boundary_regressions"] = boundary_regressions
    merged["provenance"] = {
        "live_edges": live_provenance_edges,
        "planned_edges": planned_provenance_edges,
    }

    # Validate compatibility & compute AND-OR closure / graph analytics
    validation = validate_roadmap_v2(
        {
            "repo": merged.get("repo_full"),
            "lean_toolchain": merged.get("lean_toolchain"),
            "spec_files": merged.get("spec_files", []),
            "milestones": milestones,
            "subgoals": subgoals,
        },
        base_v1_roadmap=local_v1_roadmap,
    )
    closure = validation.get("closure", evaluate_and_or_tree({"milestones": milestones, "subgoals": subgoals}))

    # Annotate milestones with layer, frontier, critical-path, and evaluated progress
    cp_set = set(closure.get("critical_path", []))
    fr_set = set(closure.get("unlocked_frontier", []))
    m_layers = closure.get("milestone_layers", {})
    node_eval = closure.get("node_eval", {})

    for m in milestones:
        mid = m["id"]
        m["layer"] = m_layers.get(mid, 0)
        m["is_unlocked_frontier"] = mid in fr_set
        m["is_critical_path"] = mid in cp_set
        m["evaluated_progress"] = node_eval.get(mid, {}).get("progress", 0.0)
        m["and_or_closed"] = node_eval.get(mid, {}).get("closed", False)

    merged["v2_validation"] = {
        "ok": validation["ok"],
        "bindings_compatible": validation["bindings_compatible"],
        "bindings_hash": validation["bindings_hash"][:12],
        "errors": validation["errors"],
    }
    merged["analytics"] = {
        "unlocked_frontier": closure.get("unlocked_frontier", []),
        "critical_path": closure.get("critical_path", []),
        "strict_done": closure.get("strict_done", 0),
        "strict_total": closure.get("strict_total", len(milestones)),
        "weighted_progress": closure.get("weighted_progress", 0.0),
        "subgoal_count": len(subgoals),
        "route_count": sum(len(m.get("reductions", [])) for m in milestones)
        + sum(len(s.get("reductions", [])) for s in subgoals),
        "stage_proposal_count": len(stage_proposals),
    }

    # Include full Spec.lean definitions overview for inspector
    spec_defs = [
        d for d in lean_info.get("declarations", {}).values() if d["file"].endswith("Spec.lean")
    ]
    spec_defs.sort(key=lambda x: x["start_line"])
    merged["spec_declarations"] = spec_defs

    return merged


def build_arena_v2_payload(
    workspace_root: Path,
    workbench_root: Path,
    fetch_live: bool = True,
    hub_snapshot: dict | None = None,
) -> dict:
    """Build the complete `math-arena-v2` payload combining live API, local repos, v2 overlays, obstruction maps, and live hub state."""
    live_data = None
    source_status = "local-only"
    if fetch_live:
        live_data, source_status = fetch_live_arena()

    if live_data is None:
        base_arena = _build_local_fallback_arena(workspace_root)
    else:
        base_arena = copy.deepcopy(live_data)

    overlays_dir = workbench_root / "overlays"
    obs_dir = overlays_dir / "obstructions"
    enriched_tracks: list[dict] = []
    total_subgoals = 0
    total_routes = 0
    total_unlocked = 0
    total_obstructions = 0
    total_slots = 0

    for track in base_arena.get("tracks", []):
        tid = track["id"]
        repo_dir = workspace_root / tid
        lean_info = scan_repo_lean(repo_dir)
        spec_integrity = check_local_spec_integrity(repo_dir) if repo_dir.is_dir() else {"checked": False}

        local_v1_rm = None
        rm_path = repo_dir / "roadmap.json"
        if rm_path.is_file():
            local_v1_rm = json.loads(rm_path.read_text(encoding="utf-8"))

        ov_path = overlays_dir / f"{tid}.v2.json"
        overlay = json.loads(ov_path.read_text(encoding="utf-8")) if ov_path.is_file() else None

        enriched = _merge_v2_overlay(track, overlay, lean_info, local_v1_rm)
        enriched["local_repo_present"] = repo_dir.is_dir()
        enriched["spec_integrity"] = spec_integrity

        # Attach Phase 0 verified Obstruction Map & Hypothesis Coverage Grid
        obs_path = obs_dir / f"{tid}.obs.json"
        obs_map = json.loads(obs_path.read_text(encoding="utf-8")) if obs_path.is_file() else None
        enriched["obstruction_map"] = obs_map
        if obs_map:
            total_obstructions += len(obs_map.get("obstructions", []))

        # Compute concurrent slot capacity & attach active hub lease counts, node overrides, and skeleton holes
        active_by_node = (hub_snapshot or {}).get("active_by_node", {})
        overrides_by_node = (hub_snapshot or {}).get("node_overrides_map", {})
        holes_by_track = [
            h for h in (hub_snapshot or {}).get("skeleton_holes", [])
            if h.get("track_id") == tid
        ]
        enriched["skeleton_holes"] = holes_by_track
        track_slots = 0
        for m in enriched.get("milestones", []):
            nk = f"{tid}:{m['id']}"
            m["hub_active_claims"] = active_by_node.get(nk, 0)
            if nk in overrides_by_node:
                m["hub_override"] = overrides_by_node[nk]
            if str(m.get("status", "")).upper() != "DONE" and not m.get("blueprint_decomp"):
                track_slots += int(m.get("max_concurrent_claims", 2) or 2)
        for sg in enriched.get("subgoals", []):
            nk = f"{tid}:{sg['id']}"
            sg["hub_active_claims"] = active_by_node.get(nk, 0)
            if nk in overrides_by_node:
                sg["hub_override"] = overrides_by_node[nk]
            if str(sg.get("status", "")).upper() != "REFUTED":
                track_slots += int(sg.get("max_concurrent_claims", 2) or 2)
        for t4 in enriched.get("l4_tasks", []):
            t4["hub_active_claims"] = active_by_node.get(f"{tid}:{t4['id']}", 0)
            track_slots += int(t4.get("max_concurrent_claims", 3) or 3)
        for h in holes_by_track:
            if str(h.get("status", "")).upper() == "OPEN":
                track_slots += 1
        enriched["analytics"]["concurrent_slots"] = track_slots
        total_slots += track_slots

        enriched_tracks.append(enriched)

        total_subgoals += enriched["analytics"]["subgoal_count"]
        total_routes += enriched["analytics"]["route_count"]
        total_unlocked += len(enriched["analytics"]["unlocked_frontier"])

    exp_path = overlays_dir / "experiments-t0.json"
    experiments = json.loads(exp_path.read_text(encoding="utf-8")) if exp_path.is_file() else None
    sim80_path = overlays_dir / "sim80-report.json"
    sim80_report = json.loads(sim80_path.read_text(encoding="utf-8")) if sim80_path.is_file() else None

    payload = copy.deepcopy(base_arena)
    payload["schema_version"] = "math-arena-v2.1"
    payload["v2_generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload["live_source_status"] = source_status
    payload["tracks"] = enriched_tracks
    hub_sum = (hub_snapshot or {}).get("summary", {})
    payload["v2_summary"] = {
        "track_count": len(enriched_tracks),
        "total_subgoals": total_subgoals,
        "total_reduction_routes": total_routes,
        "total_unlocked_frontier": total_unlocked,
        "total_obstructions": total_obstructions,
        "total_concurrent_slots": total_slots,
        "metacognition_signals": len((hub_snapshot or {}).get("metacognition", {}).get("signals", [])),
        "needs_replan_nodes": hub_sum.get("needs_replan_nodes", 0),
        "skeleton_holes_open": hub_sum.get("skeleton_holes_open", 0),
        "negative_cache_entries": hub_sum.get("negative_cache_entries", 0),
        "all_specs_intact": all(
            t.get("spec_integrity", {}).get("ok", True)
            for t in enriched_tracks
            if t.get("local_repo_present")
        ),
        "all_v2_bindings_compatible": all(
            t.get("v2_validation", {}).get("bindings_compatible", True)
            for t in enriched_tracks
        ),
    }
    payload["experiments"] = experiments
    payload["sim80_report"] = sim80_report
    payload["hub"] = hub_snapshot
    return payload


def main() -> int:
    workbench_root = Path(__file__).resolve().parent.parent
    workspace_root = workbench_root.parent
    payload = build_arena_v2_payload(workspace_root, workbench_root, fetch_live=True)
    print(
        json.dumps(
            {
                "schema_version": payload["schema_version"],
                "live_source_status": payload["live_source_status"],
                "summary": payload["summary"],
                "v2_summary": payload["v2_summary"],
                "tracks": [
                    {
                        "id": t["id"],
                        "analytics": t["analytics"],
                        "v2_validation": t["v2_validation"],
                        "spec_integrity_ok": t.get("spec_integrity", {}).get("ok"),
                    }
                    for t in payload["tracks"]
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
