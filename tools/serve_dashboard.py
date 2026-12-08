#!/usr/bin/env python3
"""
Local server, 70-80 Student Concurrent Arena Mesh Hub API, & Static Bundle Exporter.

Read Endpoints:
  GET /                                 -> dashboard/index.html
  GET /api/arena-v2                     -> Unified live + local repo + v2 overlays + Obstruction Maps + Live Hub State
  GET /api/arena                        -> Live math.verifytask.cn/api/arena pass-through
  GET /api/health                       -> Health & spec integrity summary
  GET /api/hub/state                    -> Live Mesh Hub snapshot (leases, lemmas, proposals, handoffs, royalty board)
  GET /api/hub/next-task                -> ProofMesh capability-aware & MAP-Elites task dispatcher
  GET /api/hub/lemmas                   -> Search Shared Verified Lemma Pool (?track=...&q=...)
  GET /api/hub/shared-bundle.tar.gz     -> Downloadable verified Lean shared pool snapshot (?track=t0-ekr)
  GET /api/hub/leaderboard-v2           -> 4-pillar incentive-compatible royalty leaderboard

Write Endpoints (JSON body):
  POST /api/hub/claim                   -> Acquire 15-min soft lease (anti-crowding enforced)
  POST /api/hub/renew                   -> Renew lease under Gate 4 VoI early-stopping rule
  POST /api/hub/release                 -> Release lease cleanly
  POST /api/hub/lemmas                  -> Publish Harbor/CI-verified 0-sorry lemma to Shared Pool
  POST /api/hub/propose-route           -> Submit new OR route through Gate 1-3 Admission Gate
  POST /api/hub/handoff                 -> Publish Handoff / Obstacle / Negative Certificate packet
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .arena_v2 import build_arena_v2_payload, fetch_live_arena
from .hub_store import ArenaHubStore
from .mcp_endpoint import handle_mcp_jsonrpc

WORKBENCH_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = WORKBENCH_ROOT.parent
DASHBOARD_DIR = WORKBENCH_ROOT / "dashboard"
DEFAULT_DB_PATH = WORKBENCH_ROOT / "data" / "arena_hub.db"

_CACHE: dict[str, object] = {"ts": 0.0, "base_v2": None}
CACHE_TTL_SECONDS = 25.0


def get_hub_store(db_path: Path | str = DEFAULT_DB_PATH) -> ArenaHubStore:
    if not hasattr(get_hub_store, "_instance") or get_hub_store._instance is None:  # type: ignore[attr-defined]
        get_hub_store._instance = ArenaHubStore(db_path, WORKBENCH_ROOT)  # type: ignore[attr-defined]
    return get_hub_store._instance  # type: ignore[attr-defined]


def get_cached_v2(force: bool = False, fetch_live: bool = True, hub: ArenaHubStore | None = None) -> dict:
    now = time.time()
    snap = hub.get_snapshot() if hub else None
    if force or _CACHE["base_v2"] is None or (now - float(_CACHE["ts"])) > CACHE_TTL_SECONDS:
        payload = build_arena_v2_payload(WORKSPACE_ROOT, WORKBENCH_ROOT, fetch_live=fetch_live, hub_snapshot=snap)
        _CACHE["base_v2"] = payload
        _CACHE["ts"] = now
        return payload
    # Always overlay fresh hub snapshot on top of cached external GitHub/live data
    cached = dict(_CACHE["base_v2"])  # type: ignore[arg-type]
    if snap is not None:
        cached["hub"] = snap
        active_by_node = snap.get("active_by_node", {})
        for tr in cached.get("tracks", []):
            tid = tr["id"]
            for m in tr.get("milestones", []):
                m["hub_active_claims"] = active_by_node.get(f"{tid}:{m['id']}", 0)
            for sg in tr.get("subgoals", []):
                sg["hub_active_claims"] = active_by_node.get(f"{tid}:{sg['id']}", 0)
    return cached


class ArenaHandler(SimpleHTTPRequestHandler):
    fetch_live: bool = True
    hub_store: ArenaHubStore | None = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DASHBOARD_DIR), **kwargs)

    def _send_json(self, data: dict | list, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        force = qs.get("refresh", ["0"])[0] in {"1", "true", "yes"}
        hub = self.hub_store or get_hub_store()

        if parsed.path == "/api/arena-v2":
            self._send_json(get_cached_v2(force=force, fetch_live=self.fetch_live, hub=hub))
            return

        if parsed.path == "/api/arena":
            live, _ = fetch_live_arena() if self.fetch_live else (None, "offline")
            self._send_json(live if live is not None else get_cached_v2(force=force, fetch_live=False, hub=hub))
            return

        if parsed.path == "/api/health":
            v2 = get_cached_v2(force=False, fetch_live=self.fetch_live, hub=hub)
            self._send_json({
                "ok": True,
                "schema_version": v2.get("schema_version"),
                "live_source_status": v2.get("live_source_status"),
                "v2_summary": v2.get("v2_summary"),
                "hub_summary": (v2.get("hub") or {}).get("summary"),
            })
            return

        if parsed.path == "/api/hub/state":
            self._send_json(hub.get_snapshot())
            return

        if parsed.path == "/api/hub/next-task":
            agent = qs.get("agent", ["guest-agent"])[0]
            tier = qs.get("tier", ["L2"])[0]
            track = qs.get("track", [None])[0]
            auto_claim = qs.get("auto_claim", ["0"])[0] in {"1", "true", "yes"}
            model = qs.get("model", [""])[0]
            self._send_json(hub.select_next_task(agent=agent, tier=tier, track_id=track, auto_claim=auto_claim, model=model))
            return

        if parsed.path == "/api/hub/lemmas":
            track = qs.get("track", [None])[0]
            q = qs.get("q", [""])[0]
            self._send_json({"lemmas": hub.search_lemmas(track_id=track, query=q)})
            return

        if parsed.path == "/api/hub/shared-bundle.tar.gz":
            track = qs.get("track", ["t0-ekr"])[0]
            tar_bytes = hub.export_shared_tarball(track)
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/gzip")
            self.send_header("Content-Disposition", f'attachment; filename="{track}-shared-verified.tar.gz"')
            self.send_header("Content-Length", str(len(tar_bytes)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(tar_bytes)
            return

        if parsed.path == "/api/hub/leaderboard-v2":
            self._send_json({"leaderboard": hub.get_snapshot().get("royalty_leaderboard", [])})
            return

        if parsed.path == "/api/hub/metacognition":
            self._send_json(hub.get_metacognition_signals())
            return

        if parsed.path == "/api/hub/negative-cache":
            track = qs.get("track", [None])[0]
            node = qs.get("node", [None])[0]
            if track and node:
                self._send_json({"entries": hub.get_negative_cache_top4(track, node)})
            else:
                self._send_json({"entries": hub.get_snapshot().get("negative_cache", [])})
            return

        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        hub = self.hub_store or get_hub_store()
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"ok": False, "error": f"Invalid JSON body: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/mcp":
            resp_obj, code = handle_mcp_jsonrpc(hub, body)
            if resp_obj is None:
                self.send_response(code)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
            else:
                self._send_json(resp_obj, code)
            return

        if parsed.path == "/api/hub/claim":
            res = hub.claim_lease(
                track_id=body["track_id"],
                node_id=body["node_id"],
                agent=body["agent"],
                student=body.get("student", ""),
                model=body.get("model", ""),
                tier=body.get("tier", "L2"),
                role=body.get("role", "formalizer"),
                route_id=body.get("route_id"),
                branch=body.get("branch"),
                lease_minutes=int(body.get("lease_minutes", 25)),
            )
            self._send_json(res, HTTPStatus.OK if res.get("ok") else HTTPStatus.CONFLICT)
            return

        if parsed.path == "/api/hub/renew":
            res = hub.renew_lease(
                lease_id=body["lease_id"],
                lease_epoch=body.get("lease_epoch"),
                crux_progress_delta=float(body.get("crux_progress_delta", 0.0)),
                weaker_reduction_submitted=bool(body.get("weaker_reduction_submitted", False)),
                negative_certificate_submitted=bool(body.get("negative_certificate_submitted", False)),
                tokens_spent_k=float(body.get("tokens_spent_k", 40.0)),
                lease_minutes=int(body.get("lease_minutes", 25)),
            )
            status = int(res.get("http_status") or (200 if res.get("ok") else 409))
            self._send_json(res, status)
            return

        if parsed.path == "/api/hub/release":
            res = hub.release_lease(body["lease_id"], body.get("status", "RELEASED"))
            self._send_json(res)
            return

        if parsed.path == "/api/hub/lemmas":
            res = hub.register_verified_lemma(body)
            status = int(res.get("http_status") or (200 if res.get("ok") else 409))
            self._send_json(res, status)
            return

        if parsed.path == "/api/hub/skeleton":
            res = hub.submit_skeleton(
                track_id=body["track_id"],
                parent_node_id=body["parent_node_id"],
                author=body.get("author") or "anonymous",
                model=body.get("model", ""),
                glue_code=body.get("glue_code", ""),
                holes=body.get("holes") or [],
                keep_hole=body.get("keep_hole"),
            )
            self._send_json(res, HTTPStatus.OK if res.get("ok") else HTTPStatus.UNPROCESSABLE_ENTITY)
            return

        if parsed.path == "/api/hub/failure":
            res = hub.report_failure(
                track_id=body["track_id"],
                node_id=body["node_id"],
                member=body.get("member") or body.get("agent") or "anonymous",
                model=body.get("model", ""),
                failure_class=body.get("failure_class") or "LOCAL_STUCK",
                strategy_fingerprint=body.get("strategy_fingerprint") or "default",
                compiler_verified_error=body.get("compiler_verified_error", ""),
                agent_hypothesis=body.get("agent_hypothesis", ""),
                compile_ms=int(body.get("compile_ms", 0)),
            )
            self._send_json(res)
            return

        if parsed.path == "/api/hub/propose-route":
            res = hub.submit_branch_proposal(body)
            self._send_json(res, HTTPStatus.OK if res.get("ok") else HTTPStatus.UNPROCESSABLE_ENTITY)
            return

        if parsed.path == "/api/hub/handoff":
            res = hub.publish_handoff(body)
            self._send_json(res)
            return

        self._send_json({"ok": False, "error": f"Unknown endpoint: {parsed.path}"}, HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def export_static_bundle(out_dir: Path, fetch_live: bool = True, hub: ArenaHubStore | None = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname in ("index.html", "styles.css", "app.js"):
        shutil.copy2(DASHBOARD_DIR / fname, out_dir / fname)
    data_dir = out_dir / "data"
    data_dir.mkdir(exist_ok=True)
    snap = hub.get_snapshot() if hub else get_hub_store().get_snapshot()
    payload = build_arena_v2_payload(WORKSPACE_ROOT, WORKBENCH_ROOT, fetch_live=fetch_live, hub_snapshot=snap)
    (data_dir / "arena-v2.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Exported standalone static bundle to {out_dir}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Serve or export the Formal Math Arena v2 Mesh Hub & Dashboard")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    ap.add_argument("--offline", action="store_true", help="Do not fetch math.verifytask.cn/api/arena")
    ap.add_argument("--export", type=Path, default=None, help="Export static bundle to directory and exit")
    args = ap.parse_args()

    hub = ArenaHubStore(args.db, WORKBENCH_ROOT)
    if args.export:
        export_static_bundle(args.export.resolve(), fetch_live=not args.offline, hub=hub)
        hub.close()
        return 0

    ArenaHandler.fetch_live = not args.offline
    ArenaHandler.hub_store = hub
    server = ThreadingHTTPServer((args.host, args.port), ArenaHandler)
    print(f"Formal Math Arena v2 Mesh Hub & Dashboard listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()
        hub.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
