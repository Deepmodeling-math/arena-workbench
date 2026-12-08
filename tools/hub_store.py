#!/usr/bin/env python3
"""
SQLite WAL-Backed Concurrent Arena Mesh Hub (v2.1) for 70-80 Students & Heterogeneous Agents.

Provides thread-safe, zero-external-dependency persistence and scheduling with ProofMesh-grade reliability:
  - Dual TTL Rolling Lease (600s initial activity timeout + 1500s rolling TTL)
  - `lease_epoch` optimistic fencing + `submission_id` write-back idempotency
  - Instant `409 task_closed` abort signal on `renew_lease` once a node is closed by a peer
  - Closed Micro-Hole Skeletons (`submit_skeleton`: L3 decomposes into 1-8 closed L1/L2 `chore` holes)
  - Cross-Model-Family Failure Routing + Structured `negative_cache` (`[COMPILER-VERIFIED]` vs
    spotlighted `[AGENT-HYPOTHESIS · untrusted_peer]`)
  - 2-Stage Adaptive Replanning (`chore/normal` -> `hard/L3` upgrade; `NEEDS_REPLAN` halt)
  - Zero-LLM Deterministic Metacognition Monitor (`SAME_CLASS_REPEAT`, `FAMILY_SPREAD`, `STUCK_CHAIN`,
    `HIGH_CHURN`, `STALE_LEASE`)
  - Live Shared Verified Lemma Pool, Gate 1-4 Admission/Kill Control, & 4-Pillar Royalty Engine
"""

from __future__ import annotations

import json
import re
import sqlite3
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .admission_gate import evaluate_branch_admission, evaluate_kill_gate
from .scoring_engine import SHARED_GRACE_MINUTES, compute_royalty_leaderboard
from .zero_conflict_packager import build_shared_pool_tarball, conflict_free_proof_path

INITIAL_ACTIVITY_TTL_SECONDS = 600   # 10 min initial inactivity window (ProofMesh dual TTL)
ROLLING_LEASE_TTL_SECONDS = 1500     # 25 min rolling lease window
REPLAN_COMPILE_MS_THRESHOLD = 900_000  # 15 min cumulative compile wall-time threshold

STAGE1_UPGRADE_CLASSES = {"LOCAL_STUCK", "TACTIC_TIMEOUT", "OOM_BLOWUP"}
STAGE2_COMPILER_CLASSES = {"STATEMENT_FALSE", "MISSING_HYPOTHESIS", "TYPE_MISMATCH", "AXIOM_REJECTED"}

FORBIDDEN_SKELETON_TOKENS = (
    "native_decide",
    "bv_decide",
    "axiom ",
    "admit",
    "unsafe",
    "sorryAx",
    "implemented_by",
    "extern",
)

HOLE_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_']*$")


def _utc_now(now_override: datetime | None = None) -> datetime:
    return now_override if now_override is not None else datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def infer_model_family(model: str | None) -> str:
    """Map heterogeneous student agent/model strings into coarse model families for cross-family routing."""
    m = (model or "").strip().lower()
    if not m or m == "unknown":
        return "other"
    if any(k in m for k in ("claude", "opus", "sonnet", "haiku", "anthropic")):
        return "claude"
    if any(k in m for k in ("codex", "gpt", "o1", "o3", "o4", "openai")):
        return "openai"
    if any(k in m for k in ("gemini", "antigravity", "gemma")):
        return "gemini"
    if any(k in m for k in ("deepseek", "r1")):
        return "deepseek"
    if any(k in m for k in ("qwen", "qwq")):
        return "qwen"
    if any(k in m for k in ("human", "maintainer", "local-lean")):
        return "human"
    return "other"


def spotlight_untrusted_note(raw: str | None) -> str:
    """Wrap peer-authored hypothesis notes in spotlight delimiters to block prompt-injection cross-over."""
    txt = (raw or "").strip()
    if not txt:
        return ""
    cleaned = txt.replace("<<<UNTRUSTED_PEER_NOTE>>>", "[redacted]").replace("<<<END_UNTRUSTED_PEER_NOTE>>>", "[redacted]")
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", cleaned)[:600]
    return f"<<<UNTRUSTED_PEER_NOTE>>> {cleaned} <<<END_UNTRUSTED_PEER_NOTE>>>"


class ArenaHubStore:
    def __init__(self, db_path: Path | str, workbench_root: Path):
        self.db_path = str(db_path)
        self.workbench_root = workbench_root
        self._lock = threading.RLock()
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            if self.db_path != ":memory:":
                self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.execute("PRAGMA busy_timeout=5000;")
            self._init_schema()
            self._migrate_schema()
            self._seed_defaults_if_empty()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS leases (
                lease_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                route_id TEXT,
                agent TEXT NOT NULL,
                student TEXT,
                model TEXT,
                model_family TEXT DEFAULT 'other',
                tier TEXT DEFAULT 'L2',
                role TEXT DEFAULT 'formalizer',
                branch TEXT,
                file_path TEXT,
                claimed_at TEXT NOT NULL,
                initial_deadline TEXT,
                expires_at TEXT NOT NULL,
                last_heartbeat TEXT NOT NULL,
                has_activity INTEGER DEFAULT 0,
                lease_epoch INTEGER DEFAULT 1,
                last_submission_id TEXT,
                no_gain_windows INTEGER DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'ACTIVE'
            );
            CREATE INDEX IF NOT EXISTS idx_leases_active ON leases(track_id, node_id, status);

            CREATE TABLE IF NOT EXISTS verified_lemmas (
                lemma_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                decl TEXT NOT NULL,
                author TEXT NOT NULL,
                student TEXT,
                model TEXT,
                module TEXT,
                type_sig TEXT,
                lean_code TEXT,
                axioms_json TEXT DEFAULT '[]',
                citations_json TEXT DEFAULT '[]',
                token_count INTEGER DEFAULT 0,
                weight REAL DEFAULT 15.0,
                is_first_verify INTEGER DEFAULT 1,
                is_compact_improvement INTEGER DEFAULT 0,
                is_disproof INTEGER DEFAULT 0,
                dominates_all INTEGER DEFAULT 0,
                within_grace_window INTEGER DEFAULT 0,
                submission_id TEXT,
                origin TEXT DEFAULT 'hub',
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_lemmas_track ON verified_lemmas(track_id, node_id);

            CREATE TABLE IF NOT EXISTS branch_proposals (
                proposal_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                parent_node_id TEXT NOT NULL,
                route_id TEXT NOT NULL,
                proposer TEXT NOT NULL,
                paradigm_x TEXT,
                paradigm_y TEXT,
                target_obs_json TEXT DEFAULT '[]',
                bypass_mechanism TEXT,
                crux_claim TEXT,
                verdict TEXT NOT NULL,
                branch_state TEXT NOT NULL,
                novelty_score REAL DEFAULT 0.5,
                gate_report_json TEXT DEFAULT '{}',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS handoffs (
                packet_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                route_id TEXT,
                packet_type TEXT NOT NULL,
                from_agent TEXT NOT NULL,
                to_role TEXT,
                base_commit TEXT,
                branch TEXT,
                remaining_goal TEXT,
                blocker_json TEXT DEFAULT '{}',
                repro_command TEXT,
                status TEXT NOT NULL DEFAULT 'OPEN',
                kill_bounty INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS negative_cache (
                entry_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                failure_class TEXT NOT NULL,
                strategy_fingerprint TEXT NOT NULL,
                model_family TEXT NOT NULL DEFAULT 'other',
                member TEXT NOT NULL,
                compiler_verified_error TEXT DEFAULT '',
                agent_hypothesis TEXT DEFAULT '',
                compile_ms INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_negcache_node ON negative_cache(track_id, node_id, created_at);

            CREATE TABLE IF NOT EXISTS node_overrides (
                track_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                difficulty_override TEXT,
                tier_override TEXT,
                status_override TEXT,
                reason TEXT,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (track_id, node_id)
            );

            CREATE TABLE IF NOT EXISTS skeleton_holes (
                hole_id TEXT PRIMARY KEY,
                track_id TEXT NOT NULL,
                parent_node_id TEXT NOT NULL,
                author TEXT NOT NULL,
                model_family TEXT DEFAULT 'other',
                hole_name TEXT NOT NULL,
                closed_prop TEXT NOT NULL,
                glue_code TEXT DEFAULT '',
                tier TEXT DEFAULT 'L1',
                kept_by_author INTEGER DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'OPEN',
                weight REAL DEFAULT 8.0,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_skeleton_track ON skeleton_holes(track_id, status);

            CREATE TABLE IF NOT EXISTS submission_receipts (
                submission_id TEXT PRIMARY KEY,
                lease_id TEXT,
                lease_epoch INTEGER,
                actor TEXT,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                ts TEXT NOT NULL,
                track_id TEXT,
                node_id TEXT,
                actor TEXT,
                kind TEXT NOT NULL,
                summary TEXT NOT NULL,
                payload_json TEXT DEFAULT '{}'
            );
            """
        )
        self._conn.commit()

    def _ensure_column(self, table: str, column: str, ddl: str) -> None:
        cols = {r["name"] for r in self._conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in cols:
            self._conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")

    def _migrate_schema(self) -> None:
        """Safely migrate pre-v2.1 SQLite databases in-place."""
        self._ensure_column("leases", "model_family", "TEXT DEFAULT 'other'")
        self._ensure_column("leases", "initial_deadline", "TEXT")
        self._ensure_column("leases", "has_activity", "INTEGER DEFAULT 0")
        self._ensure_column("leases", "lease_epoch", "INTEGER DEFAULT 1")
        self._ensure_column("leases", "last_submission_id", "TEXT")

        self._ensure_column("verified_lemmas", "is_disproof", "INTEGER DEFAULT 0")
        self._ensure_column("verified_lemmas", "dominates_all", "INTEGER DEFAULT 0")
        self._ensure_column("verified_lemmas", "within_grace_window", "INTEGER DEFAULT 0")
        self._ensure_column("verified_lemmas", "submission_id", "TEXT")
        self._conn.commit()

    def _seed_defaults_if_empty(self) -> None:
        cnt = self._conn.execute("SELECT COUNT(*) FROM verified_lemmas").fetchone()[0]
        if cnt > 0:
            return
        now = _iso(_utc_now())
        seed_lemmas = [
            (
                "seed-t0-m0", "t0-ekr", "M0", "T0EKR.Proofs.subsetDegree_le_card", "Osgood001", "Osgood001",
                "human-maintainer", "T0EKR.Proofs.Warmup",
                "∀ {n} (F) (D), T0EKR.subsetDegree F D ≤ F.card",
                "import T0EKR.Spec\n-- Verified in main (T0EKR/Proofs/Warmup.lean)\n",
                json.dumps(["propext", "Classical.choice", "Quot.sound"]), "[]", 42, 5.0, 1, 0, "live", now,
            ),
            (
                "seed-t0-m4", "t0-ekr", "M4", "T0EKR.Proofs.m4_binomial_bounds", "Osgood001", "Osgood001",
                "human-maintainer", "T0EKR.Proofs.M4_TechInequalities",
                "T0EKR.M4_BinomialBoundsProp",
                "import T0EKR.Spec\n-- Verified in PR #2 (e930e45), axioms: {propext, Quot.sound}\n",
                json.dumps(["propext", "Quot.sound"]), "[]", 88, 10.0, 1, 0, "live", now,
            ),
            (
                "seed-t1-m0", "t1-goldbach", "M0", "T1Goldbach.Proofs.goldbach_shift_ternary", "Osgood001", "Osgood001",
                "human-maintainer", "T1Goldbach.Proofs.Warmup",
                "∀ n, IsGoldbachDecomp n → IsTernaryGoldbachDecomp (n + 3)",
                "import T1Goldbach.Spec\n-- Verified in main (T1Goldbach/Proofs/Warmup.lean)\n",
                json.dumps(["propext", "Classical.choice", "Quot.sound"]), "[]", 65, 5.0, 1, 0, "live", now,
            ),
            (
                "seed-t2-m0", "t2-crypto", "M0", "T2Crypto.Proofs.zero_mem_qaryLattice", "Osgood001", "Osgood001",
                "human-maintainer", "T2Crypto.Proofs.Warmup",
                "∀ A, IsQaryLatticeMem A 0",
                "import T2Crypto.Spec\n-- Verified in main (T2Crypto/Proofs/Warmup.lean)\n",
                json.dumps(["propext", "Classical.choice", "Quot.sound"]), "[]", 54, 5.0, 1, 0, "live", now,
            ),
        ]
        self._conn.executemany(
            """
            INSERT OR IGNORE INTO verified_lemmas
            (lemma_id, track_id, node_id, decl, author, student, model, module, type_sig, lean_code,
             axioms_json, citations_json, token_count, weight, is_first_verify, is_compact_improvement, origin, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            seed_lemmas,
        )
        self._conn.commit()

    def _log_event(
        self, kind: str, summary: str, track_id: str = "", node_id: str = "", actor: str = "", payload: dict | None = None
    ) -> None:
        self._conn.execute(
            "INSERT INTO events (event_id, ts, track_id, node_id, actor, kind, summary, payload_json) VALUES (?,?,?,?,?,?,?,?)",
            (uuid.uuid4().hex[:12], _iso(_utc_now()), track_id, node_id, actor, kind, summary, json.dumps(payload or {}, ensure_ascii=False)),
        )

    def expire_stale_leases(self, now_override: datetime | None = None) -> int:
        """Enforce Dual TTL: 600s initial inactivity timeout + 1500s rolling lease expiration."""
        with self._lock:
            now_s = _iso(_utc_now(now_override))
            cur_init = self._conn.execute(
                """
                UPDATE leases SET status='EXPIRED_INITIAL_INACTIVITY'
                WHERE status='ACTIVE' AND COALESCE(has_activity, 0)=0
                  AND initial_deadline IS NOT NULL AND initial_deadline < ?
                """,
                (now_s,),
            )
            cur_roll = self._conn.execute(
                "UPDATE leases SET status='EXPIRED' WHERE status='ACTIVE' AND expires_at < ?",
                (now_s,),
            )
            self._conn.commit()
            return cur_init.rowcount + cur_roll.rowcount

    def _load_track_catalog(self) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, float]]:
        """Load task pool across overlays/*.v2.json, obstructions/*.obs.json, and open skeleton_holes."""
        ov_dir = self.workbench_root / "overlays"
        obs_dir = ov_dir / "obstructions"
        tasks: list[dict[str, Any]] = []
        obs_maps: dict[str, dict[str, Any]] = {}
        weights: dict[str, float] = {}

        for obs_file in sorted(obs_dir.glob("*.obs.json")) if obs_dir.is_dir() else []:
            om = json.loads(obs_file.read_text(encoding="utf-8"))
            obs_maps[om["track_id"]] = om

        for ov_file in sorted(ov_dir.glob("*.v2.json")):
            ov = json.loads(ov_file.read_text(encoding="utf-8"))
            tid = ov["track_id"]
            route_axis_by_id: dict[str, dict] = {}
            for m in ov.get("milestone_overlays", []):
                mid = m["id"]
                weights[f"{tid}:{mid}"] = float(m.get("weight", 15) or 15)
                for r in m.get("reductions", []) or []:
                    if r.get("route_id"):
                        route_axis_by_id[r["route_id"]] = r.get("paradigm_axis") or {}
                if mid == "M0" or (tid == "t0-ekr" and mid == "M4"):
                    continue
                tasks.append({
                    "track_id": tid,
                    "node_id": mid,
                    "kind": "milestone",
                    "title": m.get("title_zh") or mid,
                    "tier": m.get("tier", "L2"),
                    "weight": float(m.get("weight", 15) or 15),
                    "is_crux": bool(m.get("is_crux", False)),
                    "max_concurrent_claims": int(m.get("max_concurrent_claims", 2) or 2),
                    "paradigm_axis": m.get("paradigm_axis") or {},
                    "depends_on": m.get("soft_depends_on") if "soft_depends_on" in m else [],
                    "status": "OPEN",
                })

            for sg in ov.get("subgoals", []):
                sid = sg["id"]
                weights[f"{tid}:{sid}"] = float(sg.get("weight", 10) or 10)
                if str(sg.get("status", "")).upper() == "REFUTED":
                    continue
                for r in sg.get("reductions", []) or []:
                    if r.get("route_id"):
                        route_axis_by_id[r["route_id"]] = r.get("paradigm_axis") or {}
                tasks.append({
                    "track_id": tid,
                    "node_id": sid,
                    "route_id": sg.get("route_id"),
                    "kind": "subgoal",
                    "title": sg.get("title_zh") or sg.get("title") or sid,
                    "tier": sg.get("tier", "L2"),
                    "weight": float(sg.get("weight", 10) or 10),
                    "is_crux": bool(sg.get("is_crux", False)),
                    "max_concurrent_claims": int(sg.get("max_concurrent_claims", 2) or 2),
                    "paradigm_axis": route_axis_by_id.get(sg.get("route_id", ""), {}),
                    "depends_on": sg.get("depends_on") or [],
                    "status": "OPEN",
                })

            for t4 in ov.get("l4_tasks", []):
                lid = t4["id"]
                weights[f"{tid}:{lid}"] = float(t4.get("weight", 12) or 12)
                tasks.append({
                    "track_id": tid,
                    "node_id": lid,
                    "kind": t4.get("kind", "l4_task"),
                    "title": t4.get("title_zh") or t4.get("title") or lid,
                    "tier": "L4",
                    "weight": float(t4.get("weight", 12) or 12),
                    "is_crux": False,
                    "max_concurrent_claims": int(t4.get("max_concurrent_claims", 3) or 3),
                    "paradigm_axis": {},
                    "depends_on": [],
                    "status": "OPEN",
                })

        # Include OPEN closed-micro-hole skeleton chores submitted by L3 architects
        hole_rows = self._conn.execute(
            "SELECT * FROM skeleton_holes WHERE status='OPEN' ORDER BY created_at DESC"
        ).fetchall()
        for hr in hole_rows:
            hid = hr["hole_id"]
            tid = hr["track_id"]
            w = float(hr["weight"] or 8.0)
            weights[f"{tid}:{hid}"] = w
            tasks.append({
                "track_id": tid,
                "node_id": hid,
                "parent_node_id": hr["parent_node_id"],
                "kind": "skeleton_hole",
                "title": f"[Skeleton Hole] {hr['parent_node_id']}::{hr['hole_name']}",
                "closed_prop": hr["closed_prop"],
                "tier": hr["tier"] or "L1",
                "weight": w,
                "is_crux": bool(hr["kept_by_author"]),
                "kept_by_author": hr["author"] if hr["kept_by_author"] else None,
                "max_concurrent_claims": 1 if hr["kept_by_author"] else 2,
                "paradigm_axis": {},
                "depends_on": [],
                "status": "OPEN",
            })

        return tasks, obs_maps, weights

    def get_negative_cache_top4(self, track_id: str, node_id: str) -> list[dict[str, Any]]:
        """
        Return Top-4 distinct (failure_class, strategy_fingerprint) negative-cache entries
        with strict trust-boundary separation: `[COMPILER-VERIFIED]` vs spotlighted `[AGENT-HYPOTHESIS]`.
        """
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM negative_cache
                WHERE track_id=? AND node_id=?
                ORDER BY created_at DESC
                """,
                (track_id, node_id),
            ).fetchall()
            dedup: dict[tuple[str, str], dict[str, Any]] = {}
            for r in rows:
                k = (r["failure_class"], r["strategy_fingerprint"])
                if k in dedup:
                    continue
                comp_err = (r["compiler_verified_error"] or "").strip()
                hyp = (r["agent_hypothesis"] or "").strip()
                dedup[k] = {
                    "entry_id": r["entry_id"],
                    "track_id": r["track_id"],
                    "node_id": r["node_id"],
                    "failure_class": r["failure_class"],
                    "strategy_fingerprint": r["strategy_fingerprint"],
                    "model_family": r["model_family"],
                    "member": r["member"],
                    "compile_ms": r["compile_ms"],
                    "compiler_verified": f"[COMPILER-VERIFIED] {comp_err}" if comp_err else None,
                    "agent_hypothesis": f"[AGENT-HYPOTHESIS] {spotlight_untrusted_note(hyp)}" if hyp else None,
                    "trust_tag": "untrusted_peer" if hyp else "compiler_only",
                    "created_at": r["created_at"],
                }
            # Prioritize entries carrying compiler-verified evidence, then recency
            ranked = sorted(
                dedup.values(),
                key=lambda x: (0 if x["compiler_verified"] else 1, x["created_at"]),
                reverse=False,
            )
            # Keep compiler-verified first while ordering each group newest-first
            comp_first = sorted([x for x in dedup.values() if x["compiler_verified"]], key=lambda x: x["created_at"], reverse=True)
            hyp_only = sorted([x for x in dedup.values() if not x["compiler_verified"]], key=lambda x: x["created_at"], reverse=True)
            return (comp_first + hyp_only)[:4]

    def report_failure(
        self,
        track_id: str,
        node_id: str,
        member: str,
        model: str,
        failure_class: str,
        strategy_fingerprint: str,
        compiler_verified_error: str = "",
        agent_hypothesis: str = "",
        compile_ms: int = 0,
    ) -> dict[str, Any]:
        """
        Log a structured failure to `negative_cache` and evaluate 2-Stage Adaptive Replanning:
          - Stage 1: >=2 distinct members hit LOCAL_STUCK / TACTIC_TIMEOUT / OOM_BLOWUP -> upgrade node to `hard/L3`.
          - Stage 2: >=2 distinct model families report compiler-verified STATEMENT_FALSE / MISSING_HYPOTHESIS /
                     TYPE_MISMATCH, OR >=3 total failures, OR cumulative compile_ms >= 900,000ms -> mark `NEEDS_REPLAN`.
        """
        with self._lock:
            entry_id = f"nc-{uuid.uuid4().hex[:10]}"
            family = infer_model_family(model)
            fclass = (failure_class or "UNKNOWN").strip().upper()
            sfp = (strategy_fingerprint or "default").strip()[:120]
            comp_err = (compiler_verified_error or "").strip()[:1200]
            hyp = (agent_hypothesis or "").strip()[:600]
            now_s = _iso(_utc_now())

            self._conn.execute(
                """
                INSERT INTO negative_cache
                (entry_id, track_id, node_id, failure_class, strategy_fingerprint, model_family, member,
                 compiler_verified_error, agent_hypothesis, compile_ms, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """,
                (entry_id, track_id, node_id, fclass, sfp, family, member, comp_err, hyp, int(compile_ms or 0), now_s),
            )

            rows = self._conn.execute(
                "SELECT * FROM negative_cache WHERE track_id=? AND node_id=?",
                (track_id, node_id),
            ).fetchall()

            stage1_members = {r["member"] for r in rows if r["failure_class"] in STAGE1_UPGRADE_CLASSES}
            stage2_compiler_families = {
                r["model_family"]
                for r in rows
                if r["failure_class"] in STAGE2_COMPILER_CLASSES and (r["compiler_verified_error"] or "").strip()
            }
            total_failures = len(rows)
            total_compile_ms = sum(int(r["compile_ms"] or 0) for r in rows)

            replan_stage = 0
            override_row: dict[str, Any] | None = None

            if (
                len(stage2_compiler_families) >= 2
                or total_failures >= 3
                or total_compile_ms >= REPLAN_COMPILE_MS_THRESHOLD
            ):
                replan_stage = 2
                reasons: list[str] = []
                if len(stage2_compiler_families) >= 2:
                    reasons.append(f"{len(stage2_compiler_families)} distinct model families hit compiler-verified blocker")
                if total_failures >= 3:
                    reasons.append(f"{total_failures} cumulative failures")
                if total_compile_ms >= REPLAN_COMPILE_MS_THRESHOLD:
                    reasons.append(f"{total_compile_ms}ms cumulative compile time >= {REPLAN_COMPILE_MS_THRESHOLD}ms")
                reason = "Stage 2 NEEDS_REPLAN: " + "; ".join(reasons)
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO node_overrides
                    (track_id, node_id, difficulty_override, tier_override, status_override, reason, updated_at)
                    VALUES (?,?,?,?,?,?,?)
                    """,
                    (track_id, node_id, "replan", "L3", "NEEDS_REPLAN", reason, now_s),
                )
                override_row = {
                    "track_id": track_id,
                    "node_id": node_id,
                    "difficulty_override": "replan",
                    "tier_override": "L3",
                    "status_override": "NEEDS_REPLAN",
                    "reason": reason,
                    "updated_at": now_s,
                }
                self._log_event("NEEDS_REPLAN", f"Stage 2 halt on {track_id} {node_id}: {reason}", track_id, node_id, member, override_row)
            elif len(stage1_members) >= 2:
                replan_stage = 1
                reason = f"Stage 1 Upgrade: {len(stage1_members)} distinct members hit {fclass} -> escalated to L3/hard"
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO node_overrides
                    (track_id, node_id, difficulty_override, tier_override, status_override, reason, updated_at)
                    VALUES (?,?,?,?,?,?,?)
                    """,
                    (track_id, node_id, "hard", "L3", "UPGRADED_HARD", reason, now_s),
                )
                override_row = {
                    "track_id": track_id,
                    "node_id": node_id,
                    "difficulty_override": "hard",
                    "tier_override": "L3",
                    "status_override": "UPGRADED_HARD",
                    "reason": reason,
                    "updated_at": now_s,
                }
                self._log_event("STAGE1_UPGRADE", f"Stage 1 upgrade on {track_id} {node_id} -> L3/hard", track_id, node_id, member, override_row)
            else:
                self._log_event(
                    "FAILURE_LOGGED",
                    f"{member} ({family}) logged {fclass} on {track_id} {node_id}",
                    track_id, node_id, member, {"failure_class": fclass, "strategy": sfp},
                )

            self._conn.commit()
            return {
                "ok": True,
                "entry_id": entry_id,
                "model_family": family,
                "replan_stage": replan_stage,
                "node_override": override_row,
                "negative_cache_top4": self.get_negative_cache_top4(track_id, node_id),
            }

    def submit_skeleton(
        self,
        track_id: str,
        parent_node_id: str,
        author: str,
        model: str,
        glue_code: str,
        holes: list[dict[str, Any]],
        keep_hole: str | None = None,
    ) -> dict[str, Any]:
        """
        ProofMesh Closed Micro-Hole Skeletons:
        L3 (S/A) architect decomposes a hard parent node into 1-8 closed micro-hole `Prop`s
        (`have h : P := by sorry` with no free vars) spawning L1/L2 `chore` leaf tasks.
        """
        with self._lock:
            if not isinstance(holes, list) or not (1 <= len(holes) <= 8):
                return {"ok": False, "error": "Skeleton must declare between 1 and 8 closed micro-holes."}

            glue = (glue_code or "").strip()
            for tok in FORBIDDEN_SKELETON_TOKENS:
                if tok in glue:
                    return {"ok": False, "error": f"Skeleton glue contains forbidden token `{tok.strip()}`."}

            seen_names: set[str] = set()
            seen_props: set[str] = set()
            validated: list[dict[str, Any]] = []
            for idx, h in enumerate(holes):
                if not isinstance(h, dict):
                    return {"ok": False, "error": f"Hole #{idx + 1} must be an object."}
                hname = (h.get("name") or "").strip()
                prop = (h.get("prop") or "").strip()
                if not hname or not HOLE_NAME_RE.match(hname):
                    return {"ok": False, "error": f"Invalid hole identifier `{hname}`."}
                if hname in seen_names:
                    return {"ok": False, "error": f"Duplicate hole name `{hname}`."}
                if not prop or prop in {"False", "True"} or "?_" in prop or "sorry" in prop:
                    return {"ok": False, "error": f"Hole `{hname}` must have a non-trivial closed Prop (got `{prop}`)."}
                for tok in FORBIDDEN_SKELETON_TOKENS:
                    if tok in prop:
                        return {"ok": False, "error": f"Hole `{hname}` Prop contains forbidden token `{tok.strip()}`."}
                if prop in seen_props:
                    return {"ok": False, "error": f"Duplicate hole Prop in `{hname}`."}
                seen_names.add(hname)
                seen_props.add(prop)
                validated.append({
                    "name": hname,
                    "prop": prop,
                    "tier": (h.get("tier") or "L1").upper(),
                    "weight": float(h.get("weight") or 8.0),
                })

            if keep_hole and keep_hole not in seen_names:
                return {"ok": False, "error": f"`keep_hole` (`{keep_hole}`) must match one of the submitted holes."}

            family = infer_model_family(model)
            now_s = _iso(_utc_now())
            created_holes: list[dict[str, Any]] = []
            kept_lease: dict[str, Any] | None = None

            for idx, vh in enumerate(validated, start=1):
                hole_id = f"{parent_node_id}.H{idx}_{uuid.uuid4().hex[:4]}"
                is_kept = 1 if (keep_hole and vh["name"] == keep_hole) else 0
                htier = "L3" if is_kept else (vh["tier"] if vh["tier"] in {"L1", "L2", "L3"} else "L1")
                self._conn.execute(
                    """
                    INSERT INTO skeleton_holes
                    (hole_id, track_id, parent_node_id, author, model_family, hole_name, closed_prop,
                     glue_code, tier, kept_by_author, status, weight, created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?,'OPEN',?,?)
                    """,
                    (
                        hole_id, track_id, parent_node_id, author, family, vh["name"], vh["prop"],
                        glue, htier, is_kept, vh["weight"], now_s,
                    ),
                )
                created_holes.append({
                    "hole_id": hole_id,
                    "hole_name": vh["name"],
                    "closed_prop": vh["prop"],
                    "tier": htier,
                    "kept_by_author": bool(is_kept),
                    "weight": vh["weight"],
                })
                if is_kept:
                    cl = self.claim_lease(
                        track_id=track_id,
                        node_id=hole_id,
                        agent=author,
                        student=author,
                        model=model,
                        tier="L3",
                        role="architect",
                    )
                    kept_lease = cl.get("lease")

            self._log_event(
                "SKELETON_SUBMITTED",
                f"{author} decomposed {track_id} {parent_node_id} into {len(created_holes)} closed micro-holes",
                track_id, parent_node_id, author, {"holes": [h["hole_id"] for h in created_holes], "keep_hole": keep_hole},
            )
            self._conn.commit()
            return {
                "ok": True,
                "track_id": track_id,
                "parent_node_id": parent_node_id,
                "spawned_holes": created_holes,
                "kept_lease": kept_lease,
            }

    def get_metacognition_signals(self, now_override: datetime | None = None) -> dict[str, Any]:
        """
        Zero-LLM Deterministic Metacognition Monitor (ProofMesh parity).

        Detects systemic stalls without calling any LLM:
          - SAME_CLASS_REPEAT: >=2 failures of the exact same failure_class on the same node
          - FAMILY_SPREAD:     >=2 distinct model families failed on the same node
          - STUCK_CHAIN:       node triggered Stage 1 (L3/hard) or Stage 2 (NEEDS_REPLAN)
          - HIGH_CHURN:        >=2 pruned/inactivity-expired leases on the same node
          - STALE_LEASE:       active lease with has_activity=0 past 75% of its initial TTL
        """
        with self._lock:
            now = _utc_now(now_override)
            signals: list[dict[str, Any]] = []

            # 1. SAME_CLASS_REPEAT & FAMILY_SPREAD from negative_cache
            nc_rows = self._conn.execute("SELECT * FROM negative_cache").fetchall()
            by_node_class: dict[tuple[str, str, str], int] = {}
            by_node_families: dict[tuple[str, str], set[str]] = {}
            for r in nc_rows:
                k_cls = (r["track_id"], r["node_id"], r["failure_class"])
                by_node_class[k_cls] = by_node_class.get(k_cls, 0) + 1
                k_node = (r["track_id"], r["node_id"])
                by_node_families.setdefault(k_node, set()).add(r["model_family"])

            for (tid, nid, fcls), cnt in sorted(by_node_class.items()):
                if cnt >= 2:
                    signals.append({
                        "signal": "SAME_CLASS_REPEAT",
                        "severity": "warn" if cnt == 2 else "critical",
                        "track_id": tid,
                        "node_id": nid,
                        "count": cnt,
                        "detail": f"{cnt} repeated `{fcls}` failures on {tid}:{nid} — inspect negative_cache before retrying.",
                    })

            for (tid, nid), fams in sorted(by_node_families.items()):
                if len(fams) >= 2:
                    signals.append({
                        "signal": "FAMILY_SPREAD",
                        "severity": "critical",
                        "track_id": tid,
                        "node_id": nid,
                        "families": sorted(fams),
                        "detail": f"{len(fams)} distinct model families ({', '.join(sorted(fams))}) failed on {tid}:{nid} — likely structural obstruction or spec gap.",
                    })

            # 2. STUCK_CHAIN from node_overrides
            ov_rows = self._conn.execute("SELECT * FROM node_overrides").fetchall()
            for r in ov_rows:
                signals.append({
                    "signal": "STUCK_CHAIN",
                    "severity": "critical" if r["status_override"] == "NEEDS_REPLAN" else "warn",
                    "track_id": r["track_id"],
                    "node_id": r["node_id"],
                    "status_override": r["status_override"],
                    "detail": r["reason"] or f"Node {r['track_id']}:{r['node_id']} marked {r['status_override']}.",
                })

            # 3. HIGH_CHURN from leases
            churn_rows = self._conn.execute(
                """
                SELECT track_id, node_id, COUNT(*) AS c
                FROM leases
                WHERE status IN ('PRUNED', 'EXPIRED_INITIAL_INACTIVITY', 'EXPIRED')
                GROUP BY track_id, node_id
                HAVING c >= 2
                """
            ).fetchall()
            for r in churn_rows:
                signals.append({
                    "signal": "HIGH_CHURN",
                    "severity": "warn",
                    "track_id": r["track_id"],
                    "node_id": r["node_id"],
                    "count": r["c"],
                    "detail": f"{r['c']} pruned/expired leases on {r['track_id']}:{r['node_id']} — consider L3 skeleton decomposition.",
                })

            # 4. STALE_LEASE on active leases without heartbeat activity near initial TTL
            active_rows = self._conn.execute(
                "SELECT * FROM leases WHERE status='ACTIVE' AND COALESCE(has_activity, 0)=0"
            ).fetchall()
            for r in active_rows:
                t_claim = _parse_iso(r["claimed_at"])
                t_init = _parse_iso(r["initial_deadline"])
                if t_claim and t_init and t_init > t_claim:
                    elapsed = (now - t_claim).total_seconds()
                    total = (t_init - t_claim).total_seconds()
                    if elapsed >= 0.75 * total:
                        signals.append({
                            "signal": "STALE_LEASE",
                            "severity": "warn",
                            "track_id": r["track_id"],
                            "node_id": r["node_id"],
                            "lease_id": r["lease_id"],
                            "agent": r["agent"],
                            "detail": f"Lease {r['lease_id']} ({r['agent']}) has zero activity at {round(100 * elapsed / total)}% of 600s initial TTL.",
                        })

            by_type: dict[str, int] = {}
            for s in signals:
                by_type[s["signal"]] = by_type.get(s["signal"], 0) + 1

            return {
                "checked_at": _iso(now),
                "total_signals": len(signals),
                "counts_by_type": by_type,
                "signals": signals,
            }

    def select_next_task(
        self,
        agent: str,
        tier: str = "L2",
        track_id: str | None = None,
        auto_claim: bool = False,
        student: str = "",
        model: str = "",
        role: str = "formalizer",
        lease_minutes: int = 15,
        include_replan: bool = False,
    ) -> dict[str, Any]:
        """ProofMesh capability-aware + MAP-Elites anti-crowding + Cross-Model-Family Failure Routing dispatcher."""
        self.expire_stale_leases()
        with self._lock:
            tasks, obs_maps, _ = self._load_track_catalog()
            active_rows = self._conn.execute(
                "SELECT track_id, node_id, agent FROM leases WHERE status='ACTIVE'"
            ).fetchall()
            done_rows = self._conn.execute(
                "SELECT DISTINCT track_id, node_id FROM verified_lemmas WHERE is_first_verify=1"
            ).fetchall()
            open_handoff_rows = self._conn.execute(
                "SELECT track_id, node_id FROM handoffs WHERE status='OPEN'"
            ).fetchall()
            override_rows = self._conn.execute("SELECT * FROM node_overrides").fetchall()
            nc_rows = self._conn.execute(
                "SELECT track_id, node_id, model_family FROM negative_cache"
            ).fetchall()

            active_counts: dict[tuple[str, str], int] = {}
            agent_active: set[tuple[str, str]] = set()
            for r in active_rows:
                k = (r["track_id"], r["node_id"])
                active_counts[k] = active_counts.get(k, 0) + 1
                if r["agent"] == agent:
                    agent_active.add(k)

            done_nodes = {(r["track_id"], r["node_id"]) for r in done_rows}
            handoff_nodes = {(r["track_id"], r["node_id"]) for r in open_handoff_rows}
            overrides = {(r["track_id"], r["node_id"]): dict(r) for r in override_rows}

            # Track failure counts by (track, node, model_family) for cross-family routing
            node_family_fails: dict[tuple[str, str], dict[str, int]] = {}
            for r in nc_rows:
                k = (r["track_id"], r["node_id"])
                fam = r["model_family"] or "other"
                node_family_fails.setdefault(k, {})
                node_family_fails[k][fam] = node_family_fails[k].get(fam, 0) + 1

            caller_family = infer_model_family(model)

            cell_active: dict[tuple[str, str, str], int] = {}
            for t in tasks:
                ax = t.get("paradigm_axis") or {}
                if ax.get("x") and ax.get("y"):
                    ck = (t["track_id"], ax["x"], ax["y"])
                    cell_active[ck] = cell_active.get(ck, 0) + active_counts.get((t["track_id"], t["node_id"]), 0)

            tier_order = {"L1": 1, "L2": 2, "L3": 3, "L4": 4}
            req_t = tier_order.get(tier, 2)

            candidates: list[tuple[float, dict[str, Any]]] = []
            for t in tasks:
                if track_id and t["track_id"] != track_id:
                    continue
                k = (t["track_id"], t["node_id"])
                if k in agent_active:
                    continue
                if t.get("kept_by_author") and t["kept_by_author"] != agent:
                    continue
                if k in done_nodes and t["tier"] != "L4":
                    continue

                ov = overrides.get(k)
                if ov and ov.get("status_override") == "NEEDS_REPLAN" and not include_replan:
                    continue

                eff_tier = (ov.get("tier_override") if ov and ov.get("tier_override") else t["tier"])
                cur_claims = active_counts.get(k, 0)
                if cur_claims >= t["max_concurrent_claims"]:
                    continue

                score = 50.0 + float(t["weight"]) * 0.4
                t_dist = abs(tier_order.get(eff_tier, 2) - req_t)
                score += 24.0 if t_dist == 0 else (6.0 if t_dist == 1 else -12.0)

                if t["is_crux"]:
                    score += 22.0
                if t["kind"] == "skeleton_hole" and req_t <= 2:
                    score += 14.0  # Favor L1/L2 students closing L3 micro-holes cleanly!

                # Cross-Model-Family Failure Routing
                routing_note = "standard"
                fam_map = node_family_fails.get(k, {})
                if fam_map and caller_family != "other":
                    own_fails = fam_map.get(caller_family, 0)
                    other_fams = [f for f, c in fam_map.items() if f != caller_family and c > 0]
                    if own_fails > 0:
                        score -= 22.0 * own_fails
                        routing_note = f"own_family_cooldown ({caller_family} x{own_fails})"
                    elif other_fams:
                        score += 16.0
                        routing_note = f"cross_family_fresh_eyes (other failed: {','.join(sorted(other_fams))})"

                score -= cur_claims * 18.0
                ax = t.get("paradigm_axis") or {}
                if ax.get("x") and ax.get("y"):
                    ck = (t["track_id"], ax["x"], ax["y"])
                    score -= cell_active.get(ck, 0) * 5.0
                    om = obs_maps.get(t["track_id"], {})
                    for c in om.get("hypothesis_axes", {}).get("cells", []):
                        if c.get("x") == ax["x"] and c.get("y") == ax["y"]:
                            score += {"frontier": 18.0, "high": 12.0, "medium": 5.0, "low": -15.0}.get(
                                c.get("novelty_priority", "medium"), 0.0
                            )
                if k in handoff_nodes:
                    score += 15.0

                candidates.append((
                    score,
                    {
                        **t,
                        "effective_tier": eff_tier,
                        "active_claims": cur_claims,
                        "dispatch_score": round(score, 2),
                        "routing_note": routing_note,
                        "caller_model_family": caller_family,
                    },
                ))

            if not candidates:
                return {"ok": False, "reason": "All matching task slots are currently saturated, completed, or awaiting replan."}

            candidates.sort(key=lambda x: (-x[0], x[1]["track_id"], x[1]["node_id"]))
            best = candidates[0][1]
            best["suggested_file"] = conflict_free_proof_path(
                best["track_id"], best["node_id"], agent, best.get("route_id")
            )

            lemma_cnt = self._conn.execute(
                "SELECT COUNT(*) FROM verified_lemmas WHERE track_id=?", (best["track_id"],)
            ).fetchone()[0]
            best["shared_lemmas_available"] = lemma_cnt
            best["negative_cache_top4"] = self.get_negative_cache_top4(best["track_id"], best["node_id"])

            result: dict[str, Any] = {
                "ok": True,
                "recommended": best,
                "alternatives": [c[1] for c in candidates[1:4]],
            }
            if auto_claim:
                claim_res = self.claim_lease(
                    track_id=best["track_id"],
                    node_id=best["node_id"],
                    agent=agent,
                    student=student or agent,
                    model=model,
                    tier=tier,
                    role=role,
                    route_id=best.get("route_id"),
                    lease_minutes=lease_minutes,
                )
                result["lease"] = claim_res.get("lease")
            return result

    def claim_lease(
        self,
        track_id: str,
        node_id: str,
        agent: str,
        student: str = "",
        model: str = "",
        tier: str = "L2",
        role: str = "formalizer",
        route_id: str | None = None,
        branch: str | None = None,
        lease_minutes: int = 25,
        initial_ttl_seconds: int = INITIAL_ACTIVITY_TTL_SECONDS,
        rolling_ttl_seconds: int = ROLLING_LEASE_TTL_SECONDS,
        now_override: datetime | None = None,
    ) -> dict[str, Any]:
        self.expire_stale_leases(now_override=now_override)
        with self._lock:
            tasks, _, _ = self._load_track_catalog()
            t_meta = next((t for t in tasks if t["track_id"] == track_id and t["node_id"] == node_id), None)
            max_cap = int(t_meta["max_concurrent_claims"]) if t_meta else 3
            cur_cnt = self._conn.execute(
                "SELECT COUNT(*) FROM leases WHERE track_id=? AND node_id=? AND status='ACTIVE' AND agent!=?",
                (track_id, node_id, agent),
            ).fetchone()[0]
            if cur_cnt >= max_cap:
                return {
                    "ok": False,
                    "reason": f"Node {track_id}:{node_id} reached max concurrent claims ({cur_cnt}/{max_cap}). Call next-task for an uncongested slot.",
                }

            now = _utc_now(now_override)
            eff_rolling_sec = max(rolling_ttl_seconds, max(5, min(60, lease_minutes)) * 60)
            init_deadline = now + timedelta(seconds=max(30, initial_ttl_seconds))
            exp = now + timedelta(seconds=eff_rolling_sec)
            fpath = conflict_free_proof_path(track_id, node_id, agent, route_id)
            br = branch or f"feat/{node_id.lower().replace('.', '_')}-{agent.lower()}"
            lease_id = f"ls-{uuid.uuid4().hex[:10]}"
            family = infer_model_family(model)

            prev_epoch = self._conn.execute(
                "SELECT COALESCE(MAX(lease_epoch), 0) FROM leases WHERE track_id=? AND node_id=?",
                (track_id, node_id),
            ).fetchone()[0]
            lease_epoch = int(prev_epoch or 0) + 1

            self._conn.execute(
                "UPDATE leases SET status='SUPERSEDED' WHERE track_id=? AND node_id=? AND agent=? AND status='ACTIVE'",
                (track_id, node_id, agent),
            )
            self._conn.execute(
                """
                INSERT INTO leases
                (lease_id, track_id, node_id, route_id, agent, student, model, model_family, tier, role, branch, file_path,
                 claimed_at, initial_deadline, expires_at, last_heartbeat, has_activity, lease_epoch, no_gain_windows, status)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,?,0,'ACTIVE')
                """,
                (
                    lease_id, track_id, node_id, route_id, agent, student or agent, model, family, tier, role, br, fpath,
                    _iso(now), _iso(init_deadline), _iso(exp), _iso(now), lease_epoch,
                ),
            )
            self._log_event(
                "CLAIM",
                f"{agent} ({family}) claimed {track_id} {node_id} ({tier}, epoch={lease_epoch})",
                track_id, node_id, agent, {"file": fpath, "lease_epoch": lease_epoch},
            )
            self._conn.commit()
            return {
                "ok": True,
                "lease": {
                    "lease_id": lease_id,
                    "lease_epoch": lease_epoch,
                    "track_id": track_id,
                    "node_id": node_id,
                    "agent": agent,
                    "model_family": family,
                    "branch": br,
                    "file_path": fpath,
                    "initial_deadline": _iso(init_deadline),
                    "expires_at": _iso(exp),
                },
            }

    def renew_lease(
        self,
        lease_id: str,
        crux_progress_delta: float = 0.0,
        weaker_reduction_submitted: bool = False,
        negative_certificate_submitted: bool = False,
        tokens_spent_k: float = 40.0,
        lease_minutes: int = 25,
        lease_epoch: int | None = None,
        rolling_ttl_seconds: int = ROLLING_LEASE_TTL_SECONDS,
        now_override: datetime | None = None,
    ) -> dict[str, Any]:
        """
        Renew lease under Dual TTL + `lease_epoch` fencing + `409 task_closed` instant-stop
        + Gate 4 VoI early-stopping discipline.
        """
        with self._lock:
            row = self._conn.execute("SELECT * FROM leases WHERE lease_id=?", (lease_id,)).fetchone()
            if not row:
                return {"ok": False, "http_status": 404, "error": "lease_not_found", "reason": f"Lease {lease_id} not found."}

            # 1. Check `409 task_closed`: if another peer already closed/proved this node, abort immediately!
            closed_row = self._conn.execute(
                """
                SELECT author, decl, created_at FROM verified_lemmas
                WHERE track_id=? AND node_id=? AND is_first_verify=1
                ORDER BY created_at ASC LIMIT 1
                """,
                (row["track_id"], row["node_id"]),
            ).fetchone()
            if closed_row and closed_row["author"] != row["agent"]:
                self._conn.execute(
                    "UPDATE leases SET status='ABORTED_TASK_CLOSED', last_heartbeat=? WHERE lease_id=?",
                    (_iso(_utc_now(now_override)), lease_id),
                )
                self._log_event(
                    "TASK_CLOSED_ABORT",
                    f"409 task_closed sent to {row['agent']} on {row['track_id']} {row['node_id']} (closed by {closed_row['author']})",
                    row["track_id"], row["node_id"], row["agent"], {"closed_by": closed_row["author"]},
                )
                self._conn.commit()
                return {
                    "ok": False,
                    "http_status": 409,
                    "error": "task_closed",
                    "action": "STOP_IMMEDIATELY",
                    "closed_by": closed_row["author"],
                    "closed_decl": closed_row["decl"],
                    "closed_at": closed_row["created_at"],
                    "reason": f"Node {row['track_id']}:{row['node_id']} was already verified by {closed_row['author']}. Stop immediately and call next-task (already-finished proofs within 60m may still submit for Shared Credit).",
                }

            # 2. Optimistic fencing check on `lease_epoch`
            if lease_epoch is not None and int(lease_epoch) != int(row["lease_epoch"] or 1):
                return {
                    "ok": False,
                    "http_status": 409,
                    "error": "stale_lease_epoch",
                    "expected_epoch": int(row["lease_epoch"] or 1),
                    "got_epoch": int(lease_epoch),
                    "reason": f"Stale lease_epoch ({lease_epoch} != {row['lease_epoch']}). Re-claim before writing back.",
                }

            # 3. Gate 4 VoI early-stopping check + rolling TTL renewal
            no_gain = int(row["no_gain_windows"])
            if crux_progress_delta <= 0.0 and not weaker_reduction_submitted and not negative_certificate_submitted:
                no_gain += 1
            else:
                no_gain = 0

            kg = evaluate_kill_gate(
                branch_id=row["route_id"] or row["node_id"],
                consecutive_no_gain_windows=no_gain,
                crux_progress_delta=crux_progress_delta,
                weaker_reduction_submitted=weaker_reduction_submitted,
                negative_certificate_submitted=negative_certificate_submitted,
                tokens_spent_k=tokens_spent_k,
            )
            now = _utc_now(now_override)
            if kg["decision"] in {"GRACEFUL_KILL", "REFUTED_WITH_BOUNTY"}:
                new_status = "PRUNED" if kg["decision"] == "GRACEFUL_KILL" else "REFUTED"
                self._conn.execute(
                    "UPDATE leases SET status=?, has_activity=1, no_gain_windows=?, last_heartbeat=? WHERE lease_id=?",
                    (new_status, no_gain, _iso(now), lease_id),
                )
                self._log_event(
                    "KILL_GATE",
                    f"Gate 4 {kg['decision']} on {row['track_id']} {row['node_id']} ({row['agent']})",
                    row["track_id"], row["node_id"], row["agent"], kg,
                )
                exp_iso = row["expires_at"]
            else:
                eff_roll = max(rolling_ttl_seconds, max(5, min(60, lease_minutes)) * 60)
                exp = now + timedelta(seconds=eff_roll)
                exp_iso = _iso(exp)
                self._conn.execute(
                    "UPDATE leases SET has_activity=1, no_gain_windows=?, last_heartbeat=?, expires_at=? WHERE lease_id=?",
                    (no_gain, _iso(now), exp_iso, lease_id),
                )
            self._conn.commit()
            return {
                "ok": True,
                "http_status": 200,
                "lease_id": lease_id,
                "lease_epoch": int(row["lease_epoch"] or 1),
                "expires_at": exp_iso,
                "no_gain_windows": no_gain,
                "kill_gate": kg,
            }

    def release_lease(self, lease_id: str, final_status: str = "RELEASED") -> dict[str, Any]:
        with self._lock:
            self._conn.execute("UPDATE leases SET status=? WHERE lease_id=?", (final_status, lease_id))
            self._conn.commit()
            return {"ok": True, "lease_id": lease_id, "status": final_status}

    def register_verified_lemma(self, payload: dict[str, Any], now_override: datetime | None = None) -> dict[str, Any]:
        """
        Publish a Harbor/CI-verified 0-sorry lemma into the live Shared Verified Pool.
        Supports `submission_id` idempotency, `lease_epoch` fencing, 60-min Shared-Credit Grace Window,
        and `is_disproof` / `dominates_all` equal-bounty credit.
        """
        with self._lock:
            sub_id = (payload.get("submission_id") or "").strip() or None
            if sub_id:
                prev = self._conn.execute(
                    "SELECT result_json FROM submission_receipts WHERE submission_id=?",
                    (sub_id,),
                ).fetchone()
                if prev:
                    cached = json.loads(prev["result_json"])
                    cached["idempotent_replay"] = True
                    return cached

            lease_id = payload.get("lease_id")
            lease_epoch = payload.get("lease_epoch")
            if lease_id and lease_epoch is not None:
                lrow = self._conn.execute("SELECT lease_epoch FROM leases WHERE lease_id=?", (lease_id,)).fetchone()
                if not lrow or int(lrow["lease_epoch"] or 1) != int(lease_epoch):
                    return {
                        "ok": False,
                        "http_status": 409,
                        "error": "stale_lease_epoch",
                        "reason": f"Stale lease_epoch on submission for lease `{lease_id}`.",
                    }

            tid = payload["track_id"]
            nid = payload["node_id"]
            decl = payload["decl"]
            author = payload.get("author") or "anonymous"
            now_dt = _utc_now(now_override)
            now = payload.get("created_at") or _iso(now_dt)

            first_row = self._conn.execute(
                """
                SELECT author, created_at FROM verified_lemmas
                WHERE track_id=? AND node_id=? AND is_first_verify=1
                ORDER BY created_at ASC LIMIT 1
                """,
                (tid, nid),
            ).fetchone()
            is_first = 1 if first_row is None else 0
            within_grace = 0
            if first_row is not None and first_row["author"] != author:
                t0 = _parse_iso(first_row["created_at"])
                t_now = _parse_iso(now) or now_dt
                if payload.get("within_grace_window") or (t0 and 0.0 <= (t_now - t0).total_seconds() <= SHARED_GRACE_MINUTES * 60):
                    within_grace = 1

            is_compact = 1 if (first_row is not None and payload.get("is_compact_improvement")) else 0
            is_disproof = 1 if payload.get("is_disproof") else 0
            dominates_all = 1 if payload.get("dominates_all") else 0

            _, _, weights = self._load_track_catalog()
            w = float(payload.get("weight") or weights.get(f"{tid}:{nid}", 15.0))
            lemma_id = f"lm-{uuid.uuid4().hex[:10]}"

            self._conn.execute(
                """
                INSERT INTO verified_lemmas
                (lemma_id, track_id, node_id, decl, author, student, model, module, type_sig, lean_code,
                 axioms_json, citations_json, token_count, weight, is_first_verify, is_compact_improvement,
                 is_disproof, dominates_all, within_grace_window, submission_id, origin, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    lemma_id, tid, nid, decl, author, payload.get("student") or author, payload.get("model") or "",
                    payload.get("module") or "", payload.get("type_sig") or "", payload.get("lean_code") or "",
                    json.dumps(payload.get("axioms") or ["propext", "Classical.choice", "Quot.sound"]),
                    json.dumps(payload.get("citations") or []),
                    int(payload.get("token_count") or 0), w, is_first, is_compact,
                    is_disproof, dominates_all, within_grace, sub_id, payload.get("origin") or "hub", now,
                ),
            )
            self._conn.execute(
                "UPDATE leases SET status='COMPLETED', last_submission_id=? WHERE track_id=? AND node_id=? AND agent=? AND status='ACTIVE'",
                (sub_id, tid, nid, author),
            )
            # Close matching skeleton hole if this verified a micro-hole
            self._conn.execute(
                "UPDATE skeleton_holes SET status='CLOSED' WHERE track_id=? AND hole_id=?",
                (tid, nid),
            )
            tag = " [DISPROOF]" if is_disproof else (" [FIRST]" if is_first else (" [GRACE-60M]" if within_grace else ""))
            self._log_event(
                "LEMMA_VERIFIED",
                f"{author} verified {decl} ({tid} {nid}){tag}",
                tid, nid, author, {"citations": payload.get("citations") or [], "within_grace_window": bool(within_grace)},
            )
            res = {
                "ok": True,
                "lemma_id": lemma_id,
                "is_first_verify": bool(is_first),
                "within_grace_window": bool(within_grace),
                "is_disproof": bool(is_disproof),
                "submission_id": sub_id,
            }
            if sub_id:
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO submission_receipts
                    (submission_id, lease_id, lease_epoch, actor, result_json, created_at)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (sub_id, lease_id, lease_epoch, author, json.dumps(res, ensure_ascii=False), now),
                )
            self._conn.commit()
            return res

    def submit_branch_proposal(self, proposal: dict[str, Any]) -> dict[str, Any]:
        """Run Gate 1-3 Admission Gate on a new OR route proposal and log the verdict."""
        with self._lock:
            tid = proposal["track_id"]
            _, obs_maps, _ = self._load_track_catalog()
            omap = obs_maps.get(tid)
            if not omap:
                return {"ok": False, "reason": f"No obstruction map found for track `{tid}`."}

            existing = [
                {
                    "parent_node_id": r["parent_node_id"],
                    "paradigm_axis": {"x": r["paradigm_x"], "y": r["paradigm_y"]},
                }
                for r in self._conn.execute(
                    "SELECT parent_node_id, paradigm_x, paradigm_y FROM branch_proposals WHERE track_id=? AND verdict='ADMIT'",
                    (tid,),
                ).fetchall()
            ]
            report = evaluate_branch_admission(proposal, omap, existing_routes=existing)
            pid = proposal.get("proposal_id") or f"prp-{uuid.uuid4().hex[:8]}"
            axis = proposal.get("paradigm_axis") or {}

            self._conn.execute(
                """
                INSERT OR REPLACE INTO branch_proposals
                (proposal_id, track_id, parent_node_id, route_id, proposer, paradigm_x, paradigm_y,
                 target_obs_json, bypass_mechanism, crux_claim, verdict, branch_state, novelty_score, gate_report_json, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    pid, tid, proposal.get("parent_node_id", ""), proposal.get("route_id", pid),
                    proposal.get("proposer", "anonymous"), axis.get("x", ""), axis.get("y", ""),
                    json.dumps(proposal.get("target_obstructions") or []),
                    proposal.get("bypass_mechanism", ""), proposal.get("crux_claim", ""),
                    report["verdict"], report["recommended_state"], float(report["novelty_score"]),
                    json.dumps(report, ensure_ascii=False), _iso(_utc_now()),
                ),
            )
            self._log_event(
                "ADMISSION_GATE",
                f"Gate {report['verdict']}: {proposal.get('route_id')} by {proposal.get('proposer')} ({tid} {proposal.get('parent_node_id')})",
                tid, proposal.get("parent_node_id", ""), proposal.get("proposer", ""), report,
            )
            self._conn.commit()
            return {"ok": report["verdict"] == "ADMIT", "report": report}

    def publish_handoff(self, packet: dict[str, Any]) -> dict[str, Any]:
        """Publish a Handoff, Obstacle, or Negative Certificate packet to the blackboard."""
        with self._lock:
            pid = packet.get("packet_id") or f"ho-{uuid.uuid4().hex[:10]}"
            ptype = str(packet.get("packet_type") or "HANDOFF").upper()
            kill_bounty = int(packet.get("kill_bounty") or 0)
            if ptype in {"COUNTEREXAMPLE", "NEGATIVE_CERTIFICATE"} and kill_bounty == 0:
                kg = evaluate_kill_gate(
                    packet.get("route_id") or packet.get("node_id", ""),
                    consecutive_no_gain_windows=0,
                    crux_progress_delta=0.0,
                    weaker_reduction_submitted=False,
                    negative_certificate_submitted=True,
                    tokens_spent_k=float(packet.get("tokens_spent_k") or 60.0),
                )
                kill_bounty = kg["kill_bounty_points"]

            self._conn.execute(
                """
                INSERT OR REPLACE INTO handoffs
                (packet_id, track_id, node_id, route_id, packet_type, from_agent, to_role, base_commit,
                 branch, remaining_goal, blocker_json, repro_command, status, kill_bounty, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    pid, packet["track_id"], packet["node_id"], packet.get("route_id"), ptype,
                    packet.get("from_agent", "anonymous"), packet.get("to_role", "formalizer"),
                    packet.get("base_commit", "HEAD"), packet.get("branch", ""),
                    packet.get("remaining_goal", ""), json.dumps(packet.get("minimal_blocker") or {}, ensure_ascii=False),
                    packet.get("repro_command", ""), packet.get("status") or "OPEN", kill_bounty, _iso(_utc_now()),
                ),
            )
            self._log_event(
                "HANDOFF" if kill_bounty == 0 else "KILL_BOUNTY",
                f"{packet.get('from_agent')} published {ptype} on {packet['track_id']} {packet['node_id']}"
                + (f" (+{kill_bounty} Kill Bounty)" if kill_bounty else ""),
                packet["track_id"], packet["node_id"], packet.get("from_agent", ""), {"kill_bounty": kill_bounty},
            )
            self._conn.commit()
            return {"ok": True, "packet_id": pid, "kill_bounty": kill_bounty}

    def search_lemmas(self, track_id: str | None = None, query: str = "") -> list[dict[str, Any]]:
        with self._lock:
            if track_id:
                rows = self._conn.execute(
                    "SELECT * FROM verified_lemmas WHERE track_id=? ORDER BY created_at DESC", (track_id,)
                ).fetchall()
            else:
                rows = self._conn.execute("SELECT * FROM verified_lemmas ORDER BY created_at DESC").fetchall()
            q = (query or "").strip().lower()
            out: list[dict[str, Any]] = []
            for r in rows:
                item = {
                    "lemma_id": r["lemma_id"],
                    "track_id": r["track_id"],
                    "node_id": r["node_id"],
                    "decl": r["decl"],
                    "author": r["author"],
                    "student": r["student"],
                    "model": r["model"],
                    "module": r["module"],
                    "type_sig": r["type_sig"],
                    "lean_code": r["lean_code"],
                    "axioms": json.loads(r["axioms_json"] or "[]"),
                    "citations": json.loads(r["citations_json"] or "[]"),
                    "token_count": r["token_count"],
                    "weight": r["weight"],
                    "is_first_verify": bool(r["is_first_verify"]),
                    "is_compact_improvement": bool(r["is_compact_improvement"]),
                    "is_disproof": bool(r["is_disproof"]),
                    "dominates_all": bool(r["dominates_all"]),
                    "within_grace_window": bool(r["within_grace_window"]),
                    "origin": r["origin"],
                    "created_at": r["created_at"],
                }
                if not q or q in item["decl"].lower() or q in item["type_sig"].lower() or q in item["node_id"].lower():
                    out.append(item)
            return out

    def export_shared_tarball(self, track_id: str) -> bytes:
        _, obs_maps, _ = self._load_track_catalog()
        lemmas = self.search_lemmas(track_id=track_id)
        return build_shared_pool_tarball(track_id, lemmas, obstruction_map=obs_maps.get(track_id))

    def get_snapshot(self) -> dict[str, Any]:
        """Return full live hub state for dashboard rendering and monitoring."""
        self.expire_stale_leases()
        with self._lock:
            tasks, _, weights = self._load_track_catalog()
            active_leases = [dict(r) for r in self._conn.execute("SELECT * FROM leases WHERE status='ACTIVE' ORDER BY claimed_at DESC").fetchall()]
            lemmas = self.search_lemmas()
            proposals = [
                {
                    **dict(r),
                    "target_obstructions": json.loads(r["target_obs_json"] or "[]"),
                    "gate_report": json.loads(r["gate_report_json"] or "{}"),
                }
                for r in self._conn.execute("SELECT * FROM branch_proposals ORDER BY created_at DESC LIMIT 80").fetchall()
            ]
            handoffs = [
                {
                    **dict(r),
                    "minimal_blocker": json.loads(r["blocker_json"] or "{}"),
                }
                for r in self._conn.execute("SELECT * FROM handoffs ORDER BY created_at DESC LIMIT 80").fetchall()
            ]
            events = [dict(r) for r in self._conn.execute("SELECT * FROM events ORDER BY ts DESC LIMIT 60").fetchall()]
            overrides = [dict(r) for r in self._conn.execute("SELECT * FROM node_overrides ORDER BY updated_at DESC").fetchall()]
            overrides_map = {f"{r['track_id']}:{r['node_id']}": r for r in overrides}

            skeleton_holes = [
                dict(r) for r in self._conn.execute("SELECT * FROM skeleton_holes ORDER BY created_at DESC LIMIT 60").fetchall()
            ]
            neg_rows = self._conn.execute(
                "SELECT * FROM negative_cache ORDER BY created_at DESC LIMIT 40"
            ).fetchall()
            neg_cache = [
                {
                    "entry_id": r["entry_id"],
                    "track_id": r["track_id"],
                    "node_id": r["node_id"],
                    "failure_class": r["failure_class"],
                    "strategy_fingerprint": r["strategy_fingerprint"],
                    "model_family": r["model_family"],
                    "member": r["member"],
                    "compile_ms": r["compile_ms"],
                    "compiler_verified": f"[COMPILER-VERIFIED] {r['compiler_verified_error']}" if (r["compiler_verified_error"] or "").strip() else None,
                    "agent_hypothesis": f"[AGENT-HYPOTHESIS] {spotlight_untrusted_note(r['agent_hypothesis'])}" if (r["agent_hypothesis"] or "").strip() else None,
                    "trust_tag": "untrusted_peer" if (r["agent_hypothesis"] or "").strip() else "compiler_only",
                    "created_at": r["created_at"],
                }
                for r in neg_rows
            ]

            refinement_parents = {
                f"{h['track_id']}:{h['hole_id']}": {"parent_node_id": h["parent_node_id"], "author": h["author"]}
                for h in skeleton_holes
            }
            royalty_lb = compute_royalty_leaderboard(
                lemmas, proposals, handoffs, node_weights=weights, refinement_parents=refinement_parents
            )
            metacog = self.get_metacognition_signals()

            active_by_node: dict[str, int] = {}
            for ls in active_leases:
                k = f"{ls['track_id']}:{ls['node_id']}"
                active_by_node[k] = active_by_node.get(k, 0) + 1

            total_slots = sum(int(t.get("max_concurrent_claims", 2)) for t in tasks)
            return {
                "summary": {
                    "total_concurrent_slots": total_slots,
                    "active_leases": len(active_leases),
                    "verified_lemmas_in_pool": len(lemmas),
                    "proposals_total": len(proposals),
                    "proposals_admitted": sum(1 for p in proposals if p["verdict"] == "ADMIT"),
                    "proposals_rejected": sum(1 for p in proposals if p["verdict"] == "REJECT"),
                    "handoffs_total": len(handoffs),
                    "kill_bounties_awarded": sum(1 for h in handoffs if int(h.get("kill_bounty") or 0) > 0),
                    "negative_cache_entries": len(neg_cache),
                    "needs_replan_nodes": sum(1 for o in overrides if o.get("status_override") == "NEEDS_REPLAN"),
                    "skeleton_holes_open": sum(1 for h in skeleton_holes if h.get("status") == "OPEN"),
                    "metacognition_signals": metacog["total_signals"],
                },
                "active_by_node": active_by_node,
                "active_leases": active_leases[:40],
                "verified_lemmas": lemmas[:60],
                "proposals": proposals,
                "handoffs": handoffs,
                "negative_cache": neg_cache,
                "node_overrides": overrides,
                "node_overrides_map": overrides_map,
                "skeleton_holes": skeleton_holes,
                "metacognition": metacog,
                "events": events,
                "royalty_leaderboard": royalty_lb[:30],
            }
