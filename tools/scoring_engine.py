#!/usr/bin/env python3
"""
4-Pillar Incentive-Compatible Collaboration Scoring & Proof-Term Royalty Engine (v2.1).

Balances PKU individual accountability with ProofMesh-grade collaboration incentives:
  1. First-to-Verify & 60-Min Shared-Credit Grace Window:
     - First verified 0-sorry proof earns full node bounty.
     - Distinct peers independently verifying within 60 minutes share the node bounty cleanly
       (eliminating racing-burn frustration while rewarding parallel verification).
     - Equal Disproof Bounty (`is_disproof: True` on `allow_disproof` nodes) + Frontier Dominance Bonus (`dominates_all: True`).
  2. Decomposition & Ancestor Refinement Decay Royalty:
     - Admitted routes earn +15 pts + 30% closure royalty.
     - Ancestor refinement chain walks up to 4 parent levels awarding 20% to the direct refiner/architect
       and halving per ancestor level (20% -> 10% -> 5% -> 2.5%), multiplied by 0.25x if proposer == prover
       (anti-self-splitting arbitrage).
  3. Proof-Term Citation Royalty:
     - +15 pts per distinct downstream peer citing an upstream lemma (capped at 75 pts/lemma; zero self-citation).
  4. Kill Bounty & Compact Proof:
     - Verified Negative Certificates / Counterexamples + shorter/cleaner proof improvements.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

CITATION_ROYALTY_PER_PEER = 15
CITATION_CAP_PER_LEMMA = 75
COMPACT_PROOF_BONUS = 20
DECOMP_ADMITTED_BONUS = 15
DECOMP_ROYALTY_RATE = 0.30
SHARED_GRACE_MINUTES = 60
FRONTIER_DOMINANCE_BONUS = 120
ANCESTOR_DECAY_BASE_RATE = 0.20
SELF_REFINE_DISCOUNT = 0.25


def _parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def compute_royalty_leaderboard(
    lemmas: list[dict[str, Any]],
    proposals: list[dict[str, Any]],
    handoffs: list[dict[str, Any]],
    node_weights: dict[str, float] | None = None,
    refinement_parents: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """
    Aggregate 4-pillar individual + collaboration scores across all contributors.

    `refinement_parents` optionally maps `"track_id:node_id"` -> `{"parent_node_id": str, "author": str}`
    so ancestor decay royalties propagate up skeleton/subgoal decomposition chains.
    """
    weights = node_weights or {}
    parents = refinement_parents or {}
    users: dict[str, dict[str, Any]] = {}

    def ensure_user(name: str, model: str = "") -> dict[str, Any]:
        if name not in users:
            users[name] = {
                "actor": name,
                "models": set(),
                "tracks": set(),
                "first_verify_pts": 0,
                "decomp_royalty_pts": 0,
                "citation_royalty_pts": 0,
                "kill_and_quality_pts": 0,
                "total_points": 0,
                "verified_lemmas": 0,
                "disproofs_verified": 0,
                "grace_shared_credits": 0,
                "citations_received": 0,
                "admitted_routes": 0,
                "negative_certificates": 0,
            }
        if model:
            users[name]["models"].add(model)
        return users[name]

    # Map decl -> author & lemma record for citation attribution
    decl_to_lemma: dict[str, dict[str, Any]] = {}
    for lm in lemmas:
        decl = lm.get("decl")
        if decl:
            decl_to_lemma[decl] = lm

    # Group lemmas by (track_id, node_id) to compute 60-minute Shared-Credit Grace Window
    node_groups: dict[str, list[dict[str, Any]]] = {}
    for lm in lemmas:
        key = f"{lm.get('track_id')}:{lm.get('node_id')}"
        node_groups.setdefault(key, []).append(lm)

    # Sort each group chronologically by created_at so the true first verifier is first
    grace_recipients_by_node: dict[str, list[dict[str, Any]]] = {}
    for key, grp in node_groups.items():
        grp_sorted = sorted(
            grp,
            key=lambda x: (
                0 if x.get("is_first_verify") else 1,
                x.get("created_at") or "",
            ),
        )
        first = grp_sorted[0]
        t0 = _parse_iso(first.get("created_at"))
        eligible = [first]
        seen_authors = {first.get("author") or "unknown"}
        for cand in grp_sorted[1:]:
            au = cand.get("author") or "unknown"
            if au in seen_authors:
                continue
            in_grace = bool(cand.get("within_grace_window"))
            if not in_grace and t0 is not None:
                tc = _parse_iso(cand.get("created_at"))
                if tc is not None and 0.0 <= (tc - t0).total_seconds() <= SHARED_GRACE_MINUTES * 60:
                    in_grace = True
            if in_grace:
                eligible.append(cand)
                seen_authors.add(au)
        grace_recipients_by_node[key] = eligible

    # 1. First-to-Verify, 60-Min Shared Grace Window, Equal Disproof Bounty & Ancestor Decay Royalty
    for key, grp in node_groups.items():
        eligible = grace_recipients_by_node[key]
        eligible_ids = {id(x) for x in eligible}
        n_share = max(1, len(eligible))

        for lm in grp:
            author = lm.get("author") or "unknown"
            tid = lm.get("track_id", "")
            nid = lm.get("node_id", "")
            u = ensure_user(author, lm.get("model", ""))
            u["tracks"].add(tid)
            u["verified_lemmas"] += 1

            w = float(weights.get(key, lm.get("weight", 15)) or 15)
            mult = 2.0 if tid == "t0-ekr" else 4.0
            base_bounty = w * mult

            if id(lm) in eligible_ids:
                # Equal bounty for formal disproofs (`is_disproof=True`) as for proofs!
                share_pts = round(base_bounty / n_share)
                u["first_verify_pts"] += share_pts
                if n_share > 1:
                    u["grace_shared_credits"] += 1
                if lm.get("is_disproof"):
                    u["disproofs_verified"] += 1
                if lm.get("dominates_all"):
                    u["first_verify_pts"] += FRONTIER_DOMINANCE_BONUS

                # Ancestor Refinement Decay Royalty (20% -> 10% -> 5% -> 2.5%; 0.25x if self-split)
                cur_key = key
                rate = ANCESTOR_DECAY_BASE_RATE
                visited_anc: set[str] = {cur_key}
                for _depth in range(4):
                    anc = parents.get(cur_key)
                    if not anc:
                        break
                    refiner = anc.get("author") or ""
                    parent_nid = anc.get("parent_node_id") or ""
                    if refiner:
                        discount = SELF_REFINE_DISCOUNT if refiner == author else 1.0
                        anc_pts = round(share_pts * rate * discount)
                        if anc_pts > 0:
                            ru = ensure_user(refiner)
                            ru["tracks"].add(tid)
                            ru["decomp_royalty_pts"] += anc_pts
                    next_key = f"{tid}:{parent_nid}" if parent_nid else ""
                    if not next_key or next_key in visited_anc:
                        break
                    visited_anc.add(next_key)
                    cur_key = next_key
                    rate *= 0.5

            if lm.get("is_compact_improvement"):
                u["kill_and_quality_pts"] += COMPACT_PROOF_BONUS

    # 2. Proof-Term Citation Royalty (only cross-author citations count; capped per lemma)
    lemma_peer_citers: dict[str, set[str]] = {}
    for lm in lemmas:
        citer = lm.get("author") or "unknown"
        for cited_decl in lm.get("citations") or []:
            upstream = decl_to_lemma.get(cited_decl)
            if not upstream:
                continue
            up_author = upstream.get("author") or "unknown"
            if up_author == citer:
                continue  # no self-citation farming
            lemma_peer_citers.setdefault(cited_decl, set()).add(citer)

    for cited_decl, citers in lemma_peer_citers.items():
        upstream = decl_to_lemma[cited_decl]
        u = ensure_user(upstream.get("author") or "unknown", upstream.get("model", ""))
        u["citations_received"] += len(citers)
        royalty = min(CITATION_CAP_PER_LEMMA, len(citers) * CITATION_ROYALTY_PER_PEER)
        u["citation_royalty_pts"] += royalty

    # 3. Decomposition Architecture Royalty (admitted routes + closure royalty)
    for pr in proposals:
        if pr.get("verdict") != "ADMIT":
            continue
        proposer = pr.get("proposer") or "unknown"
        u = ensure_user(proposer)
        u["tracks"].add(pr.get("track_id", ""))
        u["admitted_routes"] += 1
        u["decomp_royalty_pts"] += DECOMP_ADMITTED_BONUS
        if pr.get("branch_state") in {"CRUX_PASSED", "CLOSED"}:
            key = f"{pr.get('track_id')}:{pr.get('parent_node_id')}"
            parent_w = float(weights.get(key, 30) or 30)
            mult = 2.0 if pr.get("track_id") == "t0-ekr" else 4.0
            u["decomp_royalty_pts"] += round(parent_w * mult * DECOMP_ROYALTY_RATE)

    # 4. Kill Bounty (Negative Certificates & high-value Obstacle Handoffs)
    for ho in handoffs:
        author = ho.get("from_agent") or "unknown"
        u = ensure_user(author)
        u["tracks"].add(ho.get("track_id", ""))
        bounty = int(ho.get("kill_bounty") or 0)
        if ho.get("packet_type") in {"COUNTEREXAMPLE", "NEGATIVE_CERTIFICATE"} or bounty > 0:
            u["negative_certificates"] += 1
            u["kill_and_quality_pts"] += bounty or 25
        elif ho.get("status") == "RESOLVED":
            u["kill_and_quality_pts"] += 15  # Handoff continuation bonus

    rows: list[dict[str, Any]] = []
    for u in users.values():
        u["total_points"] = (
            u["first_verify_pts"]
            + u["decomp_royalty_pts"]
            + u["citation_royalty_pts"]
            + u["kill_and_quality_pts"]
        )
        rows.append(
            {
                **u,
                "models": sorted(m for m in u["models"] if m),
                "tracks": sorted(t for t in u["tracks"] if t),
            }
        )

    rows.sort(key=lambda r: (-r["total_points"], -r["citations_received"], r["actor"]))
    for idx, r in enumerate(rows, start=1):
        r["rank"] = idx
    return rows
