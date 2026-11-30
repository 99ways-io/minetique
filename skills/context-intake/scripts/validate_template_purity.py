#!/usr/bin/env python3
"""Validate entity profile/archive layout, with optional strict template checks."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = SKILL_ROOT / "templates"

FIXED_TEMPLATE_MAP = {
    "1-business/business.md": "1-business/business.template.md",
    "1-business/market.md": "1-business/market.template.md",
    "1-business/offer.md": "1-business/offer.template.md",
    "1-business/sales-and-operations.md": (
        "1-business/sales-and-operations.template.md"
    ),
    "2-marketing/marketing.md": "2-marketing/marketing.template.md",
    "3-funnel/funnel.md": "3-funnel/funnel.template.md",
    "3-funnel/event-tracking-plan.md": "3-funnel/event-tracking-plan.template.md",
    "3-funnel/pages/pages.md": "3-funnel/pages/pages.template.md",
    "4-experiments/experiments.md": "4-experiments/experiments.template.md",
    "5-audience/audience.md": "5-audience/audience.template.md",
}


@dataclass(frozen=True)
class Structure:
    frontmatter_keys: tuple[str, ...]
    headings: tuple[tuple[int, str], ...]
    table_headers: tuple[tuple[str, ...], ...]


def unfenced_lines(text: str) -> list[str]:
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        match = re.match(r"^\s*(```+|~~~+)", line)
        if match:
            marker = match.group(1)[0]
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is None:
            lines.append(line)
    return lines


def without_optional_template_sections(lines: list[str]) -> list[str]:
    """Remove template sections explicitly marked optional below their heading."""
    kept: list[str] = []
    skipped_level: int | None = None
    index = 0

    while index < len(lines):
        line = lines[index]
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)

        if skipped_level is not None:
            if heading and len(heading.group(1)) <= skipped_level:
                skipped_level = None
                continue
            index += 1
            continue

        if heading:
            marker_index = index + 1
            while marker_index < len(lines) and not lines[marker_index].strip():
                marker_index += 1
            if marker_index < len(lines) and re.match(
                r"^\s*<!--\s*Optional section:", lines[marker_index]
            ):
                skipped_level = len(heading.group(1))
                index = marker_index + 1
                continue

        kept.append(line)
        index += 1

    return kept


def frontmatter_keys(text: str) -> tuple[str, ...]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ()
    keys: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            return tuple(keys)
        match = re.match(r"^([A-Za-z0-9_-]+):", line)
        if match:
            keys.append(match.group(1))
    return tuple(keys)


def parse_structure(text: str, *, omit_optional_sections: bool = False) -> Structure:
    lines = unfenced_lines(text)
    if omit_optional_sections:
        lines = without_optional_template_sections(lines)
    headings: list[tuple[int, str]] = []
    tables: list[tuple[str, ...]] = []

    for line in lines:
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if match:
            headings.append((len(match.group(1)), match.group(2).strip()))

    for index in range(len(lines) - 1):
        header = lines[index].strip()
        separator = lines[index + 1].strip()
        if not (header.startswith("|") and header.endswith("|")):
            continue
        if not re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", separator):
            continue
        cells = tuple(cell.strip() for cell in header.strip("|").split("|"))
        tables.append(cells)

    return Structure(frontmatter_keys(text), tuple(headings), tuple(tables))


def placeholder_pattern(value: str) -> re.Pattern[str]:
    parts = re.split(r"(<[^>]+>)", value)
    expression = ""
    for part in parts:
        if part.startswith("<") and part.endswith(">"):
            expression += r".+?"
        else:
            escaped = re.escape(part)
            escaped = escaped.replace(r"Test\ Group\ 1", r"Test\ Group\ \d+")
            expression += escaped
    return re.compile(rf"^{expression}$")


def ordered_heading_errors(actual: Structure, template: Structure) -> list[str]:
    """Require every template heading in order while allowing additional headings."""
    patterns = [(level, text, placeholder_pattern(text)) for level, text in template.headings]
    errors: list[str] = []
    cursor = 0

    for expected_level, expected_text, pattern in patterns:
        match_index = next(
            (
                index
                for index in range(cursor, len(actual.headings))
                if actual.headings[index][0] == expected_level
                and pattern.fullmatch(actual.headings[index][1])
            ),
            None,
        )
        if match_index is None:
            errors.append(
                "missing or reordered template heading: "
                f"{'#' * expected_level} {expected_text}"
            )
            continue
        cursor = match_index + 1

    return errors


def table_header_matches(actual: tuple[str, ...], expected: tuple[str, ...]) -> bool:
    """Require template columns in order while allowing decision-useful additions."""
    if expected and expected[-1] == "Evidence":
        if not actual or actual[-1] != "Evidence":
            return False

    cursor = 0
    for required_column in expected:
        try:
            cursor = actual.index(required_column, cursor) + 1
        except ValueError:
            return False
    return True


def ordered_table_errors(actual: Structure, template: Structure) -> list[str]:
    """Require template tables and columns in order while allowing additions."""
    errors: list[str] = []
    cursor = 0
    for expected in template.table_headers:
        match_index = next(
            (
                index
                for index in range(cursor, len(actual.table_headers))
                if table_header_matches(actual.table_headers[index], expected)
            ),
            None,
        )
        if match_index is None:
            rendered = " | ".join(expected)
            errors.append(f"missing or reordered template table header: {rendered}")
            continue
        cursor = match_index + 1
    return errors


def ordered_frontmatter_errors(actual: Structure, template: Structure) -> list[str]:
    """Require template frontmatter keys in order while allowing additional keys."""
    errors: list[str] = []
    cursor = 0
    for expected in template.frontmatter_keys:
        try:
            match_index = actual.frontmatter_keys.index(expected, cursor)
        except ValueError:
            errors.append(f"missing or reordered template frontmatter key: {expected}")
            continue
        cursor = match_index + 1
    return errors


def validate_pair(actual_path: Path, template_path: Path) -> list[str]:
    actual = parse_structure(actual_path.read_text(encoding="utf-8"))
    template = parse_structure(
        template_path.read_text(encoding="utf-8"),
        omit_optional_sections=True,
    )
    errors: list[str] = []

    errors.extend(ordered_frontmatter_errors(actual, template))
    errors.extend(ordered_heading_errors(actual, template))
    errors.extend(ordered_table_errors(actual, template))
    return errors


def template_pairs(entity_root: Path) -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    entity_profile = entity_root / f"{entity_root.name}.md"
    if entity_profile.is_file():
        pairs.append(
            (entity_profile, TEMPLATE_ROOT / "entity-profile.template.md")
        )

    for relative, template_relative in FIXED_TEMPLATE_MAP.items():
        actual = entity_root / relative
        if actual.is_file():
            pairs.append((actual, TEMPLATE_ROOT / template_relative))

    page_directory = entity_root / "3-funnel" / "pages"
    if page_directory.is_dir():
        page_template = TEMPLATE_ROOT / "3-funnel" / "pages" / "page.template.md"
        for actual in sorted(page_directory.glob("*.md")):
            if actual.name == "pages.md":
                continue
            text = actual.read_text(encoding="utf-8")
            if (
                re.search(r"^type:\s*page-record\s*$", text, re.MULTILINE)
                or re.search(r"^# Landing Page:\s+\S", text, re.MULTILINE)
            ):
                pairs.append((actual, page_template))

    experiment_directory = entity_root / "4-experiments"
    if experiment_directory.is_dir():
        experiment_template = TEMPLATE_ROOT / "4-experiments" / "experiment.template.md"
        for actual in sorted(experiment_directory.glob("*.md")):
            if actual.name == "experiments.md":
                continue
            text = actual.read_text(encoding="utf-8")
            if re.search(r"^type:\s*experiment-story\s*$", text, re.MULTILINE):
                pairs.append((actual, experiment_template))

    return pairs


def entry_kind(path: Path) -> str:
    if path.is_symlink():
        return "symlink"
    if path.is_dir():
        return "directory"
    if path.is_file():
        return "file"
    return "other"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_entries(root: Path) -> dict[str, Path]:
    return {
        path.relative_to(root).as_posix(): path
        for path in root.rglob("*")
    }


def validate_exact_archive(
    entity_root: Path, legacy_root: Path
) -> list[tuple[Path, str]]:
    errors: list[tuple[Path, str]] = []
    archive = entity_root / "__legacy"
    if not legacy_root.is_dir():
        return [(archive, f"legacy root does not exist: {legacy_root}")]
    if not archive.is_dir():
        return [(archive, "__legacy/ is missing")]

    source_entries = tree_entries(legacy_root)
    archive_entries = tree_entries(archive)

    for relative in sorted(source_entries.keys() - archive_entries.keys()):
        errors.append((archive / relative, f"missing archive entry for {relative}"))
    for relative in sorted(archive_entries.keys() - source_entries.keys()):
        errors.append((archive / relative, f"archive entry has no source counterpart: {relative}"))

    for relative in sorted(source_entries.keys() & archive_entries.keys()):
        source = source_entries[relative]
        archived = archive_entries[relative]
        source_kind = entry_kind(source)
        archive_kind = entry_kind(archived)
        if source_kind != archive_kind:
            errors.append(
                (archived, f"entry type differs from source: {source_kind} != {archive_kind}")
            )
            continue
        if source_kind == "symlink":
            if source.readlink() != archived.readlink():
                errors.append((archived, "symlink target differs from source"))
        elif source_kind == "file":
            if source.stat().st_size != archived.stat().st_size:
                errors.append((archived, "file size differs from source"))
            elif sha256(source) != sha256(archived):
                errors.append((archived, "file checksum differs from source"))

    return errors


def validate_archive_layout(entity_root: Path) -> list[tuple[Path, str]]:
    errors: list[tuple[Path, str]] = []
    archive = entity_root / "__legacy"
    obsolete_migration = entity_root / "__migration"
    old_migration = entity_root / "99-migration"

    if old_migration.exists():
        errors.append((old_migration, "99-migration/ is not part of the entity layout; keep migration reports as working artifacts outside entity context"))
    if obsolete_migration.exists():
        errors.append((obsolete_migration, "__migration/ is not part of the entity layout; keep migration reports as working artifacts outside entity context"))

    if archive.exists() and not archive.is_dir():
        errors.append((archive, "__legacy must be a directory"))

    for peer in sorted(entity_root.rglob("legacy-*.md")):
        if archive not in peer.parents:
            errors.append(
                (peer, "domain-local legacy-* migration copies are forbidden; preserve the original path under __legacy/")
            )

    return errors


def validate_required_entity_files(entity_root: Path) -> list[tuple[Path, str]]:
    errors: list[tuple[Path, str]] = []
    entity_profile = entity_root / f"{entity_root.name}.md"
    old_index = entity_root / "index.md"

    if not entity_profile.is_file():
        errors.append(
            (
                entity_profile,
                "required root entity profile is missing; filename must exactly match the parent directory slug",
            )
        )
    if old_index.exists():
        errors.append(
            (
                old_index,
                "root index.md is not used; move its content into <entity-slug>.md",
            )
        )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("entity_root", type=Path)
    parser.add_argument(
        "--strict-templates",
        action="store_true",
        help="also require the selected templates' headings, columns, and key order",
    )
    parser.add_argument(
        "--legacy-root",
        type=Path,
        help="compare __legacy/ byte-for-byte with the frozen original legacy root",
    )
    args = parser.parse_args()
    entity_root = args.entity_root.resolve()

    if not entity_root.is_dir():
        parser.error(f"entity root does not exist: {entity_root}")

    findings: list[tuple[Path, str]] = []
    findings.extend(validate_required_entity_files(entity_root))
    if args.strict_templates:
        for actual, template in template_pairs(entity_root):
            for error in validate_pair(actual, template):
                findings.append((actual, error))
    findings.extend(validate_archive_layout(entity_root))
    if args.legacy_root is not None:
        findings.extend(validate_exact_archive(entity_root, args.legacy_root.resolve()))

    if findings:
        for path, error in findings:
            relative = path.relative_to(entity_root)
            print(f"{relative}: {error}")
        print(f"FAIL: {len(findings)} entity-context structure error(s)")
        return 1

    checks = "profile presence and archive layout"
    if args.strict_templates:
        checks += ", plus strict template structure"
    print(f"PASS: {checks} validated for {entity_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
