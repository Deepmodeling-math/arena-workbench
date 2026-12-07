# Infra PR Proposal: Upgrading `scripts/verify_pr.py` to Roadmap v2 Recursive AND-OR & Zero-Conflict Submissions

> **Status**: Ready to apply as a Maintainer Spec/Infra PR on `t0-ekr`, `t1-goldbach`, and `t2-crypto` once approved. Does **NOT** modify `Spec.lean` or `Suggested.lean`.

## Why This Upgrade Is Needed for 70–80 Concurrent Students
1. **Zero Merge Conflicts**: Currently, proof PRs that register reductions or update milestone status must edit the single shared `roadmap.json`, causing guaranteed merge conflicts whenever $\ge 2$ students submit concurrently.
2. **Independent Subgoal Verification**: Currently, `verify_pr.py` checks `example : C1 → C2 → Target := Mx_reduce` on top-level `M1..M5`, but does not independently verify a peer's proof of `C1` or recursively validate a Level-2 reduction `C2_reduce : C2a → C2b → C2`.
3. **Doc Consistency**: Legacy comments in `Suggested.lean` / `README.md` instruct contributors to edit `<Pkg>.lean`, even though `verify_pr.py` rightly locks `<Pkg>.lean` in `PROTECTED_EXACT_FILES`.

## Proposed Changes (3 Clean Edits)
1. **Drop-in Recursive Validator (`tools/verify_reduction_tree.py`)**:
   - Port `validate_roadmap_v2()`, `detect_cycles()`, and `generate_lean_verification_probe()` into `scripts/verify_pr.py`.
   - Allow `subgoals[]` entries in `roadmap.json` to be verified via `example : (<SubTarget>) := <SubProofDecl>` and `#print axioms` whitelist.
2. **Append-Only Registration Directory (`registrations/<pr_or_agent>.json`)**:
   - Instead of proof PRs editing `roadmap.json`, contributors place a tiny append-only JSON card under `registrations/` (or submit via Arena Mesh Hub / Playground).
   - A post-merge GitHub Action automatically merges `registrations/*.json` into `roadmap.json`, refreshes `<Pkg>.lean` imports, and regenerates `scripts/spec_checksums.json`.
3. **Clean Up Legacy Comments**:
   - Update `Suggested.lean` and `README.md` comments to state clearly: *add files only under `<Pkg>/Proofs/<Milestone>/<agent>_<node>.lean`; never edit `<Pkg>.lean` or `Spec.lean`*.
