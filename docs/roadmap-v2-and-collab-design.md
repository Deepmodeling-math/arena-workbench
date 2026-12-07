# Formal Math Collaboration Arena — Roadmap v2, Multi-Agent Collaboration & Visualization Architecture

> **Scope**: Unified engineering design for `Deepmodeling-math` (`t0-ekr`, `t1-goldbach`, `t2-crypto`) and `math.verifytask.cn`.
> **Hard Constraint**: Zero modification to frozen `Spec.lean`, `Suggested.lean`, or `scripts/spec_checksums.json` (`canonical_roadmap_bindings_hash` stays 100% invariant).

---

## 1. Problem Audit & Design Principles

Auditing all three repositories and the live `math.verifytask.cn` dashboard reveals four structural bottlenecks:

1. **Flat 1-Layer Milestone DAG & Granularity Skew**
   - `t0-ekr`: `M4` is a 10-line binomial monotonicity proof, while `M3` absorbs the entire Huang–Zhang Johnson-scheme eigenspace decomposition, weighted pseudo-adjacency operator, eigenvalue ratio inequality, and Lemma 3.3 minimum-degree estimate (`M3 → M5` is merely `by_contra`). Meanwhile `M2` is marked `depends_on: ["M1"]` even though classic EKR can be proved in parallel.
   - `t1-goldbach`: `M1–M3` are elementary warmup/verification tasks, followed immediately by `M4` (full Chen's Theorem 1+2) and `M5` (Strong Goldbach Conjecture) with no intermediate conditional-reduction layer.
   - `t2-crypto`: `M1–M5` cover foundational lattice/SIS/LWE properties (`M4` is disconnected from `M5`); research-depth cryptographic reductions belong in a Stage 2 Spec Review proposal.
2. **Single-Level Reduction Verification (`verify_pr.py` v1)**
   - Current `verify_pr.py` checks `example : C1 → ... → Target := Mx_reduce` only on top-level milestones `M1..M5`.
   - It does **not** yet support:
     - **Competing OR-routes** (`Route A` vs `Route B`, where closing *any one* route closes the parent);
     - **Recursive multi-level reductions** (decomposing a child subgoal `C1` into `C1_1 → C1_2 → C1`);
     - **Direct proof acceptance of individual subgoals** (`example : C1 := proof_c1`) and automatic upward closure checks.
3. **Human-Text-Only Multi-Agent Coordination**
   - `t0-ekr/docs/agent-collaboration.md` establishes strong protocols (15-min soft lease, independent branches, Explorer/Formalizer/Critic separation, obstacle handoff), but they are not yet encoded in machine-readable JSON schemas or tracked via proof-term dependency provenance.
4. **Card-Grid Visualization vs True Blueprint AND-OR Graph**
   - `math.verifytask.cn/static/app.js?v=2` currently renders milestones as a flat CSS card grid without DAG edges, without rendering `reductions` trees, without showing active leases/obstacles, and without cross-agent provenance or collaboration experiment metrics.

---

## 2. Roadmap v2 Data Model (100% v1 Backward-Compatible)

Why Roadmap v2 does **not** break `spec_checksums.json`:
`scripts/verify_pr.py::canonical_roadmap_bindings_hash` hashes ONLY:
- `repo`, `lean_toolchain`, `spec_files`
- For each milestone: `{id, file, declarations, bindings}`

Therefore, adding:
- top-level `schema_version`, `spec_version`, `subgoals`, `provenance`, `stage_proposals`
- milestone-level `difficulty`, `weight`, `paper_ref`, `soft_depends_on`, `axioms`, `active_claims`, `handoffs`
- route-level `route_id`, `label`, `child_ids`, `status`, `author`, `pr_number`, `notes` inside `reductions[]`

preserves the exact `roadmap_bindings_sha256` hash!

### AND-OR Semantics

```text
Parent Node T (OR over routes)
├── Direct Proof:  theorem proof_T : T               (closes T immediately)
├── Route A (AND): theorem T_reduce_A : C1 → C2 → T  (closes T iff C1 AND C2 are closed)
│   ├── C1 (can be proved directly OR reduced further via C1_reduce : C1a → C1b → C1)
│   └── C2 (independently claimable & verifiable)
└── Route B (AND): theorem T_reduce_B : D1 → D2 → T  (competing alternative route)
```

Recursive closure rule computed by `tools/arena_v2.py`:
- A node `u` is **CLOSED (`DONE`)** iff:
  1. `u` has a direct verified 0-sorry proof (`status == "DONE"`), **OR**
  2. There exists at least one verified `ReductionRoute` `r` of `u` such that every child `c ∈ r.children` is recursively **CLOSED** (and `u`'s assembly theorem composes `r.decl` with child proofs).
- Weighted partial progress of an open reduced node `u` equals the **maximum** route completion fraction across its active OR routes:
  $$\text{progress}(u) = \max_{r \in \text{routes}(u)} \frac{\sum_{c \in r.\text{children}} w(c)\,\text{progress}(c)}{\sum_{c \in r.\text{children}} w(c)}$$

---

## 3. Recursive AND-OR Verification (`tools/verify_reduction_tree.py`)

Extends v1 `verify_pr.py` with five additional guarantees:
1. **Multi-level subgoal registry**: Every `subgoals[]` entry binds a `target_prop` to an optional `proof_decl` and optional nested `reductions[]`.
2. **DAG acyclicity check**: Rejects cyclic reductions (`A → ... → B → ... → A`) across arbitrary depth.
3. **Per-child anti-vacuity & pairwise consistency** (inherited from v1 and applied recursively at every level): rejects `Target` aliases, `False`, `True`, trivial wrappers, and mutually contradictory sibling pairs.
4. **Independent subgoal proof verification**: Generates `example : <SubgoalTargetProp> := <SubgoalProofDecl>` and checks `#print axioms` ⊆ `{propext, Classical.choice, Quot.sound}`.
5. **Proof-term provenance extraction**: Identifies which verified upstream declarations are actually referenced inside each downstream proof, powering genuine credit attribution (preventing dead-lemma farming).

---

## 4. Multi-Agent Collaboration Protocols & 5-Mode Exploration Framework

### 4.1 Machine-Readable Collaboration Primitives (`tools/collab_cli.py`)
- **Claim Lease (`active_claims`)**: 15-minute soft lease recording `{agent, agent_type, role, branch, base_commit, claimed_at, lease_expires_at}` with heartbeat renewal on verifiable progress.
- **Handoff & Obstacle Packet (`schemas/handoff-packet.schema.json`)**: Structured artifact capturing `base_commit`, `branch`, `repro_command`, already-compiling 0-sorry `verified_helpers`, `minimal_blocker` (Lean error + goal state), `tried_routes` (including dead ends), and finite `certificates` / counterexamples.
- **Cross-Agent Provenance**: Measures whether Agent B's accepted proof term actually cites Agent A's verified upstream theorem or helper.

### 4.2 Controlled Benchmark on T0 (`overlays/experiments-t0.json`)
Under identical frozen spec (`t0-ekr`), identical model budget, and identical wall-clock / token cap, compare five collaboration topologies:

| Mode | Topology | Mechanism | Key Hypothesis Tested |
| :--- | :--- | :--- | :--- |
| **Mode A** | Single Agent Serial | 1 agent owns M1→M2→M3→M5 sequentially | Baseline TTFA & total throughput |
| **Mode B** | Independent Parallel (Best-of-N) | $N$ isolated agents work on separate branches with no sharing | Measures variance reduction vs duplicated token waste |
| **Mode C** | Tree Decomposition + Market Claim | Architect emits verified `Mx_reduce` AND-OR tree; Workers claim unlocked leaves concurrently; Integrator composes | Tests whether formal interfaces unlock sub-linear wall-clock speedup |
| **Mode D** | Role-Specialized Relay | Explorer (constructions/counterexamples/proof sketches) ↔ Formalizer (Lean 4) ↔ Critic (boundary regression & axiom audit) | Tests heterogeneous capability complementarity (e.g., Antigravity + Codex) |
| **Mode E** | Shared Lemma Blackboard + Obstacle Handoff | Agents publish 0-sorry micro-lemmas & structured Obstacle Packets; peers dynamically pick up blockers | Tests handoff continuation rate & cross-agent lemma reuse |

Primary evaluation metrics:
- **Weighted Milestone Score** (sum of verified node weights)
- **TTFA** (Time to First Accepted 0-sorry artifact)
- **Handoff Continuation Rate** (% of handoff packets that yield a verified downstream commit without restarting from scratch)
- **Cross-Agent Citation Rate** (% of upstream lemmas referenced in final accepted proof terms)
- **Token Efficiency** (weighted score per 1M tokens) & **Conflict / Rework Rate**

---

## 5. Visualization Dashboard Integration (`dashboard/`)

The standalone dashboard (`dashboard/index.html`, `styles.css`, `app.js`) is designed to:
1. Run locally via `python3 tools/serve_dashboard.py` (proxying live `https://math.verifytask.cn/api/arena` + inspecting local `t0-ekr` / `t1-goldbach` / `t2-crypto` repositories + applying v2 overlays).
2. Drop directly into `math.verifytask.cn`'s `/static/` frontend (when `/api/arena-v2` is unavailable, it gracefully falls back to `/api/arena` and still renders the interactive SVG Blueprint DAG, Spec inspector, and all tables!).
3. Export a self-contained static snapshot (`python3 tools/serve_dashboard.py --export dist/`) suitable for GitHub Pages or demo sharing.
