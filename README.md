# Formal Math Collaboration Arena v2 — Mesh Hub, Obstruction Mining & Playground Client Kit

End-to-end collaborative formalization platform for `Deepmodeling-math` (`t0-ekr`, `t1-goldbach`, `t2-crypto`), **Bohrium Playground** (70–80 concurrent students), and `math.verifytask.cn`.

> **Frozen Spec Guarantee**: Zero edits to `Spec.lean`, `Suggested.lean`, or `scripts/spec_checksums.json`. All Roadmap v2 & Mesh extensions preserve `verify_pr.py`'s `canonical_roadmap_bindings_hash`.

## Key Capabilities
1. **Phase 0 Automated Obstruction Mining (`tools/obstruction_miner.py`)**: Synthesizes executable counterexamples & traps — e.g., the exact 10-set `(6,3,2)` hemi-icosahedron intersecting family (`OBS-T0-01`), Star averaging barrier (`OBS-T0-02`), Hilton–Milner non-trivial family (`OBS-T0-03`), T1 parity/cutoff traps (`OBS-T1-01..02`), and T2 tight equality & `l1^2=m^2` traps (`OBS-T2-01..03`).
2. **Dual-Layer Admission & 4-Gate Early Stopping (`tools/admission_gate.py`)**: Dual-reverse executable tests (Over-strong + Barrier Sensitivity) auto-reject naive routes at 0 compute cost; Gate 4 auto-prunes branches after 2 zero-gain lease windows and awards Kill Bounties for Negative Certificates.
3. **70–80 Student SQLite WAL Mesh Hub (`tools/hub_store.py`, `tools/scoring_engine.py`)**: 141 conflict-free L1–L4 concurrent slots, ProofMesh capability-aware & MAP-Elites anti-crowding dispatcher, live Shared Verified Lemma Pool (`.tar.gz`), and 4-pillar Royalty Leaderboard (First-Verify + 30% Decomp + Peer Citation Royalty + Kill/Compact Bonus).
4. **Bohrium Playground Client Kit (`client-kit/`)**: Single-file zero-dependency `arena_client.py`, universal `PLAYGROUND_SKILL.md`, fixed T0 `用智能体打开` prompt (`t0_open_in_agent_prompt.md`), and 5-minute `STUDENT_QUICKSTART.md`.
5. **5-Tab Interactive Console (`dashboard/`)**: Blueprint DAG (with Crux, active leases & refuted branches), MAP-Elites Hypothesis Coverage & Obstruction Map, 70–80 Student Shared Pool & Lease Radar, 80-Agent A/B Stress Test & 5-Mode Lab, and Dual Leaderboards + CI Audit.

## Quick Start

```bash
cd arena-workbench

# 1. Run all 13 unit, red-team, HTTP client & 80-agent stress tests
python3 -m unittest discover -s tests -v

# 2. Mine & verify Phase 0 Obstruction Maps across T0/T1/T2
python3 -m tools.obstruction_miner --track all --write

# 3. Run 80-student concurrent A/B stress test (and optionally seed local Hub DB)
python3 -m tools.simulate_80_agents --write-report --seed-hub

# 4. Launch 5-Tab Dashboard + Concurrent Mesh Hub API (http://127.0.0.1:8787)
python3 -m tools.serve_dashboard --port 8787

# 5. Export standalone static snapshot bundle
python3 -m tools.serve_dashboard --export dist/
```
