#!/usr/bin/env python3
"""
Lean 4 source parser & proof-term reference provenance extractor.

Extracts:
  - Public declarations (def/theorem/lemma/abbrev) with qualified names, docstrings,
    exact source snippets, line ranges, and token counts.
  - Static cross-declaration reference edges from Proofs/**/*.lean to Spec.lean and
    other Proofs/*.lean declarations (enabling dependency provenance & reuse audits).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path


TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_']*|\d+|[^\sA-Za-z0-9_']")
NS_OPEN_RE = re.compile(r"^\s*namespace\s+([A-Za-z_][A-Za-z0-9_.]*)\s*$")
SEC_OPEN_RE = re.compile(r"^\s*section(?:\s+([A-Za-z_][A-Za-z0-9_.]*))?\s*$")
SCOPE_END_RE = re.compile(r"^\s*end(?:\s+([A-Za-z_][A-Za-z0-9_.]*))?\s*$")
IMPORT_RE = re.compile(r"^\s*import\s+([A-Za-z_][A-Za-z0-9_.]*)\s*$")
DECL_RE = re.compile(
    r"^\s*(?:@\[[^\]]*\]\s*)*"
    r"((?:(?:private|protected|noncomputable|unsafe|partial)\s+)*)"
    r"(theorem|lemma|def|abbrev)\s+([A-Za-z_][A-Za-z0-9_'.]*)\b"
)


@dataclass
class LeanDecl:
    fqn: str
    short_name: str
    kind: str
    file: str
    start_line: int
    end_line: int
    line_count: int
    token_count: int
    docstring: str
    snippet: str
    is_private: bool

    def to_dict(self) -> dict:
        return asdict(self)


def strip_lean_comments_and_strings(src: str) -> str:
    """Strip Lean 4 line comments (--), nested block comments (/- -/), and string literals."""
    out: list[str] = []
    i = 0
    n = len(src)
    block_depth = 0
    in_string = False

    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.append("  ")
                i += 2
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                out.append("  ")
                i += 2
            elif ch == '"':
                in_string = False
                out.append(" ")
                i += 1
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
            continue

        if ch == "-" and nxt == "-":
            while i < n and src[i] != "\n":
                out.append(" ")
                i += 1
            continue

        if ch == "/" and nxt == "-":
            block_depth = 1
            out.append("  ")
            i += 2
            continue

        if ch == '"':
            in_string = True
            out.append(" ")
            i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def _find_preceding_docstring(raw_lines: list[str], decl_idx: int) -> tuple[int, str]:
    """Walk upward from decl_idx (0-based) to capture an immediately preceding `/-- ... -/` doc block."""
    j = decl_idx - 1
    while j >= 0 and raw_lines[j].strip() == "":
        j -= 1
    if j < 0:
        return decl_idx, ""
    if raw_lines[j].strip().endswith("-/"):
        end_j = j
        while j >= 0:
            if "/--" in raw_lines[j]:
                doc = "\n".join(raw_lines[j : end_j + 1]).strip()
                return j, doc
            if "/-" in raw_lines[j] and "/--" not in raw_lines[j]:
                break
            j -= 1
    return decl_idx, ""


def parse_lean_file(path: Path, repo_root: Path) -> tuple[list[str], list[LeanDecl]]:
    """Parse imports and declarations with exact source slices from a Lean 4 file."""
    raw = path.read_text(encoding="utf-8")
    cleaned = strip_lean_comments_and_strings(raw)
    raw_lines = raw.splitlines()
    clean_lines = cleaned.splitlines()
    rel = path.relative_to(repo_root).as_posix()

    imports: list[str] = []
    scope_stack: list[tuple[str, str | None]] = []
    starts: list[tuple[int, int, str, str, str, str, bool]] = []
    # (doc_start_idx, decl_idx, fqn, short_name, kind, docstring, is_private)

    for idx, line in enumerate(clean_lines):
        m_imp = IMPORT_RE.match(line)
        if m_imp:
            imports.append(m_imp.group(1))
            continue

        m_ns = NS_OPEN_RE.match(line)
        if m_ns:
            scope_stack.append(("ns", m_ns.group(1)))
            continue

        m_sec = SEC_OPEN_RE.match(line)
        if m_sec:
            scope_stack.append(("sec", m_sec.group(1)))
            continue

        m_end = SCOPE_END_RE.match(line)
        if m_end:
            target = m_end.group(1)
            if target is None:
                if scope_stack:
                    scope_stack.pop()
            elif scope_stack:
                kind, name = scope_stack[-1]
                if name == target:
                    scope_stack.pop()
                elif kind == "ns" and name and name.endswith("." + target):
                    scope_stack[-1] = ("ns", name[: -(len(target) + 1)])
                else:
                    for k in range(len(scope_stack) - 1, -1, -1):
                        if scope_stack[k][1] == target:
                            del scope_stack[k:]
                            break
                    else:
                        scope_stack.pop()
            continue

        m_decl = DECL_RE.match(line)
        if m_decl:
            mods = m_decl.group(1) or ""
            kind = m_decl.group(2)
            name = m_decl.group(3)
            is_priv = bool(re.search(r"\bprivate\b", mods))
            ns_parts = [s_name for s_kind, s_name in scope_stack if s_kind == "ns" and s_name]
            prefix = ".".join(ns_parts)
            fqn = f"{prefix}.{name}" if prefix else name
            doc_start, doc_text = _find_preceding_docstring(raw_lines, idx)
            starts.append((doc_start, idx, fqn, name, kind, doc_text, is_priv))

    decls: list[LeanDecl] = []
    for i, (doc_start, decl_idx, fqn, name, kind, doc_text, is_priv) in enumerate(starts):
        next_boundary = starts[i + 1][0] if i + 1 < len(starts) else len(raw_lines)
        # Trim trailing `end ...` lines or blank lines at boundary
        end_idx = next_boundary - 1
        while end_idx > decl_idx and (
            raw_lines[end_idx].strip() == "" or SCOPE_END_RE.match(clean_lines[end_idx])
        ):
            end_idx -= 1

        snippet = "\n".join(raw_lines[doc_start : end_idx + 1]).strip()
        clean_body = "\n".join(clean_lines[decl_idx : end_idx + 1])
        tokens = TOKEN_RE.findall(clean_body)
        decls.append(
            LeanDecl(
                fqn=fqn,
                short_name=name,
                kind=kind,
                file=rel,
                start_line=doc_start + 1,
                end_line=end_idx + 1,
                line_count=(end_idx - decl_idx + 1),
                token_count=len(tokens),
                docstring=doc_text,
                snippet=snippet,
                is_private=is_priv,
            )
        )

    return imports, decls


def scan_repo_lean(repo_root: Path) -> dict:
    """
    Scan Spec.lean, Suggested.lean, and Proofs/**/*.lean in a Deepmodeling-math repo.
    Returns declarations indexed by FQN, imports per file, and static proof-term reference edges.
    """
    if not repo_root.is_dir():
        return {"present": False, "declarations": {}, "imports": {}, "references": []}

    lean_files: list[Path] = []
    for p in sorted(repo_root.rglob("*.lean")):
        parts = p.relative_to(repo_root).parts
        if parts and parts[0] in {".lake", ".git"}:
            continue
        lean_files.append(p)

    declarations: dict[str, dict] = {}
    short_to_fqns: dict[str, list[str]] = {}
    imports_by_file: dict[str, list[str]] = {}

    for lf in lean_files:
        rel = lf.relative_to(repo_root).as_posix()
        imps, decls = parse_lean_file(lf, repo_root)
        imports_by_file[rel] = imps
        for d in decls:
            if d.is_private:
                continue
            declarations[d.fqn] = d.to_dict()
            short_to_fqns.setdefault(d.short_name, []).append(d.fqn)

    # Extract declaration-to-declaration references within Proofs/ files
    references: list[dict] = []
    proof_decls = [d for d in declarations.values() if "/Proofs/" in d["file"]]
    for d in proof_decls:
        cleaned = strip_lean_comments_and_strings(d["snippet"])
        # Remove the declaration's own header name before scanning references
        body_tokens = set(re.findall(r"[A-Za-z_][A-Za-z0-9_'.]*", cleaned))
        referenced_fqns: set[str] = set()

        for cand_fqn, cand in declarations.items():
            if cand_fqn == d["fqn"]:
                continue
            if cand["file"].endswith("Suggested.lean"):
                continue
            if cand_fqn in body_tokens or cand["short_name"] in body_tokens:
                # Verify word boundary match
                pat = rf"(?<![A-Za-z0-9_'.])(?:{re.escape(cand_fqn)}|{re.escape(cand['short_name'])})(?![A-Za-z0-9_'.])"
                # Ignore the first match if it equals our own short_name
                if cand["short_name"] == d["short_name"]:
                    if cand_fqn not in body_tokens:
                        continue
                if re.search(pat, cleaned):
                    referenced_fqns.add(cand_fqn)

        for ref_fqn in sorted(referenced_fqns):
            ref_decl = declarations[ref_fqn]
            references.append(
                {
                    "from_decl": ref_fqn,
                    "from_file": ref_decl["file"],
                    "from_kind": ref_decl["kind"],
                    "to_decl": d["fqn"],
                    "to_file": d["file"],
                    "to_kind": d["kind"],
                    "cross_file": ref_decl["file"] != d["file"],
                    "is_proof_reuse": "/Proofs/" in ref_decl["file"],
                }
            )

    return {
        "present": True,
        "files": [lf.relative_to(repo_root).as_posix() for lf in lean_files],
        "declarations": declarations,
        "imports": imports_by_file,
        "references": references,
    }
