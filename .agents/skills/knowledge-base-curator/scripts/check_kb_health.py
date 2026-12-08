#!/usr/bin/env python3
"""Validate the three-layer human-agent knowledge base structure, budgets, and links."""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_ROUTER_LINES = 100
MAX_RULE_BYTES = 24_000

FENCED_BLOCK_RE = re.compile(r"(`{3,}|~{3,}).*?\1", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
EAGER_INCLUDE_RE = re.compile(r"@\[[^\]]+\]\([^)]+\)")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def strip_code(markdown: str) -> str:
    without_fences = FENCED_BLOCK_RE.sub("", markdown)
    return INLINE_CODE_RE.sub("", without_fences)


def check_router(repo_root: Path) -> list[str]:
    errors: list[str] = []
    agents_md = repo_root / "AGENTS.md"
    gemini_md = repo_root / "GEMINI.md"

    if not agents_md.is_file():
        errors.append("Missing root AGENTS.md router file.")
        return errors

    if not gemini_md.is_symlink():
        errors.append("GEMINI.md must be a relative symlink pointing to AGENTS.md.")
    elif gemini_md.resolve() != agents_md.resolve():
        errors.append(
            f"GEMINI.md resolves to {gemini_md.resolve()}, expected {agents_md.resolve()}."
        )

    raw_bytes = agents_md.read_bytes()
    content = raw_bytes.decode("utf-8")
    line_count = len(content.splitlines())

    if line_count >= MAX_ROUTER_LINES:
        errors.append(
            f"AGENTS.md has {line_count} lines (must stay under {MAX_ROUTER_LINES} lines)."
        )
    if len(raw_bytes) >= MAX_RULE_BYTES:
        errors.append(
            f"AGENTS.md is {len(raw_bytes)} bytes (must stay under {MAX_RULE_BYTES} bytes)."
        )

    cleaned = strip_code(content)
    if EAGER_INCLUDE_RE.search(cleaned):
        errors.append(
            "AGENTS.md contains eager @[label](path) include syntax; use plain [label](path) links."
        )

    return errors


def check_skills(repo_root: Path) -> list[str]:
    errors: list[str] = []
    skills_dir = repo_root / ".agents" / "skills"
    if not skills_dir.is_dir():
        errors.append("Missing .agents/skills directory.")
        return errors

    for entry in sorted(skills_dir.iterdir()):
        # Skip package-managed symlinks (e.g., fastapi/sqlmodel pointing into .venv)
        if entry.is_symlink() or not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(
                f"Hand-authored skill directory {entry.name} is missing SKILL.md."
            )
            continue

        text = skill_md.read_text(encoding="utf-8")
        match = FRONTMATTER_RE.match(text)
        if not match:
            errors.append(
                f"{skill_md.relative_to(repo_root)} is missing YAML frontmatter."
            )
            continue

        frontmatter = match.group(1)
        if not re.search(r"^name:\s*\S+", frontmatter, re.MULTILINE):
            errors.append(
                f"{skill_md.relative_to(repo_root)} frontmatter is missing 'name'."
            )
        if not re.search(r"^description:\s*\S+", frontmatter, re.MULTILINE):
            errors.append(
                f"{skill_md.relative_to(repo_root)} frontmatter is missing 'description'."
            )

    return errors


def iter_markdown_files(repo_root: Path) -> list[Path]:
    files: list[Path] = []
    for doc_rel in (
        "AGENTS.md",
        "README.md",
        "backend/README.md",
        "frontend/README.md",
    ):
        candidate = repo_root / doc_rel
        if candidate.is_file():
            files.append(candidate)

    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        files.extend(sorted(docs_dir.rglob("*.md")))

    skills_dir = repo_root / ".agents" / "skills"
    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if not entry.is_symlink() and entry.is_dir():
                skill_md = entry / "SKILL.md"
                if skill_md.is_file():
                    files.append(skill_md)

    return files


def check_links(repo_root: Path) -> list[str]:
    errors: list[str] = []
    resolved_root = repo_root.resolve()

    for md_file in iter_markdown_files(repo_root):
        cleaned = strip_code(md_file.read_text(encoding="utf-8"))
        for match in MD_LINK_RE.finditer(cleaned):
            raw_target = match.group(1).strip()
            if not raw_target or raw_target.startswith(
                ("#", "http://", "https://", "mailto:")
            ):
                continue

            path_part = raw_target.split("#", 1)[0]
            if not path_part:
                continue

            # Ignore GitHub web UI relative badge links such as ../../actions/workflows/...
            if md_file.parent.resolve() == resolved_root and path_part.startswith(
                "../../actions/"
            ):
                continue

            target_path = (md_file.parent / path_part).resolve()
            if not target_path.exists():
                rel_src = md_file.relative_to(repo_root)
                errors.append(
                    f"Broken link in {rel_src}: '{raw_target}' does not exist."
                )

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parents[4]
    errors = [
        *check_router(repo_root),
        *check_skills(repo_root),
        *check_links(repo_root),
    ]

    if errors:
        sys.stderr.write("Knowledge base health check FAILED:\n")
        for err in errors:
            sys.stderr.write(f"  - {err}\n")
        return 1

    agents_lines = len(
        (repo_root / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    )
    doc_count = len(iter_markdown_files(repo_root))
    sys.stdout.write(
        f"Knowledge base health check PASSED "
        f"(AGENTS.md: {agents_lines}/{MAX_ROUTER_LINES} lines, "
        f"verified {doc_count} markdown files & links).\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
