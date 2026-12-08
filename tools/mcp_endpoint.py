#!/usr/bin/env python3
"""
Zero-Dependency Native Model Context Protocol (MCP) JSON-RPC 2.0 Endpoint for Arena Mesh Hub (v2.1).

Mounted at `POST /mcp` on `serve_dashboard.py` so Claude Code, Codex, Antigravity, Cursor, and
Bohrium Playground agents can connect natively with zero extra glue scripts.

Exposes 8 ProofMesh-compatible MCP tools backed directly by `ArenaHubStore`:
  1. arena_next_task
  2. arena_claim_lease
  3. arena_renew_lease
  4. arena_search_lemmas
  5. arena_submit_skeleton
  6. arena_report_failure
  7. arena_propose_route
  8. arena_metacognition
"""

from __future__ import annotations

import json
from typing import Any

from .hub_store import ArenaHubStore

MCP_PROTOCOL_VERSION = "2025-03-26"
MCP_SERVER_INFO = {"name": "arena-workbench-mcp", "version": "2.1.0"}

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "arena_next_task",
        "description": (
            "Select the highest-value uncongested task using ProofMesh L1-L4 capability matching, "
            "MAP-Elites anti-crowding, and Cross-Model-Family Failure Routing. Returns top-4 structured "
            "negative_cache entries separating [COMPILER-VERIFIED] errors from spotlighted [AGENT-HYPOTHESIS]."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent": {"type": "string", "description": "Unique student/agent identifier"},
                "tier": {"type": "string", "enum": ["L1", "L2", "L3", "L4"], "default": "L2"},
                "track_id": {"type": "string", "description": "Optional track filter (e.g. t0-ekr, t3-qinfo-zauner)"},
                "model": {"type": "string", "description": "Model name for cross-family routing (e.g. claude-opus, codex, gemini-4)"},
                "auto_claim": {"type": "boolean", "default": False},
                "include_replan": {"type": "boolean", "default": False},
            },
            "required": ["agent"],
        },
    },
    {
        "name": "arena_claim_lease",
        "description": "Acquire a Dual-TTL rolling soft lease (600s initial activity + 1500s rolling) with `lease_epoch` and conflict-free file path.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "track_id": {"type": "string"},
                "node_id": {"type": "string"},
                "agent": {"type": "string"},
                "student": {"type": "string"},
                "model": {"type": "string"},
                "tier": {"type": "string", "default": "L2"},
                "role": {"type": "string", "default": "formalizer"},
                "route_id": {"type": "string"},
                "lease_minutes": {"type": "integer", "default": 25},
            },
            "required": ["track_id", "node_id", "agent"],
        },
    },
    {
        "name": "arena_renew_lease",
        "description": (
            "Renew an active lease with `lease_epoch` optimistic fencing and Gate 4 VoI early-stopping check. "
            "Returns `error: task_closed` with `action: STOP_IMMEDIATELY` if a peer already verified the node."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "lease_id": {"type": "string"},
                "lease_epoch": {"type": "integer"},
                "crux_progress_delta": {"type": "number", "default": 0.0},
                "weaker_reduction_submitted": {"type": "boolean", "default": False},
                "negative_certificate_submitted": {"type": "boolean", "default": False},
                "tokens_spent_k": {"type": "number", "default": 40.0},
            },
            "required": ["lease_id"],
        },
    },
    {
        "name": "arena_search_lemmas",
        "description": "Search live verified 0-sorry lemmas in the Shared Verified Pool to import and cite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "track_id": {"type": "string"},
                "query": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "arena_submit_skeleton",
        "description": (
            "L3 architect decomposes a hard node into 1-8 closed micro-hole Propositions (no free variables), "
            "spawning L1/L2 `chore` tasks while optionally keeping one hard hole (`keep_hole`)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "track_id": {"type": "string"},
                "parent_node_id": {"type": "string"},
                "author": {"type": "string"},
                "model": {"type": "string", "default": ""},
                "glue_code": {"type": "string"},
                "holes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "prop": {"type": "string"},
                            "tier": {"type": "string", "default": "L1"},
                            "weight": {"type": "number", "default": 8.0},
                        },
                        "required": ["name", "prop"],
                    },
                },
                "keep_hole": {"type": "string"},
            },
            "required": ["track_id", "parent_node_id", "author", "glue_code", "holes"],
        },
    },
    {
        "name": "arena_report_failure",
        "description": (
            "Log a structured proof failure into `negative_cache` (strictly separating compiler-verified errors "
            "from untrusted peer hypotheses) and trigger 2-Stage Adaptive Replanning (`L3/hard` or `NEEDS_REPLAN`)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "track_id": {"type": "string"},
                "node_id": {"type": "string"},
                "member": {"type": "string"},
                "model": {"type": "string", "default": ""},
                "failure_class": {"type": "string"},
                "strategy_fingerprint": {"type": "string"},
                "compiler_verified_error": {"type": "string", "default": ""},
                "agent_hypothesis": {"type": "string", "default": ""},
                "compile_ms": {"type": "integer", "default": 0},
            },
            "required": ["track_id", "node_id", "member", "failure_class", "strategy_fingerprint"],
        },
    },
    {
        "name": "arena_propose_route",
        "description": "Submit a competing OR reduction route proposal to Gate 1-3 Admission Gate against Phase 0 Obstruction Maps.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "proposal": {"type": "object", "description": "Full branch-proposal JSON object"},
            },
            "required": ["proposal"],
        },
    },
    {
        "name": "arena_metacognition",
        "description": "Fetch Zero-LLM deterministic metacognition signals (SAME_CLASS_REPEAT, FAMILY_SPREAD, STUCK_CHAIN, HIGH_CHURN, STALE_LEASE).",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _jsonrpc_ok(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_err(req_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


def _dispatch_tool(hub: ArenaHubStore, name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "arena_next_task":
        return hub.select_next_task(
            agent=args["agent"],
            tier=args.get("tier", "L2"),
            track_id=args.get("track_id"),
            auto_claim=bool(args.get("auto_claim", False)),
            model=args.get("model", ""),
            include_replan=bool(args.get("include_replan", False)),
        )
    if name == "arena_claim_lease":
        return hub.claim_lease(
            track_id=args["track_id"],
            node_id=args["node_id"],
            agent=args["agent"],
            student=args.get("student", ""),
            model=args.get("model", ""),
            tier=args.get("tier", "L2"),
            role=args.get("role", "formalizer"),
            route_id=args.get("route_id"),
            lease_minutes=int(args.get("lease_minutes", 25)),
        )
    if name == "arena_renew_lease":
        return hub.renew_lease(
            lease_id=args["lease_id"],
            lease_epoch=args.get("lease_epoch"),
            crux_progress_delta=float(args.get("crux_progress_delta", 0.0)),
            weaker_reduction_submitted=bool(args.get("weaker_reduction_submitted", False)),
            negative_certificate_submitted=bool(args.get("negative_certificate_submitted", False)),
            tokens_spent_k=float(args.get("tokens_spent_k", 40.0)),
        )
    if name == "arena_search_lemmas":
        return {"ok": True, "lemmas": hub.search_lemmas(track_id=args.get("track_id"), query=args.get("query", ""))}
    if name == "arena_submit_skeleton":
        return hub.submit_skeleton(
            track_id=args["track_id"],
            parent_node_id=args["parent_node_id"],
            author=args["author"],
            model=args.get("model", ""),
            glue_code=args.get("glue_code", ""),
            holes=args.get("holes") or [],
            keep_hole=args.get("keep_hole"),
        )
    if name == "arena_report_failure":
        return hub.report_failure(
            track_id=args["track_id"],
            node_id=args["node_id"],
            member=args["member"],
            model=args.get("model", ""),
            failure_class=args["failure_class"],
            strategy_fingerprint=args["strategy_fingerprint"],
            compiler_verified_error=args.get("compiler_verified_error", ""),
            agent_hypothesis=args.get("agent_hypothesis", ""),
            compile_ms=int(args.get("compile_ms", 0)),
        )
    if name == "arena_propose_route":
        prop = args.get("proposal") if isinstance(args.get("proposal"), dict) else args
        return hub.submit_branch_proposal(prop)
    if name == "arena_metacognition":
        return {"ok": True, **hub.get_metacognition_signals()}
    raise KeyError(f"Unknown MCP tool: {name}")


def handle_mcp_jsonrpc(hub: ArenaHubStore, body: dict[str, Any]) -> tuple[dict[str, Any] | None, int]:
    """Process one MCP JSON-RPC 2.0 request and return `(response_dict_or_None, http_status)`."""
    if not isinstance(body, dict) or body.get("jsonrpc") != "2.0" or "method" not in body:
        return _jsonrpc_err(body.get("id") if isinstance(body, dict) else None, -32600, "Invalid JSON-RPC 2.0 request"), 400

    req_id = body.get("id")
    method = str(body.get("method"))
    params = body.get("params") or {}

    if method == "initialize":
        return _jsonrpc_ok(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": MCP_SERVER_INFO,
            },
        ), 200

    if method in {"notifications/initialized", "initialized"}:
        return (None, 202) if req_id is None else (_jsonrpc_ok(req_id, {}), 200)

    if method == "ping":
        return _jsonrpc_ok(req_id, {}), 200

    if method == "tools/list":
        return _jsonrpc_ok(req_id, {"tools": MCP_TOOLS}), 200

    if method == "tools/call":
        tname = params.get("name")
        targs = params.get("arguments") or {}
        if not tname:
            return _jsonrpc_err(req_id, -32602, "Missing `params.name`"), 400
        try:
            res = _dispatch_tool(hub, str(tname), targs if isinstance(targs, dict) else {})
            is_err = not bool(res.get("ok", True))
            return _jsonrpc_ok(
                req_id,
                {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}],
                    "structuredContent": res,
                    "isError": is_err,
                },
            ), 200
        except KeyError as exc:
            return _jsonrpc_err(req_id, -32601, str(exc)), 404
        except Exception as exc:
            return _jsonrpc_err(req_id, -32602, f"Tool execution error: {exc}"), 400

    return _jsonrpc_err(req_id, -32601, f"Method not found: {method}"), 404
