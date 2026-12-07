#!/usr/bin/env python3
"""Comprehensive tests for Phase 1-5: Obstruction Miner, Admission/Kill Gates, SQLite Mesh Hub, Scoring, Client Kit & 80-Agent Stress Test."""

from __future__ import annotations

import io
import json
import tarfile
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

from tools.admission_gate import evaluate_branch_admission, evaluate_kill_gate
from tools.hub_store import ArenaHubStore
from tools.obstruction_miner import find_t0_counterexample_6_3_2, mine_all_obstructions
from tools.scoring_engine import compute_royalty_leaderboard
from tools.serve_dashboard import ArenaHandler
from tools.simulate_80_agents import run_arena_mesh_80_agents, run_uncoordinated_baseline, _make_80_students

WORKBENCH_ROOT = Path(__file__).resolve().parent.parent


class TestObstructionAndAdmission(unittest.TestCase):
    def test_t0_hemi_icosahedron_counterexample_exact(self) -> None:
        ce = find_t0_counterexample_6_3_2()
        self.assertTrue(ce["verified"])
        self.assertEqual(ce["family_size"], 10)
        self.assertEqual(ce["min_d_degree"], 2)
        self.assertGreater(ce["min_d_degree"], ce["star_threshold"])

    def test_all_three_tracks_obstruction_maps_verified(self) -> None:
        maps = mine_all_obstructions()
        self.assertEqual(set(maps.keys()), {"t0-ekr", "t1-goldbach", "t2-crypto"})
        for tid, omap in maps.items():
            self.assertGreaterEqual(len(omap["obstructions"]), 2, tid)
            for obs in omap["obstructions"]:
                self.assertTrue(obs["executable_witness"]["verified"], f"{tid}:{obs['obs_id']}")

    def test_admission_gate_rejects_naive_and_admits_valid(self) -> None:
        maps = mine_all_obstructions()
        # Reject T0 naive averaging + non-sharp
        bad_t0 = {
            "proposal_id": "bad-t0", "track_id": "t0-ekr", "parent_node_id": "M3", "route_id": "bad",
            "proposer": "stu1", "paradigm_axis": {"x": "Combinatorial/Averaging", "y": "Direct/Naive"},
            "target_obstructions": ["OBS-T0-02"], "bypass_mechanism": "Average M1 and M2 directly",
            "crux_claim": "avg degree <= star threshold", "uses_sharp_hypothesis": False,
            "claimed_invariants": [{"kind": "avg_degree_le_star_threshold"}],
            "subgoals": [{"id": "s1", "target_prop": "P", "title": "P", "is_crux": True}],
        }
        r_bad = evaluate_branch_admission(bad_t0, maps["t0-ekr"])
        self.assertEqual(r_bad["verdict"], "REJECT")
        self.assertGreaterEqual(len(r_bad["blockers"]), 3)

        # Reject T2 naive M2 chaining on M5
        bad_t2 = {
            "proposal_id": "bad-t2", "track_id": "t2-crypto", "parent_node_id": "M5", "route_id": "bad-chain",
            "proposer": "stu2", "paradigm_axis": {"x": "Algebraic-Subgroup", "y": "Stage1-Foundations"},
            "target_obstructions": ["OBS-T2-02"], "bypass_mechanism": "Chain M3 into M2 l1 squared bound",
            "crux_claim": "l1 squared gives l2^2 <= m", "uses_sharp_hypothesis": True,
            "claimed_invariants": [{"kind": "chain_l1_sq_for_l2_le_m"}],
            "subgoals": [{"id": "s1", "target_prop": "P", "title": "P", "is_crux": True}],
        }
        self.assertEqual(evaluate_branch_admission(bad_t2, maps["t2-crypto"])["verdict"], "REJECT")

        # Admit valid T0 spectral route
        good_t0 = {
            "proposal_id": "good-t0", "track_id": "t0-ekr", "parent_node_id": "M3", "route_id": "spectral",
            "proposer": "stu3", "paradigm_axis": {"x": "Spectral/Johnson", "y": "Projection-Cancellation"},
            "target_obstructions": ["OBS-T0-01", "OBS-T0-02", "OBS-T0-03"],
            "bypass_mechanism": "Weighted pseudo-adjacency operator annihilating V_1 using n >= 2k+2d-3",
            "crux_claim": "Quadratic form separates (7,3,2) from (6,3,2)", "uses_sharp_hypothesis": True,
            "claimed_invariants": [{"kind": "weighted_spectral_separation"}],
            "subgoals": [{"id": "M3.2", "target_prop": "Q", "title": "Q", "is_crux": True}],
        }
        self.assertEqual(evaluate_branch_admission(good_t0, maps["t0-ekr"])["verdict"], "ADMIT")

    def test_kill_gate_early_stop_and_bounty(self) -> None:
        g_warn = evaluate_kill_gate("r1", 1, 0.0, False, False, 50.0)
        self.assertEqual(g_warn["decision"], "WARN_CRUX_REQUIRED")
        g_kill = evaluate_kill_gate("r1", 2, 0.0, False, False, 100.0)
        self.assertEqual(g_kill["decision"], "GRACEFUL_KILL")
        g_bounty = evaluate_kill_gate("r1", 0, 0.0, False, True, 40.0)
        self.assertEqual(g_bounty["decision"], "REFUTED_WITH_BOUNTY")
        self.assertGreaterEqual(g_bounty["kill_bounty_points"], 15)


class TestMeshHubAnd80AgentStress(unittest.TestCase):
    def test_royalty_scoring_forbids_self_citation_and_rewards_peers(self) -> None:
        lemmas = [
            {"track_id": "t0-ekr", "node_id": "M4", "decl": "D_M4", "author": "alice", "weight": 10, "is_first_verify": True, "citations": ["D_M4"]},
            {"track_id": "t0-ekr", "node_id": "M3.2b", "decl": "D_M32b", "author": "bob", "weight": 8, "is_first_verify": True, "citations": ["D_M4"]},
            {"track_id": "t0-ekr", "node_id": "M3.3", "decl": "D_M33", "author": "carol", "weight": 12, "is_first_verify": True, "citations": ["D_M4"]},
        ]
        handoffs = [{"track_id": "t0-ekr", "node_id": "M3", "from_agent": "dave", "packet_type": "NEGATIVE_CERTIFICATE", "kill_bounty": 40}]
        lb = {r["actor"]: r for r in compute_royalty_leaderboard(lemmas, [], handoffs)}
        # Alice cited by Bob & Carol (2 peers * 15 = 30), NOT by herself
        self.assertEqual(lb["alice"]["citations_received"], 2)
        self.assertEqual(lb["alice"]["citation_royalty_pts"], 30)
        self.assertEqual(lb["dave"]["kill_and_quality_pts"], 40)

    def test_shared_pool_tarball_valid(self) -> None:
        hub = ArenaHubStore(":memory:", WORKBENCH_ROOT)
        tar_bytes = hub.export_shared_tarball("t0-ekr")
        with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tar:
            names = set(tar.getnames())
            self.assertIn("lemma_index.json", names)
            self.assertIn("obstruction_map.json", names)
            self.assertIn("T0EKR/Proofs/Shared/Index.lean", names)
        hub.close()

    def test_80_agent_concurrent_stress_and_ab_dominance(self) -> None:
        baseline = run_uncoordinated_baseline(_make_80_students())
        mesh, snap = run_arena_mesh_80_agents(":memory:")
        self.assertEqual(mesh["assigned_agents"], 80)
        self.assertEqual(mesh["dispatch_errors"], 0)
        self.assertEqual(mesh["file_or_node_collisions"], 0)
        self.assertGreater(mesh["unique_nodes_touched"], baseline["unique_nodes_touched"] * 3)
        self.assertGreater(mesh["hypothesis_cells_covered"], baseline["hypothesis_cells_covered"])
        self.assertLess(mesh["wasted_token_ratio"], baseline["wasted_token_ratio"])
        self.assertGreater(mesh["cross_student_citations"], 10)
        self.assertEqual(mesh["gate_rejections_zero_cost"], 4)
        self.assertGreater(mesh["early_stopped_branches"], 0)
        self.assertGreater(len(snap["royalty_leaderboard"]), 10)

    def test_playground_client_http_roundtrip(self) -> None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("arena_client", WORKBENCH_ROOT / "client-kit" / "arena_client.py")
        client = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(client)

        hub = ArenaHubStore(":memory:", WORKBENCH_ROOT)

        class TestHandler(ArenaHandler):
            fetch_live = False
            hub_store = hub

        server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        port = server.server_address[1]
        th = threading.Thread(target=server.serve_forever, daemon=True)
        th.start()
        base = f"http://127.0.0.1:{port}"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                # 1. sync shared pool
                out_dir = Path(tmp) / "shared"
                rc = client.cmd_sync(SimpleNamespace(track="t0-ekr", out=str(out_dir), hub=base))
                self.assertEqual(rc, 0)
                self.assertTrue((out_dir / "obstruction_map.json").is_file())
                # 2. next + claim
                rc2 = client.cmd_next(SimpleNamespace(track="t0-ekr", tier="L2", agent="test-cli-stu", claim=True, hub=base))
                self.assertEqual(rc2, 0)
                # 3. submit --skip-playground
                pf = Path(tmp) / "Solution.lean"
                pf.write_text("import T0EKR.Spec\ntheorem test_ok : True := trivial\n", encoding="utf-8")
                rc3 = client.cmd_submit(SimpleNamespace(
                    track="t0-ekr", node="M1", decl="T0EKR.Proofs.test_ok", proof=str(pf),
                    outputs_dir=tmp, trace=None, challenge_id=None, module="M1_Test",
                    type_sig="True", cites="T0EKR.Proofs.m4_binomial_bounds", compact=False,
                    skip_playground=True, agent="test-cli-stu", hub=base,
                ))
                self.assertEqual(rc3, 0)
                # Verify Osgood001 received citation royalty!
                snap = hub.get_snapshot()
                by_actor = {r["actor"]: r for r in snap["royalty_leaderboard"]}
                self.assertEqual(by_actor["Osgood001"]["citations_received"], 1)
                self.assertEqual(by_actor["Osgood001"]["citation_royalty_pts"], 15)
        finally:
            server.shutdown()
            server.server_close()
            hub.close()


if __name__ == "__main__":
    unittest.main()
