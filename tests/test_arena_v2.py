#!/usr/bin/env python3
"""Unit & red-team regression tests for Roadmap v2, AND-OR verification, and Arena aggregator."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.arena_v2 import build_arena_v2_payload, check_local_spec_integrity
from tools.lean_parser import scan_repo_lean
from tools.serve_dashboard import export_static_bundle
from tools.verify_reduction_tree import (
    canonical_roadmap_bindings_hash,
    evaluate_and_or_tree,
    generate_lean_verification_probe,
    validate_roadmap_v2,
)

WORKBENCH_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = WORKBENCH_ROOT.parent


class TestRoadmapV2AndVerifier(unittest.TestCase):
    def test_bindings_hash_invariant_across_all_three_repos(self) -> None:
        """All three repos pass SHA-256 spec integrity and keep v1 bindings hash unchanged under v2 overlays."""
        if not (WORKSPACE_ROOT / "t0-ekr" / "roadmap.json").is_file():
            self.skipTest("Sibling track repositories not checked out (standalone CI mode)")
        payload = build_arena_v2_payload(WORKSPACE_ROOT, WORKBENCH_ROOT, fetch_live=False)
        self.assertEqual(len(payload["tracks"]), 3)
        self.assertTrue(payload["v2_summary"]["all_specs_intact"])
        self.assertTrue(payload["v2_summary"]["all_v2_bindings_compatible"])
        for tr in payload["tracks"]:
            self.assertTrue(tr["v2_validation"]["ok"], f"{tr['id']}: {tr['v2_validation']['errors']}")
            self.assertTrue(tr["spec_integrity"]["ok"], f"{tr['id']}: {tr['spec_integrity']}")

    def test_lean_parser_extracts_t0_spec_and_m4_proof(self) -> None:
        if not (WORKSPACE_ROOT / "t0-ekr" / "T0EKR" / "Spec.lean").is_file():
            self.skipTest("Sibling t0-ekr repository not checked out (standalone CI mode)")
        info = scan_repo_lean(WORKSPACE_ROOT / "t0-ekr")
        self.assertTrue(info["present"])
        decls = info["declarations"]
        self.assertIn("T0EKR.M4_BinomialBoundsProp", decls)
        self.assertIn("T0EKR.Proofs.m4_binomial_bounds", decls)
        self.assertIn("Nat.choose_pos", decls["T0EKR.Proofs.m4_binomial_bounds"]["snippet"])
        # Verify M4 proof references T0EKR.M4_BinomialBoundsProp from Spec.lean
        refs = info["references"]
        self.assertTrue(
            any(
                r["from_decl"] == "T0EKR.M4_BinomialBoundsProp"
                and r["to_decl"] == "T0EKR.Proofs.m4_binomial_bounds"
                for r in refs
            )
        )

    def test_recursive_two_level_and_or_closure(self) -> None:
        """Closing Level-2 children closes Level-1 parent, which closes OR-route & top-level milestone."""
        doc = {
            "repo": "Deepmodeling-math/test",
            "lean_toolchain": "leanprover/lean4:v4.34.1",
            "spec_files": ["Test/Spec.lean"],
            "milestones": [
                {
                    "id": "M1",
                    "title": "Top Target",
                    "file": "Test/Proofs/M1.lean",
                    "depends_on": [],
                    "declarations": ["Test.Proofs.m1"],
                    "bindings": [{"target_prop": "Test.M1Prop", "proof_decl": "Test.Proofs.m1"}],
                    "reductions": [
                        {
                            "route_id": "M1-route-A",
                            "decl": "Test.Proofs.M1_reduce_A",
                            "children": ["Test.Proofs.C1", "Test.Proofs.C2"],
                            "child_ids": ["M1.1", "M1.2"],
                            "status": "VERIFIED_REDUCTION",
                        },
                        {
                            "route_id": "M1-route-B",
                            "decl": "Test.Proofs.M1_reduce_B",
                            "children": ["Test.Proofs.D1"],
                            "child_ids": ["M1.B1"],
                            "status": "VERIFIED_REDUCTION",
                        },
                    ],
                    "status": "OPEN",
                }
            ],
            "subgoals": [
                {
                    "id": "M1.1",
                    "parent_id": "M1",
                    "route_id": "M1-route-A",
                    "title": "Sub 1",
                    "target_prop": "Test.Proofs.C1",
                    "proof_decl": "Test.Proofs.c1_proof",
                    "status": "DONE",
                    "weight": 10,
                },
                {
                    "id": "M1.2",
                    "parent_id": "M1",
                    "route_id": "M1-route-A",
                    "title": "Sub 2 (Level 2)",
                    "target_prop": "Test.Proofs.C2",
                    "status": "OPEN",
                    "weight": 10,
                    "reductions": [
                        {
                            "route_id": "M1.2-route-1",
                            "decl": "Test.Proofs.M1_2_reduce",
                            "children": ["Test.Proofs.C2a", "Test.Proofs.C2b"],
                            "child_ids": ["M1.2a", "M1.2b"],
                            "status": "VERIFIED_REDUCTION",
                        }
                    ],
                },
                {
                    "id": "M1.2a",
                    "parent_id": "M1.2",
                    "route_id": "M1.2-route-1",
                    "title": "Leaf 2a",
                    "target_prop": "Test.Proofs.C2a",
                    "proof_decl": "Test.Proofs.c2a_proof",
                    "status": "DONE",
                    "weight": 5,
                },
                {
                    "id": "M1.2b",
                    "parent_id": "M1.2",
                    "route_id": "M1.2-route-1",
                    "title": "Leaf 2b",
                    "target_prop": "Test.Proofs.C2b",
                    "proof_decl": "Test.Proofs.c2b_proof",
                    "status": "OPEN",
                    "weight": 5,
                },
                {
                    "id": "M1.B1",
                    "parent_id": "M1",
                    "route_id": "M1-route-B",
                    "title": "Competing OR Leaf",
                    "target_prop": "Test.Proofs.D1",
                    "status": "OPEN",
                    "weight": 20,
                },
            ],
        }

        # Partially done: M1.1=1.0 (w=10), M1.2=0.5 (w=10) => M1 route A progress = 15/20 = 0.75
        rep1 = validate_roadmap_v2(doc)
        self.assertTrue(rep1["ok"], rep1["errors"])
        self.assertFalse(rep1["closure"]["node_eval"]["M1"]["closed"])
        self.assertAlmostEqual(rep1["closure"]["node_eval"]["M1"]["progress"], 0.75, places=3)

        # Now close M1.2b => M1.2 closes => Route A closes => M1 closes (even while Route B stays OPEN!)
        doc2 = copy.deepcopy(doc)
        doc2["subgoals"][3]["status"] = "DONE"
        rep2 = validate_roadmap_v2(doc2)
        self.assertTrue(rep2["ok"], rep2["errors"])
        self.assertTrue(rep2["closure"]["node_eval"]["M1.2"]["closed"])
        self.assertTrue(rep2["closure"]["node_eval"]["M1"]["closed"])
        self.assertAlmostEqual(rep2["closure"]["node_eval"]["M1"]["progress"], 1.0, places=3)

        # Verify Lean probe contains both Level-1 and Level-2 exact arrow examples
        probe = generate_lean_verification_probe(["Test"], rep2)
        self.assertIn("example : (Test.Proofs.C1) → (Test.Proofs.C2) → (Test.M1Prop) := Test.Proofs.M1_reduce_A", probe)
        self.assertIn("example : (Test.Proofs.C2a) → (Test.Proofs.C2b) → (Test.Proofs.C2) := Test.Proofs.M1_2_reduce", probe)

    def test_redteam_rejects_vacuous_and_cyclic_reductions(self) -> None:
        base = {
            "repo": "Deepmodeling-math/redteam",
            "lean_toolchain": "leanprover/lean4:v4.34.1",
            "spec_files": ["RT/Spec.lean"],
            "milestones": [
                {
                    "id": "M1",
                    "title": "Target",
                    "file": "RT/Proofs/M1.lean",
                    "depends_on": [],
                    "declarations": ["RT.Proofs.m1"],
                    "bindings": [{"target_prop": "RT.TargetProp", "proof_decl": "RT.Proofs.m1"}],
                    "reductions": [],
                    "status": "OPEN",
                }
            ],
            "subgoals": [],
        }

        # 1. Empty children
        d_empty = copy.deepcopy(base)
        d_empty["milestones"][0]["reductions"] = [{"decl": "RT.Proofs.M1_reduce", "children": []}]
        self.assertFalse(validate_roadmap_v2(d_empty)["ok"])

        # 2. False child
        d_false = copy.deepcopy(base)
        d_false["milestones"][0]["reductions"] = [{"decl": "RT.Proofs.M1_reduce", "children": ["False"]}]
        self.assertFalse(validate_roadmap_v2(d_false)["ok"])

        # 3. Self-referential child matching TargetProp
        d_self = copy.deepcopy(base)
        d_self["milestones"][0]["reductions"] = [{"decl": "RT.Proofs.M1_reduce", "children": ["RT.TargetProp"]}]
        self.assertFalse(validate_roadmap_v2(d_self)["ok"])

        # 4. Forbidden token `sorry` in child identifier
        d_sorry = copy.deepcopy(base)
        d_sorry["milestones"][0]["reductions"] = [{"decl": "RT.Proofs.M1_reduce", "children": ["RT.sorry"]}]
        self.assertFalse(validate_roadmap_v2(d_sorry)["ok"])

        # 5. Cyclic 2-level reduction A -> B -> A
        d_cyc = copy.deepcopy(base)
        d_cyc["milestones"][0]["reductions"] = [
            {"route_id": "r1", "decl": "RT.Proofs.M1_reduce", "children": ["RT.Proofs.A"], "child_ids": ["S1"]}
        ]
        d_cyc["subgoals"] = [
            {
                "id": "S1",
                "parent_id": "M1",
                "route_id": "r1",
                "title": "A",
                "target_prop": "RT.Proofs.A",
                "status": "OPEN",
                "reductions": [
                    {"route_id": "r2", "decl": "RT.Proofs.A_reduce", "children": ["RT.Proofs.B"], "child_ids": ["S2"]}
                ],
            },
            {
                "id": "S2",
                "parent_id": "S1",
                "route_id": "r2",
                "title": "B",
                "target_prop": "RT.Proofs.B",
                "status": "OPEN",
                "reductions": [
                    {"route_id": "r3", "decl": "RT.Proofs.B_reduce", "children": ["RT.Proofs.A"], "child_ids": ["S1"]}
                ],
            },
        ]
        rep_cyc = validate_roadmap_v2(d_cyc)
        self.assertFalse(rep_cyc["ok"])
        self.assertTrue(any("cycle" in e.lower() for e in rep_cyc["errors"]))

    def test_static_bundle_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist"
            export_static_bundle(out, fetch_live=False)
            self.assertTrue((out / "index.html").is_file())
            self.assertTrue((out / "styles.css").is_file())
            self.assertTrue((out / "app.js").is_file())
            data = json.loads((out / "data" / "arena-v2.json").read_text(encoding="utf-8"))
            self.assertEqual(data["schema_version"], "math-arena-v2")
            if (WORKSPACE_ROOT / "t0-ekr" / "roadmap.json").is_file():
                self.assertEqual(len(data["tracks"]), 3)


if __name__ == "__main__":
    unittest.main()
