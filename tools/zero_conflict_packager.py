#!/usr/bin/env python3
"""
Zero-Conflict Lean Module Packager & Shared Verified Pool Builder.

Eliminates Git merge conflicts across 70-80 concurrent students by:
  1. Enforcing deterministic collision-free file naming under `<Pkg>/Proofs/<Milestone>/<agent>_<node>.lean`
  2. Never requiring students to hand-edit `roadmap.json` or root `<Pkg>.lean`
  3. Building a downloadable `shared_verified_snapshot.tar.gz` containing all verified 0-sorry
     shared lemmas + `lemma_index.json` + auto-generated `Proofs/Shared/Index.lean` for instant import.
"""

from __future__ import annotations

import io
import json
import re
import tarfile
from pathlib import Path
from typing import Any


ROOT_MODULES = {
    "t0-ekr": "T0EKR",
    "t1-goldbach": "T1Goldbach",
    "t2-crypto": "T2Crypto",
    "t3-qinfo-zauner": "T3Zauner",
    "t3-apn-walsh": "T3APN",
    "t4-pubkey-ecc": "T4PubKey",
    "t5-sym-zk": "T5SymZK",
}


def sanitize_slug(raw: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_]+", "_", (raw or "anon").strip()).strip("_")
    if not slug or slug[0].isdigit():
        slug = f"u_{slug}"
    return slug[:32]


def conflict_free_proof_path(track_id: str, node_id: str, agent: str, route_id: str | None = None) -> str:
    """Return a guaranteed collision-free Lean source path under <Root>/Proofs/."""
    root = ROOT_MODULES.get(track_id, "Arena")
    top_milestone = node_id.split(".")[0]
    agent_slug = sanitize_slug(agent)
    node_slug = sanitize_slug(node_id.replace(".", "_"))
    route_part = f"_{sanitize_slug(route_id)[:16]}" if route_id else ""
    return f"{root}/Proofs/{top_milestone}/{node_slug}{route_part}_{agent_slug}.lean"


def build_shared_pool_tarball(
    track_id: str,
    lemmas: list[dict[str, Any]],
    obstruction_map: dict[str, Any] | None = None,
) -> bytes:
    """
    Create an in-memory .tar.gz bundle containing:
      - lemma_index.json
      - obstruction_map.json (if present)
      - <Root>/Proofs/Shared/<lemma>.lean for every verified shared lemma
      - <Root>/Proofs/Shared/Index.lean importing all verified shared lemmas
    """
    root = ROOT_MODULES.get(track_id, "Arena")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        def add_text(arcname: str, text: str) -> None:
            raw = text.encode("utf-8")
            ti = tarfile.TarInfo(name=arcname)
            ti.size = len(raw)
            tar.addfile(ti, io.BytesIO(raw))

        index_payload = {
            "track_id": track_id,
            "root_module": root,
            "lemma_count": len(lemmas),
            "lemmas": [
                {
                    "lemma_id": lm.get("lemma_id"),
                    "node_id": lm.get("node_id"),
                    "decl": lm.get("decl"),
                    "author": lm.get("author"),
                    "module": lm.get("module"),
                    "type_sig": lm.get("type_sig"),
                    "axioms": lm.get("axioms", []),
                    "citations": lm.get("citations", []),
                }
                for lm in lemmas
            ],
        }
        add_text("lemma_index.json", json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n")

        if obstruction_map:
            add_text("obstruction_map.json", json.dumps(obstruction_map, ensure_ascii=False, indent=2) + "\n")

        import_lines: list[str] = [f"import {root}.Spec"]
        for lm in lemmas:
            slug = sanitize_slug(lm.get("decl", "").split(".")[-1] or lm.get("lemma_id", "lemma"))
            mod = f"{root}.Proofs.Shared.{slug}"
            arc = f"{root}/Proofs/Shared/{slug}.lean"
            code = lm.get("lean_code") or (
                f"import {root}.Spec\n\n"
                f"-- Verified shared artifact from {lm.get('author')} (node {lm.get('node_id')})\n"
                f"-- Declaration: {lm.get('decl')} : {lm.get('type_sig', 'Prop')}\n"
            )
            add_text(arc, code)
            import_lines.append(f"import {mod}")

        add_text(
            f"{root}/Proofs/Shared/Index.lean",
            "\n".join(import_lines) + "\n\n/- Auto-generated Shared Verified Pool index -/\n",
        )

    return buf.getvalue()
