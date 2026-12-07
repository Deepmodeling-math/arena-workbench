#!/usr/bin/env python3
"""
Multi-Agent Collaboration CLI for Deepmodeling-math Formal Math Arena.

Commands:
  claim       Generate a standardized 15-min soft Claim Lease JSON (and GitHub Issue comment body)
  handoff     Generate & validate a structured Handoff / Obstacle Packet JSON
  provenance  Extract cross-file / cross-declaration Lean reference provenance from a track repo
  audit       Audit all v2 overlays against local repos (bindings hash + AND-OR tree validation)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .arena_v2 import build_arena_v2_payload
from .lean_parser import scan_repo_lean


REQUIRED_HANDOFF_FIELDS = [
    "packet_id",
    "packet_type",
    "track_id",
    "node_id",
    "from_agent",
    "base_commit",
    "branch",
    "created_at",
    "repro_command",
    "remaining_goal",
]


def _git_head(repo_dir: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo_dir), "rev-parse", "--short", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return out or "unknown"
    except Exception:
        return "unknown"


def cmd_claim(args: argparse.Namespace) -> int:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=args.lease_minutes)
    base_commit = args.base_commit
    if not base_commit:
        candidate = Path(__file__).resolve().parent.parent.parent / args.track
        base_commit = _git_head(candidate) if candidate.is_dir() else "HEAD"

    lease = {
        "agent": args.agent,
        "agent_type": args.agent_type,
        "role": args.role,
        "branch": args.branch or f"feat/{args.node.lower()}-{args.agent.lower()}",
        "base_commit": base_commit,
        "pr_number": args.pr,
        "issue_number": args.issue,
        "claimed_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lease_expires_at": expires.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "last_heartbeat_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "strategy_note": args.strategy or "",
    }
    print(json.dumps(lease, ensure_ascii=False, indent=2))
    if args.markdown:
        print("\n--- GitHub Issue / Draft PR Claim Block ---")
        print(
            f"### Claim Lease: `{args.track}` / `{args.node}`\n"
            f"- **Agent**: `{lease['agent']}` ({lease['agent_type']} · `{lease['role']}`)\n"
            f"- **Branch**: `{lease['branch']}` @ `{lease['base_commit']}`\n"
            f"- **Lease Window**: `{lease['claimed_at']}` → `{lease['lease_expires_at']}` ({args.lease_minutes} min soft lease)\n"
            f"- **Strategy**: {lease['strategy_note'] or 'TBD'}\n"
        )
    return 0


def cmd_handoff(args: argparse.Namespace) -> int:
    now = datetime.now(timezone.utc)
    candidate = Path(__file__).resolve().parent.parent.parent / args.track
    base_commit = args.base_commit or (_git_head(candidate) if candidate.is_dir() else "HEAD")
    packet_id = f"{args.track}-{args.node}-{now.strftime('%Y%m%d%H%M%S')}"

    packet = {
        "packet_id": packet_id,
        "packet_type": args.packet_type,
        "track_id": args.track,
        "node_id": args.node,
        "route_id": args.route_id,
        "from_agent": args.agent,
        "from_role": args.from_role,
        "to_role": args.to_role,
        "base_commit": base_commit,
        "branch": args.branch,
        "created_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "OPEN",
        "repro_command": args.repro,
        "verified_helpers": [],
        "remaining_goal": args.goal,
        "minimal_blocker": {
            "category": args.blocker_category,
            "lean_error": args.blocker_error or "",
            "goal_state": args.goal_state or "",
            "suggested_split": args.suggested_split or "",
        },
        "tried_routes": [],
        "certificates": [],
    }
    missing = [k for k in REQUIRED_HANDOFF_FIELDS if not packet.get(k)]
    if missing:
        print(f"[ERROR] Missing required fields: {missing}", file=sys.stderr)
        return 1

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Saved handoff packet to {out_path}")
    else:
        print(json.dumps(packet, ensure_ascii=False, indent=2))
    return 0


def cmd_provenance(args: argparse.Namespace) -> int:
    repo_dir = Path(args.repo).resolve()
    info = scan_repo_lean(repo_dir)
    if not info.get("present"):
        print(f"[ERROR] Repo not found: {repo_dir}", file=sys.stderr)
        return 1
    out = {
        "repo": repo_dir.name,
        "files": info["files"],
        "declaration_count": len(info["declarations"]),
        "reference_count": len(info["references"]),
        "cross_file_references": [r for r in info["references"] if r["cross_file"]],
        "proof_to_proof_reuse": [r for r in info["references"] if r["is_proof_reuse"]],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_audit(_args: argparse.Namespace) -> int:
    workbench_root = Path(__file__).resolve().parent.parent
    workspace_root = workbench_root.parent
    payload = build_arena_v2_payload(workspace_root, workbench_root, fetch_live=False)
    ok = True
    for t in payload["tracks"]:
        v = t["v2_validation"]
        si = t.get("spec_integrity", {})
        status = "PASS" if (v["ok"] and si.get("ok", True)) else "FAIL"
        if status != "PASS":
            ok = False
        print(
            f"[{status}] {t['id']}: bindings_compatible={v['bindings_compatible']} "
            f"spec_intact={si.get('ok')} routes={t['analytics']['route_count']} "
            f"subgoals={t['analytics']['subgoal_count']} frontier={t['analytics']['unlocked_frontier']} "
            f"critical_path={t['analytics']['critical_path']}"
        )
        for err in v.get("errors", []):
            print(f"   ERROR: {err}")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Formal Math Arena Multi-Agent Collaboration CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_claim = sub.add_parser("claim", help="Create/renew a soft claim lease")
    p_claim.add_argument("--track", required=True)
    p_claim.add_argument("--node", required=True)
    p_claim.add_argument("--agent", required=True)
    p_claim.add_argument("--agent-type", default="hybrid", choices=["human", "codex", "antigravity", "claude", "custom", "hybrid"])
    p_claim.add_argument("--role", default="formalizer", choices=["architect", "explorer", "formalizer", "critic", "integrator"])
    p_claim.add_argument("--branch", default=None)
    p_claim.add_argument("--base-commit", default=None)
    p_claim.add_argument("--lease-minutes", type=int, default=15)
    p_claim.add_argument("--pr", type=int, default=None)
    p_claim.add_argument("--issue", type=int, default=None)
    p_claim.add_argument("--strategy", default="")
    p_claim.add_argument("--markdown", action="store_true")
    p_claim.set_defaults(func=cmd_claim)

    p_ho = sub.add_parser("handoff", help="Emit a structured Handoff/Obstacle Packet")
    p_ho.add_argument("--track", required=True)
    p_ho.add_argument("--node", required=True)
    p_ho.add_argument("--packet-type", default="HANDOFF", choices=["HANDOFF", "OBSTACLE", "CERTIFICATE", "COUNTEREXAMPLE", "REVIEW_NOTE"])
    p_ho.add_argument("--route-id", default=None)
    p_ho.add_argument("--agent", required=True)
    p_ho.add_argument("--from-role", default="explorer", choices=["architect", "explorer", "formalizer", "critic", "integrator"])
    p_ho.add_argument("--to-role", default="formalizer", choices=["architect", "explorer", "formalizer", "critic", "integrator"])
    p_ho.add_argument("--branch", required=True)
    p_ho.add_argument("--base-commit", default=None)
    p_ho.add_argument("--repro", required=True)
    p_ho.add_argument("--goal", required=True)
    p_ho.add_argument("--blocker-category", default="missing_mathlib_lemma")
    p_ho.add_argument("--blocker-error", default="")
    p_ho.add_argument("--goal-state", default="")
    p_ho.add_argument("--suggested-split", default="")
    p_ho.add_argument("--out", default=None)
    p_ho.set_defaults(func=cmd_handoff)

    p_prov = sub.add_parser("provenance", help="Extract Lean reference provenance from a track repo")
    p_prov.add_argument("repo", help="Path to local track repo (e.g. ../t0-ekr)")
    p_prov.set_defaults(func=cmd_provenance)

    p_aud = sub.add_parser("audit", help="Audit all v2 overlays against local repos")
    p_aud.set_defaults(func=cmd_audit)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
