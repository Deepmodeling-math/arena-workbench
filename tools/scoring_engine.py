#!/usr/bin/env python3
"""
4-Pillar Incentive-Compatible Collaboration Scoring & Proof-Term Royalty Engine.

Balances PKU individual accountability with strong incentives to decompose, share reusable
0-sorry lemmas, and refute dead ends early:
  1. First-to-Verify Bounty      (first verified 0-sorry proof of a milestone or subgoal)
  2. Decomposition Royalty       (30% architectural bonus when a verified reduction closes/advances)
  3. Proof-Term Citation Royalty (+15 pts per distinct downstream peer citing an upstream lemma, capped)
  4. Kill Bounty & Compact Proof (verified Negative Certificates + shorter/cleaner proof improvements)
"""

from __future__ import annotations

from typing import Any

CITATION_ROYALTY_PER_PEER = 15
CITATION_CAP_PER_LEMMA = 75
COMPACT_PROOF_BONUS = 20
DECOMP_ADMITTED_BONUS = 15
DECOMP_ROYALTY_RATE = 0.30


def compute_royalty_leaderboard(
    lemmas: list[dict[str, Any]],
    proposals: list[dict[str, Any]],
    handoffs: list[dict[str, Any]],
    node_weights: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Aggregate 4-pillar individual + collaboration scores across all contributors."""
    weights = node_weights or {}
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

    # 1. First-to-Verify & Compact Proof bonuses
    for lm in lemmas:
        author = lm.get("author") or "unknown"
        u = ensure_user(author, lm.get("model", ""))
        u["tracks"].add(lm.get("track_id", ""))
        u["verified_lemmas"] += 1
        key = f"{lm.get('track_id')}:{lm.get('node_id')}"
        w = float(weights.get(key, lm.get("weight", 15)) or 15)
        if lm.get("is_first_verify", True):
            # Scale weight cleanly to points (calibration T0 = 2x weight, main T1/T2 = 4x weight)
            mult = 2.0 if lm.get("track_id") == "t0-ekr" else 4.0
            u["first_verify_pts"] += round(w * mult)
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
