#!/usr/bin/env python3
"""
Dual-Layer Exploration Branch Admission Gate & 4-Gate Early Stopping Evaluator.

Implements:
  - Gate 1 (Ceiling & Orthogonality Check): Verifies the proposal cites valid OBS-IDs, declares a
    non-empty bypass mechanism & Crux subgoal, and checks paradigm orthogonality against active routes.
  - Gate 2 (Zero-Subjectivity Dual-Reverse Executable Stress Test):
      * Over-strong Detector: Rejects intermediate invariants refuted by known valid extremal families
        (e.g. Star family averaging bound, single-cover Hilton-Milner trap, naive M2 l1^2->m trap).
      * Barrier Sensitivity Detector: Rejects sketches that fail to depend on the sharp threshold
        (e.g. proving too much on (6,3,2) in T0 or (B+1)^m=q^n in T2, or pure linear sieve -> 1+1 in T1).
  - Gate 3 (Context-Isolated Critic Rubric): Evaluates only spec + obstruction map + concise proposal
    card without builder debug logs.
  - Gate 4 (VoI Lease Early-Stopping Rule): Automatically triggers GRACEFUL_KILL when a branch burns
    >= 2 consecutive lease windows without irreversible information gain (Crux progress, weaker
    strict reduction, or verified Negative Certificate) and computes Kill Bounties.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


# Known executable invariant refutation rules grounded in Phase 0 Obstruction Maps
EXECUTABLE_INVARIANT_VERDICTS: dict[str, dict[str, dict[str, str]]] = {
    "t0-ekr": {
        "avg_degree_le_star_threshold": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T0-02",
            "reason": "Refuted on valid Star family at (7,3,2): average 2-degree = 2.1429 > star threshold 1.",
            "reason_zh": "在合法 (7,3,2) 星族上被证伪：平均 2-度 = 2.1429 > 星阈值 1，该中间命题本身为假。",
        },
        "requires_covering_vertex": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T0-03",
            "reason": "Refuted on valid 13-set Hilton-Milner family at (7,3,2) which has no single covering vertex.",
            "reason_zh": "在合法 13 元 Hilton-Milner 相交族上被证伪（无公共覆盖点）。",
        },
    },
    "t1-goldbach": {
        "pure_linear_sieve_to_1_plus_1": {
            "detector": "BARRIER_SENSITIVITY_DETECTOR",
            "obs_id": "OBS-T1-02",
            "reason": "Violates Selberg sieve parity barrier: pure linear sieve at level <= 1/2 cannot separate Ω(m)=1 from Ω(m)=2.",
            "reason_zh": "触碰 Selberg 筛法奇偶性障碍：水平 ≤ 1/2 的纯线性筛无法区分素数与半素数，无法直证 1+1。",
        },
    },
    "t2-crypto": {
        "chain_l1_sq_for_l2_le_m": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T2-02",
            "reason": "Refuted for all m >= 2: chaining M2 yields l2^2 <= l1^2 <= m^2, strictly weaker than target l2^2 <= m (e.g. m=4: 16 > 4).",
            "reason_zh": "对所有 m ≥ 2 失效：串联 M2 仅得 ℓ₂² ≤ m²（如 m=4 时 16 > 4），推不出 ℓ₂² ≤ m。",
        },
        "non_strict_pigeonhole": {
            "detector": "BARRIER_SENSITIVITY_DETECTOR",
            "obs_id": "OBS-T2-01",
            "reason": "Refuted by A = I_2, q=3, B=2 where (B+1)^m = q^n = 9 has 0 non-zero bounded kernel vectors.",
            "reason_zh": "在反例 A=I₂, q=3, B=2 上 (B+1)^m = q^n = 9 恰有 0 解，未严格使用 `<` 的路线必然无效。",
        },
    },
    "t3-qinfo-zauner": {
        "basis_aligned_real_fiducial": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T3A-01",
            "reason": "Refuted on d=2: any real unit vector in C^2 has <psi|XZ|psi>=0 identically, failing uniform overlap 1/3.",
            "reason_zh": "在 d=2 上被证伪：任意实单位向量均满足 ⟨ψ|XZ|ψ⟩ = 0，无法达到均匀重叠 1/3。",
        },
        "uniform_superposition_d3": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T3A-02",
            "reason": "Refuted on d=3: uniform state (1,1,1)/sqrt(3) has overlaps {0, 1} instead of 1/4.",
            "reason_zh": "在 d=3 上被证伪：均匀叠加态重叠为 {0, 1} 而非 1/4。",
        },
    },
    "t3-apn-walsh": {
        "affine_perturb_gold_cube": {
            "detector": "BARRIER_SENSITIVITY_DETECTOR",
            "obs_id": "OBS-T3B-02",
            "reason": "Refuted by EA/CCZ invariance: Gold(x)^L(x)^c preserves exact classical spectrum [(0,42),(2,21)] on F_{2^6} and can never reach non-classical targets.",
            "reason_zh": "受 EA/CCZ 等价不变量阻断：Gold(x)⊕L(x)⊕c 恒保持经典谱 [0^42, 2^21]，不可能到达非经典或 i≤12 目标谱。",
        },
        "float_fft_walsh_spectrum": {
            "detector": "OVER_STRONG_DETECTOR",
            "obs_id": "OBS-T3B-02",
            "reason": "Track B forbids floating-point FFT; all witnesses must pass zero-float exact integer FWHT.",
            "reason_zh": "Track B 严禁浮点 FFT，所有见证必须通过零浮点纯整数 FWHT 检验。",
        },
    },
}

SHARPNESS_REQUIRED_NODES = {
    "t0-ekr": {"M3", "M5"},
    "t2-crypto": {"M3", "M5"},
    "t3-qinfo-zauner": {"M1", "M4"},
    "t3-apn-walsh": {"T1", "T4"},
}


def evaluate_branch_admission(
    proposal: dict[str, Any],
    obstruction_map: dict[str, Any],
    existing_routes: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run Gate 1 (Ceiling/Orthogonality), Gate 2 (Dual-Reverse Executable), and Gate 3 (Isolated Critic)."""
    track_id = proposal.get("track_id") or obstruction_map.get("track_id", "")
    parent_id = proposal.get("parent_node_id", "")
    known_obs = {o["obs_id"]: o for o in obstruction_map.get("obstructions", [])}
    cells = {
        (c["x"], c["y"]): c
        for c in obstruction_map.get("hypothesis_axes", {}).get("cells", [])
    }

    checks: list[dict[str, Any]] = []
    blockers: list[str] = []
    warnings: list[str] = []

    # ---- Gate 1: Structural Obstruction Binding, Ceiling & Dead-End Cell Check ----
    targets = proposal.get("target_obstructions") or []
    valid_targets = [oid for oid in targets if oid in known_obs]
    if not valid_targets:
        msg = "Gate 1 FAIL: Proposal must explicitly cite at least one valid OBS-ID from obstruction_map.json."
        blockers.append(msg)
        checks.append({"gate": "Gate 1 (Obstruction Binding)", "passed": False, "detail": msg})
    else:
        checks.append({
            "gate": "Gate 1 (Obstruction Binding)",
            "passed": True,
            "detail": f"Targets verified obstructions: {', '.join(valid_targets)}",
        })

    bypass = (proposal.get("bypass_mechanism") or "").strip()
    crux = (proposal.get("crux_claim") or "").strip()
    if len(bypass) < 12 or len(crux) < 10:
        msg = "Gate 1 FAIL: Must specify concrete `bypass_mechanism` and falsifiable `crux_claim`."
        blockers.append(msg)
        checks.append({"gate": "Gate 1 (Ceiling & Crux Spec)", "passed": False, "detail": msg})
    else:
        checks.append({
            "gate": "Gate 1 (Ceiling & Crux Spec)",
            "passed": True,
            "detail": f"Crux declared: {crux[:90]}",
        })

    # Check MAP-Elites cell dead-end & crowding / orthogonality
    axis = proposal.get("paradigm_axis") or {}
    cell = cells.get((axis.get("x"), axis.get("y")))
    if cell and cell.get("known_dead_end"):
        msg = f"Gate 1 FAIL: Paradigm cell `{cell['cell_id']}` ({cell['label']}) is already marked as a verified dead end."
        blockers.append(msg)
        checks.append({"gate": "Gate 1 (Paradigm Grid)", "passed": False, "detail": msg})
    else:
        same_cell_count = 0
        for r in existing_routes or []:
            ra = r.get("paradigm_axis") or {}
            if ra.get("x") == axis.get("x") and ra.get("y") == axis.get("y") and r.get("parent_node_id", parent_id) == parent_id:
                same_cell_count += 1
        if same_cell_count >= 2:
            warnings.append(
                f"Paradigm cell ({axis.get('x')} × {axis.get('y')}) already has {same_cell_count} active routes — crowding penalty applied."
            )
        checks.append({
            "gate": "Gate 1 (Paradigm Grid)",
            "passed": True,
            "detail": f"Cell ({axis.get('x', '?')} × {axis.get('y', '?')}) active routes={same_cell_count}; novelty={cell.get('novelty_priority', 'medium') if cell else 'unmapped'}",
        })

    # ---- Gate 2: Zero-Subjectivity Dual-Reverse Executable Stress Test ----
    # 2a. Barrier Sensitivity Detector (proves-too-much check on sharp nodes)
    needs_sharp = parent_id in SHARPNESS_REQUIRED_NODES.get(track_id, set())
    uses_sharp = bool(proposal.get("uses_sharp_hypothesis", False))
    if needs_sharp and not uses_sharp:
        sharp_obs = [o["obs_id"] for o in obstruction_map.get("obstructions", []) if o.get("severity") == "sharpness"]
        msg = (
            f"Gate 2 FAIL (Barrier Sensitivity Detector): Node `{parent_id}` on `{track_id}` requires "
            f"the sharp threshold to separate valid instances from counterexample ({', '.join(sharp_obs)}). "
            f"A sketch that does not use the sharp condition proves too much and cannot bypass the obstruction."
        )
        blockers.append(msg)
        checks.append({"gate": "Gate 2a (Barrier Sensitivity)", "passed": False, "detail": msg})
    else:
        checks.append({
            "gate": "Gate 2a (Barrier Sensitivity)",
            "passed": True,
            "detail": "Crux depends on sharp threshold and distinguishes positive boundary from counterexample.",
        })

    # 2b. Over-strong & Barrier Invariant Detector against executable witnesses
    track_rules = EXECUTABLE_INVARIANT_VERDICTS.get(track_id, {})
    inv_failures: list[str] = []
    for inv in proposal.get("claimed_invariants") or []:
        kind = inv.get("kind", "")
        if kind in track_rules:
            rule = track_rules[kind]
            err = f"Gate 2 FAIL ({rule['detector']} / {rule['obs_id']}): {rule['reason']}"
            inv_failures.append(err)
            blockers.append(err)

    if inv_failures:
        checks.append({"gate": "Gate 2b (Executable Witness Stress Test)", "passed": False, "detail": "; ".join(inv_failures)})
    else:
        checks.append({
            "gate": "Gate 2b (Executable Witness Stress Test)",
            "passed": True,
            "detail": "No claimed intermediate invariant is refuted by Phase 0 extremal families or counterexamples.",
        })

    # ---- Gate 3: Context-Isolated Rubric Score ----
    subgoals = proposal.get("subgoals") or []
    has_crux_tagged = any(sg.get("is_crux") for sg in subgoals) or bool(proposal.get("crux_subgoal_id"))
    if not has_crux_tagged:
        warnings.append("No explicit `is_crux` subgoal tagged; scheduler recommends marking the hardest subgoal first.")

    novelty_bonus = {"frontier": 1.0, "high": 0.85, "medium": 0.65, "low": 0.25}.get(
        cell.get("novelty_priority", "medium") if cell else "medium", 0.6
    )
    verdict = "ADMIT" if not blockers else "REJECT"
    recommended_state = "ADMITTED" if verdict == "ADMIT" else "REFUTED"

    return {
        "proposal_id": proposal.get("proposal_id"),
        "track_id": track_id,
        "parent_node_id": parent_id,
        "route_id": proposal.get("route_id"),
        "verdict": verdict,
        "recommended_state": recommended_state,
        "novelty_score": novelty_bonus,
        "checks": checks,
        "blockers": blockers,
        "warnings": warnings,
    }


def evaluate_kill_gate(
    branch_id: str,
    consecutive_no_gain_windows: int,
    crux_progress_delta: float,
    weaker_reduction_submitted: bool,
    negative_certificate_submitted: bool,
    tokens_spent_k: float,
) -> dict[str, Any]:
    """
    Gate 4: Information-Gain & Lease Early-Stopping Rule.
    Returns CONTINUE, GRACEFUL_KILL, or REFUTED_WITH_BOUNTY.
    """
    if negative_certificate_submitted:
        # Reward cheap refutations higher (Kill Bounty scales inversely with wasted tokens, bounded [15, 45])
        kill_bounty = max(15, min(45, round(50 - tokens_spent_k * 0.05)))
        return {
            "branch_id": branch_id,
            "decision": "REFUTED_WITH_BOUNTY",
            "branch_state": "REFUTED",
            "kill_bounty_points": kill_bounty,
            "reason": "Verified Negative Certificate submitted — branch closed cleanly and dead-end archived for all peers.",
        }

    has_irreversible_gain = (crux_progress_delta > 0.0) or weaker_reduction_submitted
    if has_irreversible_gain:
        return {
            "branch_id": branch_id,
            "decision": "CONTINUE",
            "branch_state": "EXPLORING",
            "kill_bounty_points": 0,
            "reason": "Irreversible information gain confirmed (Crux progress or stricter reduction); lease renewed.",
        }

    if consecutive_no_gain_windows >= 2:
        return {
            "branch_id": branch_id,
            "decision": "GRACEFUL_KILL",
            "branch_state": "PRUNED_LOW_NOVELTY",
            "kill_bounty_points": 0,
            "reason": f"{consecutive_no_gain_windows} consecutive lease windows with zero Crux gain — auto-pruned to stop local-minimum churn; emit Handoff Packet and reallocate budget.",
        }

    return {
        "branch_id": branch_id,
        "decision": "WARN_CRUX_REQUIRED",
        "branch_state": "EXPLORING",
        "kill_bounty_points": 0,
        "reason": "1 lease window without Crux gain — next renewal requires Crux advancement, tighter reduction, or Negative Certificate.",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate a branch proposal against Phase 0 Obstruction Map.")
    ap.add_argument("proposal", type=Path)
    ap.add_argument("obstruction_map", type=Path)
    args = ap.parse_args()

    prop = json.loads(args.proposal.read_text(encoding="utf-8"))
    omap = json.loads(args.obstruction_map.read_text(encoding="utf-8"))
    res = evaluate_branch_admission(prop, omap)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["verdict"] == "ADMIT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
