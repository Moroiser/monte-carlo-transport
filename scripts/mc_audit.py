#!/usr/bin/env python3
"""Zero-dependency deterministic fast-path auditor for Monte Carlo Transport.

Read-only tool implementing:
- `self-check`: validates SKILL.md (agentskills.io spec), links, and catalog schema.
- `catalog`: offline ecosystem wayfinder filtered by engine.
- `input`: static referential & physics-hygiene checks for synthetic/safe MCNP & PHITS decks.
- `manifest`: Run Manifest reproducibility, known physics-bug advisory, anti-fake-success,
              and de-identification leak checks.

Never executes transport engines, never modifies user files, and never silently passes
unrecognized syntax.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
VALID_STATES = {"PASS", "FAIL", "BLOCKED", "NOT-TESTED"}
REQUIRED_CATALOG_FIELDS = {
    "name",
    "category",
    "type",
    "provenance",
    "engines",
    "url",
    "version_or_commit",
    "license",
    "verification_status",
    "last_checked",
    "limitations",
    "offline_hint",
}

LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("windows_user_path", re.compile(r"[A-Za-z]:\\Users\\[^\s\"']+", re.IGNORECASE)),
    ("unix_home_path", re.compile(r"(?:/home/|/Users/)[A-Za-z0-9._-]+")),
    ("private_ipv4", re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")),
    ("secret_token", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b")),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
]

PLACEHOLDER_BENCHMARKS = {"", "none", "n/a", "na", "todo", "tbd", "self", "self-check", "unknown"}


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("SKILL.md frontmatter closing '---' not found")
    raw_yaml, body = parts[0][4:], parts[1]
    data: dict[str, Any] = {}
    current_map: str | None = None
    for line in raw_yaml.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith("  ") and current_map:
            k, _, v = line.strip().partition(":")
            data[current_map][k.strip()] = v.strip().strip('"').strip("'")
            continue
        k, sep, v = line.partition(":")
        if not sep:
            raise ValueError(f"Malformed YAML frontmatter line: {line!r}")
        key = k.strip()
        val = v.strip()
        if not val:
            data[key] = {}
            current_map = key
        else:
            data[key] = val.strip('"').strip("'")
            current_map = None
    return data, body


def audit_self(root: Path = SKILL_ROOT) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        return {"status": "FAIL", "errors": ["Missing SKILL.md"], "warnings": []}

    text = skill_md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as exc:
        return {"status": "FAIL", "errors": [str(exc)], "warnings": []}

    name = str(fm.get("name", ""))
    desc = str(fm.get("description", ""))
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?", name):
        errors.append(f"Invalid agentskills.io skill name: {name!r}")
    if name != root.name:
        warnings.append(f"Skill name {name!r} differs from folder name {root.name!r}")
    if not desc or len(desc) > 1024:
        errors.append(f"Description must be 1..1024 chars (got {len(desc)})")
    if "use when" not in desc.lower():
        warnings.append("Description should explicitly state activation trigger ('Use when...')")

    # Verify local markdown file references mentioned in SKILL.md
    for rel in re.findall(r"`((?:references|scripts|assets)/[A-Za-z0-9._/-]+)`", body):
        if not (root / rel).exists():
            errors.append(f"Referenced local path missing: {rel}")

    # Validate ecosystem catalog
    cat_path = root / "references/ecosystem-catalog.json"
    catalog_as_of = None
    if not cat_path.is_file():
        errors.append("Missing references/ecosystem-catalog.json")
    else:
        cat = json.loads(cat_path.read_text(encoding="utf-8"))
        catalog_as_of = cat.get("catalog_as_of")
        if not catalog_as_of or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(catalog_as_of)):
            errors.append("ecosystem-catalog.json must include YYYY-MM-DD 'catalog_as_of' snapshot date")
        entries = cat.get("entries", [])
        if not isinstance(entries, list) or not entries:
            errors.append("ecosystem-catalog.json must have non-empty entries list")
        for idx, entry in enumerate(entries):
            missing = sorted(REQUIRED_CATALOG_FIELDS - set(entry.keys()))
            if missing:
                errors.append(f"Catalog entry #{idx} ({entry.get('name')}) missing fields: {missing}")

    # Scan SKILL.md & references for accidental de-identification leaks
    for path in [skill_md, *(root / "references").glob("*")]:
        if path.is_file():
            content = path.read_text(encoding="utf-8")
            for leak_kind, pat in LEAK_PATTERNS:
                if pat.search(content):
                    errors.append(f"Potential leak ({leak_kind}) detected in {path.relative_to(root)}")

    return {
        "status": "FAIL" if errors else "PASS",
        "skill_name": name,
        "catalog_as_of": catalog_as_of,
        "errors": errors,
        "warnings": warnings,
    }


def query_catalog(engine: str | None = None, category: str | None = None, root: Path = SKILL_ROOT) -> dict[str, Any]:
    cat = json.loads((root / "references/ecosystem-catalog.json").read_text(encoding="utf-8"))
    entries = cat.get("entries", [])
    if engine:
        eng = engine.strip().lower()
        entries = [e for e in entries if eng in e.get("engines", []) or "all" in e.get("engines", [])]
    if category:
        cat_f = category.strip().lower()
        entries = [e for e in entries if str(e.get("category", "")).lower() == cat_f]
    return {
        "status": "PASS",
        "catalog_as_of": cat.get("catalog_as_of"),
        "freshness_notice": cat.get("freshness_notice"),
        "engine_filter": engine or "all",
        "category_filter": category or "all",
        "count": len(entries),
        "entries": entries,
    }


def _strip_mcnp_inline_comment(line: str) -> str:
    return line.split("$", 1)[0].rstrip()


def audit_mcnp_input(text: str) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {
        "engine": "mcnp",
        "cells": [],
        "surfaces": [],
        "materials": [],
        "tallies": [],
        "partial_parse": False,
    }

    raw_lines = text.splitlines()
    if len(raw_lines) < 4:
        return {"status": "FAIL", "errors": ["MCNP input too short to contain title + 3 blocks"], "warnings": [], "info": info}

    # Split into blank-line separated blocks after line 0 (title card)
    blocks: list[list[str]] = [[]]
    for line in raw_lines[1:]:
        if line.strip() == "":
            if blocks[-1]:
                blocks.append([])
        else:
            blocks[-1].append(line)
    blocks = [b for b in blocks if b]

    if len(blocks) < 3:
        return {
            "status": "FAIL",
            "errors": [f"Expected 3 MCNP blocks (cells, surfaces, data); found {len(blocks)}"],
            "warnings": [],
            "info": info,
        }

    def join_continuations(lines: list[str]) -> list[str]:
        cards: list[str] = []
        for raw in lines:
            if re.match(r"^\s*[cC](?:\s|$)", raw):
                continue
            cleaned = _strip_mcnp_inline_comment(raw)
            if not cleaned.strip():
                continue
            if raw.startswith("     ") and cards:
                cards[-1] += " " + cleaned.strip()
            else:
                cards.append(cleaned.strip())
        return cards

    cell_cards = join_continuations(blocks[0])
    surf_cards = join_continuations(blocks[1])
    data_cards = join_continuations(blocks[2])

    # Parse surfaces
    defined_surfaces: set[int] = set()
    for card in surf_cards:
        tokens = card.split()
        if not tokens:
            continue
        first = tokens[0].lstrip("*+")
        if not first.isdigit():
            info["partial_parse"] = True
            warnings.append(f"Unrecognized surface card header (partial parse): {card[:60]}")
            continue
        sid = int(first)
        if sid in defined_surfaces:
            errors.append(f"Duplicate MCNP surface ID: {sid}")
        defined_surfaces.add(sid)

    # Parse data cards (materials + tallies)
    defined_materials: dict[int, list[float]] = {}
    tallies: list[str] = []
    tally_semantics: dict[str, str] = {}
    mcnp_tally_map = {
        "1": "surface-current (particles crossing surface, NOT flux)",
        "2": "surface-flux (particles/cm^2)",
        "4": "cell-track-length-flux (particles/cm^2)",
        "5": "point-or-ring-detector-flux (particles/cm^2)",
        "6": "energy-deposition (MeV/g)",
        "7": "fission-energy-deposition (MeV/g)",
        "8": "pulse-height-distribution",
    }
    for card in data_cards:
        tokens = card.split()
        if not tokens:
            continue
        head = tokens[0].lower()
        m_match = re.fullmatch(r"m(\d+)", head)
        if m_match:
            mid = int(m_match.group(1))
            if mid in defined_materials:
                errors.append(f"Duplicate MCNP material ID: m{mid}")
            fracs: list[float] = []
            # pairs of (zaid, fraction) skipping keyword=value tokens
            pair_tokens = [t for t in tokens[1:] if "=" not in t]
            if len(pair_tokens) < 2 or len(pair_tokens) % 2 != 0:
                warnings.append(f"Material m{mid} has odd/incomplete nuclide-fraction pairs (partial parse)")
                info["partial_parse"] = True
            for i in range(1, len(pair_tokens), 2):
                try:
                    val = float(pair_tokens[i])
                    if val == 0.0:
                        errors.append(f"Material m{mid} contains zero nuclide fraction")
                    fracs.append(val)
                except ValueError:
                    info["partial_parse"] = True
                    warnings.append(f"Non-numeric fraction in m{mid}: {pair_tokens[i]!r}")
            if any(f > 0 for f in fracs) and any(f < 0 for f in fracs):
                errors.append(f"Material m{mid} mixes positive (atom) and negative (weight) fractions")
            defined_materials[mid] = fracs
        elif re.fullmatch(r"(?:f\d+:[a-z,]+|fmesh\d+:[a-z,]+)", head):
            tallies.append(tokens[0])
            if head.startswith("fmesh"):
                tally_semantics[tokens[0]] = "mesh-flux (particles/cm^2)"
            else:
                num_part = head.split(":", 1)[0][1:]
                last_digit = num_part[-1] if num_part else ""
                tally_semantics[tokens[0]] = mcnp_tally_map.get(last_digit, "custom-tally")

    # Parse cells
    defined_cells: set[int] = set()
    has_graveyard = False
    for card in cell_cards:
        if re.search(r"\bimp:[a-z,]+\s*=\s*0(?:\.0*)?\b", card, re.IGNORECASE):
            has_graveyard = True
        tokens = card.split()
        if len(tokens) < 3:
            errors.append(f"Incomplete MCNP cell card: {card[:60]}")
            continue
        if not tokens[0].isdigit():
            info["partial_parse"] = True
            warnings.append(f"Non-standard cell card (partial parse): {card[:60]}")
            continue
        cid = int(tokens[0])
        if cid in defined_cells:
            errors.append(f"Duplicate MCNP cell ID: {cid}")
        defined_cells.add(cid)

        if tokens[1].lower() == "like":
            info["partial_parse"] = True
            warnings.append(f"Cell {cid} uses LIKE n BUT syntax; verify referenced cell manually")
            continue

        try:
            mid = int(tokens[1])
        except ValueError:
            errors.append(f"Cell {cid} has invalid material ID: {tokens[1]!r}")
            continue

        geom_start = 2
        if mid != 0:
            if mid not in defined_materials:
                errors.append(f"Cell {cid} references undefined material ID m{mid}")
            try:
                density = float(tokens[2])
                if density == 0.0:
                    errors.append(f"Cell {cid} has zero density for material m{mid}")
                geom_start = 3
            except ValueError:
                errors.append(f"Cell {cid} missing numeric density for material m{mid} (got {tokens[2]!r})")
                continue

        # Extract surface IDs from CSG tokens before cell parameters (imp:, u=, trcl=, etc.)
        geom_tokens: list[str] = []
        for tok in tokens[geom_start:]:
            if "=" in tok or ":" in tok:
                break
            geom_tokens.append(tok)
        geom_expr = " ".join(geom_tokens)
        if "#" in geom_expr:
            info["partial_parse"] = True
            warnings.append(f"Cell {cid} uses complement operator '#'; verify cell/surface geometry via native plotter")
        for m in re.finditer(r"(?<![A-Za-z0-9_.#])([+-]?\d+)(?![A-Za-z0-9_.])", geom_expr):
            sid = abs(int(m.group(1)))
            if sid != 0 and sid not in defined_surfaces:
                errors.append(f"Cell {cid} references undefined surface ID {sid}")

    if not has_graveyard:
        warnings.append("No MCNP exterior zero-importance graveyard cell (imp:...=0) detected")
    if not tallies:
        warnings.append("No MCNP tally card (F*/FMESH*) detected; verify scoring objective")

    info["cells"] = sorted(defined_cells)
    info["surfaces"] = sorted(defined_surfaces)
    info["materials"] = sorted(defined_materials.keys())
    info["tallies"] = tallies
    info["tally_semantics"] = tally_semantics

    if errors:
        status = "FAIL"
    elif info["partial_parse"]:
        status = "BLOCKED"
    else:
        status = "PASS"
    return {"status": status, "errors": errors, "warnings": warnings, "info": info}


def audit_phits_input(text: str) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {
        "engine": "phits",
        "sections": [],
        "cells": [],
        "surfaces": [],
        "materials": [],
        "tallies": [],
        "partial_parse": False,
    }

    sections: list[tuple[str, list[str]]] = []
    current_name: str | None = None
    current_lines: list[str] = []

    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("$") or stripped.startswith("#") or re.match(r"^[cC]\s", raw):
            continue
        sec_match = re.match(r"^\[\s*([^\]]+)\s*\]", stripped)
        if sec_match:
            if current_name is not None:
                sections.append((current_name, current_lines))
            current_name = sec_match.group(1).strip().lower()
            current_lines = []
        elif current_name is not None:
            cleaned = stripped.split("$", 1)[0].split("#", 1)[0].strip()
            if cleaned:
                current_lines.append(cleaned)
    if current_name is not None:
        sections.append((current_name, current_lines))

    info["sections"] = [name for name, _ in sections]
    if not sections:
        return {"status": "FAIL", "errors": ["No PHITS [Section] headers found"], "warnings": [], "info": info}

    known_sections = {
        "title", "parameters", "source", "material", "mat name color", "surface", "cell",
        "transform", "importance", "weight window", "end",
    }

    defined_materials: dict[int, list[float]] = {}
    defined_surfaces: set[int] = set()
    cell_lines: list[str] = []
    tallies: list[str] = []
    tally_semantics: dict[str, str] = {}
    phits_tally_map = {
        "t-track": "track-length-flux",
        "t-cross": "surface-crossing-current-or-flux",
        "t-deposit": "energy-deposition-or-dose",
        "t-heat": "heat-deposition",
        "t-yield": "nuclide-production-yield",
        "t-dchain": "activation-dchain-input",
        "t-gshow": "geometry-2d-visualization",
        "t-3dshow": "geometry-3d-visualization",
    }

    for name, lines in sections:
        if name.startswith("t-"):
            tallies.append(name)
            sec_text = "\n".join(lines).lower()
            tally_semantics[name] = phits_tally_map.get(name, "phits-tally")
            if name == "t-cross" and not re.search(r"\boutput\s*=\s*(?:current|flux|a-curr|a-flux)\b", sec_text):
                warnings.append("PHITS [T-Cross] does not explicitly declare 'output = current|flux'; verify crossing current vs flux semantics")
            if name in ("t-track", "t-cross", "t-deposit") and not re.search(r"\bunit\s*=", sec_text):
                warnings.append(f"PHITS [{name}] does not explicitly declare 'unit ='; verify output normalization units")
            continue
        if name not in known_sections:
            info["partial_parse"] = True
            warnings.append(f"Unrecognized PHITS section [{name}] (partial parse)")
            continue
        if name == "material":
            cur_mat: int | None = None
            for line in lines:
                mm = re.match(r"^mat\[\s*(\d+)\s*\](.*)$", line, re.IGNORECASE)
                if mm:
                    cur_mat = int(mm.group(1))
                    if cur_mat in defined_materials:
                        errors.append(f"Duplicate PHITS material mat[{cur_mat}]")
                    defined_materials[cur_mat] = []
                    rest = mm.group(2).strip()
                    if rest:
                        lines_to_scan = [rest]
                    else:
                        lines_to_scan = []
                else:
                    lines_to_scan = [line]
                for chunk in lines_to_scan:
                    if cur_mat is None:
                        continue
                    toks = [t for t in chunk.split() if "=" not in t]
                    for i in range(1, len(toks), 2):
                        try:
                            val = float(toks[i])
                            if val == 0.0:
                                errors.append(f"PHITS mat[{cur_mat}] contains zero fraction")
                            defined_materials[cur_mat].append(val)
                        except ValueError:
                            info["partial_parse"] = True
                            warnings.append(f"Non-numeric PHITS fraction in mat[{cur_mat}]: {toks[i]!r}")
        elif name == "surface":
            for line in lines:
                toks = line.split()
                if toks and toks[0].lstrip("*+").isdigit():
                    sid = int(toks[0].lstrip("*+"))
                    if sid in defined_surfaces:
                        errors.append(f"Duplicate PHITS surface ID: {sid}")
                    defined_surfaces.add(sid)
                else:
                    info["partial_parse"] = True
                    warnings.append(f"Unparsed PHITS surface line: {line[:60]}")
        elif name == "cell":
            cell_lines.extend(lines)

    for mid, fracs in defined_materials.items():
        if not fracs:
            errors.append(f"PHITS mat[{mid}] has no nuclide fractions")
        if any(f > 0 for f in fracs) and any(f < 0 for f in fracs):
            errors.append(f"PHITS mat[{mid}] mixes positive (atom) and negative (weight) fractions")

    defined_cells: set[int] = set()
    has_outer_void = False
    for line in cell_lines:
        toks = line.split()
        if len(toks) < 3 or not toks[0].isdigit():
            info["partial_parse"] = True
            warnings.append(f"Unparsed PHITS cell line: {line[:60]}")
            continue
        cid = int(toks[0])
        if cid in defined_cells:
            errors.append(f"Duplicate PHITS cell ID: {cid}")
        defined_cells.add(cid)
        try:
            mid = int(toks[1])
        except ValueError:
            errors.append(f"PHITS cell {cid} has invalid material ID: {toks[1]!r}")
            continue
        if mid == -1:
            has_outer_void = True
        geom_start = 2
        if mid not in (0, -1):
            if mid not in defined_materials:
                errors.append(f"PHITS cell {cid} references undefined material mat[{mid}]")
            try:
                dens = float(toks[2])
                if dens == 0.0:
                    errors.append(f"PHITS cell {cid} has zero density for mat[{mid}]")
                geom_start = 3
            except ValueError:
                errors.append(f"PHITS cell {cid} missing numeric density for mat[{mid}]")
                continue
        geom_tokens = []
        for t in toks[geom_start:]:
            if "=" in t or ":" in t:
                break
            geom_tokens.append(t)
        geom_expr = " ".join(geom_tokens)
        for m in re.finditer(r"(?<![A-Za-z0-9_.#])([+-]?\d+)(?![A-Za-z0-9_.])", geom_expr):
            sid = abs(int(m.group(1)))
            if sid != 0 and sid not in defined_surfaces:
                errors.append(f"PHITS cell {cid} references undefined surface ID {sid}")

    if not has_outer_void:
        warnings.append("No PHITS exterior graveyard cell (material ID -1) detected")
    if not tallies:
        warnings.append("No PHITS [T-*] tally section detected")

    info["cells"] = sorted(defined_cells)
    info["surfaces"] = sorted(defined_surfaces)
    info["materials"] = sorted(defined_materials.keys())
    info["tallies"] = tallies
    info["tally_semantics"] = tally_semantics

    if errors:
        status = "FAIL"
    elif info["partial_parse"]:
        status = "BLOCKED"
    else:
        status = "PASS"
    return {"status": status, "errors": errors, "warnings": warnings, "info": info}


def _walk_strings(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if isinstance(obj, str):
        found.append((prefix, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_walk_strings(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found.extend(_walk_strings(v, f"{prefix}[{i}]"))
    return found


def audit_manifest(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    advisories: list[str] = []

    required_top = ("schema_version", "engine", "inputs", "nuclear_data", "execution", "statistics", "visualization", "verification")
    for key in required_top:
        if key not in data:
            errors.append(f"Missing required manifest section: {key}")

    if data.get("schema_version") != 1:
        errors.append(f"Unsupported schema_version: {data.get('schema_version')!r}")

    # 1. De-identification leak scan across all manifest string values
    for field_path, val in _walk_strings(data):
        for leak_kind, pat in LEAK_PATTERNS:
            if pat.search(val):
                errors.append(f"De-identification leak ({leak_kind}) in {field_path}")

    # 2. Input fingerprint checks
    inputs = data.get("inputs", [])
    if not isinstance(inputs, list) or not inputs:
        errors.append("Manifest must list at least one input with SHA-256 fingerprint")
    else:
        for i, item in enumerate(inputs):
            sha = str(item.get("sha256", ""))
            if not re.fullmatch(r"[a-f0-9]{64}", sha):
                errors.append(f"inputs[{i}].sha256 is not a valid 64-char lowercase hex digest")

    # 3. Engine physics-bug advisory check (PHITS 3.36 / 3.37 GEM evaporation bug)
    engine = data.get("engine", {})
    eng_name = str(engine.get("name", "")).lower()
    eng_ver = str(engine.get("version", "")).strip()
    if eng_name == "phits" and re.fullmatch(r"3\.3[67](?:\.0)?", eng_ver):
        msg = (
            f"PHYSICS_ADVISORY: PHITS {eng_ver} is affected by the JAEA GEM evaporation isotropy bug "
            "(fixed in PHITS 3.371 on 2026-12-03). Upgrade to >=3.371 and recalculate angular/thin-target runs."
        )
        advisories.append(msg)
        errors.append(msg)

    # 4. Anti-fake-success gate: exit_code == 0 alone MUST NOT allow PASS
    exec_blk = data.get("execution", {})
    stat_blk = data.get("statistics", {})
    vis_blk = data.get("visualization", {})
    ver_blk = data.get("verification", {})

    overall = str(ver_blk.get("overall_status", ""))
    if overall not in VALID_STATES:
        errors.append(f"Invalid verification.overall_status: {overall!r} (must be one of {sorted(VALID_STATES)})")

    conv = str(stat_blk.get("convergence_status", ""))
    if conv not in VALID_STATES:
        errors.append(f"Invalid statistics.convergence_status: {conv!r}")

    target_r = stat_blk.get("target_rel_error")
    obs_r = stat_blk.get("max_observed_rel_error")
    bench = str(ver_blk.get("benchmark_reference", "")).strip()

    if overall == "PASS":
        if exec_blk.get("exit_code") != 0:
            errors.append("Cannot claim overall_status=PASS when execution.exit_code != 0")
        if conv != "PASS":
            errors.append(f"Cannot claim overall_status=PASS when convergence_status={conv!r}")
        if not isinstance(target_r, (int, float)) or not isinstance(obs_r, (int, float)) or obs_r > target_r:
            errors.append(f"Observed relative error ({obs_r}) exceeds target_rel_error ({target_r})")
        if not vis_blk.get("geometry_2d_checked"):
            errors.append("Cannot claim overall_status=PASS without 2D geometry slice verification")
        if not vis_blk.get("tally_plot_checked"):
            errors.append("Cannot claim overall_status=PASS without tally/uncertainty plot verification")
        if bench.lower() in PLACEHOLDER_BENCHMARKS:
            errors.append("Cannot claim overall_status=PASS without a non-placeholder independent benchmark_reference")

    return {
        "status": "FAIL" if errors else "PASS",
        "errors": errors,
        "warnings": warnings,
        "advisories": advisories,
    }


def compare_runs(run_a: dict[str, Any], run_b: dict[str, Any], *, max_z: float = 3.0) -> dict[str, Any]:
    """Compare two independent Monte Carlo tally outputs for cross-machine statistical consistency.

    Computes z_i = (x1_i - x2_i) / sqrt(sigma1_i^2 + sigma2_i^2) per tally bin.
    Rejects missing/mismatched bin IDs, non-positive combined uncertainty, or |z| > max_z.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if max_z <= 0:
        return {"status": "FAIL", "errors": ["max_z must be positive"], "warnings": [], "bins": []}

    bins_a = run_a.get("bins")
    bins_b = run_b.get("bins")
    if not isinstance(bins_a, list) or not isinstance(bins_b, list) or not bins_a or not bins_b:
        return {"status": "FAIL", "errors": ["Both runs must provide non-empty 'bins' lists"], "warnings": [], "bins": []}

    map_a = {str(item.get("id")): item for item in bins_a}
    map_b = {str(item.get("id")): item for item in bins_b}
    if set(map_a.keys()) != set(map_b.keys()):
        missing_b = sorted(set(map_a) - set(map_b))
        missing_a = sorted(set(map_b) - set(map_a))
        return {
            "status": "FAIL",
            "errors": [f"Mismatched bin IDs between runs (only_in_a={missing_b}, only_in_b={missing_a})"],
            "warnings": [],
            "bins": [],
        }

    results: list[dict[str, Any]] = []
    pos_diffs = 0
    neg_diffs = 0
    max_abs_z = 0.0

    for bid in sorted(map_a.keys()):
        a, b = map_a[bid], map_b[bid]
        try:
            m1, s1 = float(a["mean"]), float(a["std_err"])
            m2, s2 = float(b["mean"]), float(b["std_err"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"Bin {bid!r} missing numeric mean/std_err")
            continue
        if s1 < 0 or s2 < 0 or (s1 == 0 and s2 == 0):
            errors.append(f"Bin {bid!r} has invalid/zero combined uncertainty (s1={s1}, s2={s2})")
            continue
        sigma = math.hypot(s1, s2)
        z = (m1 - m2) / sigma
        abs_z = abs(z)
        max_abs_z = max(max_abs_z, abs_z)
        if m1 > m2:
            pos_diffs += 1
        elif m1 < m2:
            neg_diffs += 1
        passed = abs_z <= max_z
        if not passed:
            errors.append(f"Bin {bid!r} exceeds statistical tolerance: |z|={abs_z:.3f} > {max_z}")
        results.append({
            "id": bid,
            "mean_a": m1,
            "mean_b": m2,
            "combined_std_err": round(sigma, 8),
            "z_score": round(z, 4),
            "status": "PASS" if passed else "FAIL",
        })

    if len(results) >= 6 and (pos_diffs == len(results) or neg_diffs == len(results)):
        warnings.append(
            f"All {len(results)} bins shifted in the same direction (pos={pos_diffs}, neg={neg_diffs}); "
            "check for systematic cross-section, normalization, or geometry bias."
        )

    return {
        "status": "FAIL" if errors else "PASS",
        "max_z_tolerance": max_z,
        "max_observed_abs_z": round(max_abs_z, 4),
        "bin_count": len(results),
        "errors": errors,
        "warnings": warnings,
        "bins": results,
    }


def check_openmc_env(*, env: dict[str, str] | None = None) -> dict[str, Any]:
    """Read-only OpenMC readiness gate separating Python API, native binary, and nuclear data."""
    env_map = os.environ if env is None else env
    py_api = importlib.util.find_spec("openmc") is not None
    native_bin = shutil.which("openmc") is not None
    xs_path = env_map.get("OPENMC_CROSS_SECTIONS", "").strip()
    xs_exists = bool(xs_path) and Path(xs_path).is_file()

    missing: list[str] = []
    if not py_api:
        missing.append("python_api (openmc package not installed)")
    if not native_bin:
        missing.append("native_executable (openmc CLI not on PATH)")
    if not xs_exists:
        missing.append("nuclear_data (OPENMC_CROSS_SECTIONS unset or file missing)")

    return {
        "status": "PASS" if not missing else "BLOCKED",
        "python_api": py_api,
        "native_executable": native_bin,
        "nuclear_data_ready": xs_exists,
        "missing": missing,
    }


DISCOVERY_PATTERNS: list[tuple[str, tuple[str, ...]]] = [
    ("input_deck", (".inp", ".i", ".fluka", ".serpent")),
    ("openmc_xml", ("model.xml", "materials.xml", "geometry.xml", "settings.xml", "tallies.xml")),
    ("nuclear_data_index", ("cross_sections.xml", "xsdir")),
    ("cad_or_mesh", (".step", ".stp", ".h5m", ".gdml", ".stl")),
    ("manifest_or_preflight", ("run-manifest.json", "preflight-spec.json")),
]


def discover_workspace(target_dir: Path, *, max_files: int = 200) -> dict[str, Any]:
    """Read-only Stage 1 local baseline asset scanner returning sanitized relative paths and SHA-256."""
    if not target_dir.is_dir():
        return {"status": "FAIL", "errors": [f"Target directory not found: {target_dir}"], "assets": []}

    assets: list[dict[str, Any]] = []
    skipped_dirs = {".git", "__pycache__", "node_modules", ".venv", "venv"}
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = sorted(d for d in dirs if d not in skipped_dirs)
        for fname in sorted(files):
            if len(assets) >= max_files:
                break
            fpath = Path(root) / fname
            low = fname.lower()
            matched_kind: str | None = None
            for kind, markers in DISCOVERY_PATTERNS:
                if any((low == m if not m.startswith(".") else low.endswith(m)) for m in markers):
                    matched_kind = kind
                    break
            if not matched_kind:
                continue
            stat = fpath.stat()
            sha = hashlib.sha256(fpath.read_bytes()).hexdigest() if stat.st_size <= 20 * 1024 * 1024 else "skipped-over-20MiB"
            assets.append({
                "kind": matched_kind,
                "relative_path": fpath.relative_to(target_dir).as_posix(),
                "bytes": stat.st_size,
                "sha256": sha,
            })

    return {
        "status": "PASS",
        "asset_count": len(assets),
        "truncated": len(assets) >= max_files,
        "assets": assets,
    }


def audit_preflight(spec: dict[str, Any]) -> dict[str, Any]:
    """Validate Stage 1 pre-run confirmation spec (local baselines, operating conditions, mesh/steps, engine advisory)."""
    errors: list[str] = []
    warnings: list[str] = []
    advisories: list[str] = []

    if spec.get("schema_version") != 1:
        errors.append(f"Unsupported preflight schema_version: {spec.get('schema_version')!r}")

    for field_path, val in _walk_strings(spec):
        for leak_kind, pat in LEAK_PATTERNS:
            if pat.search(val):
                errors.append(f"De-identification leak ({leak_kind}) in {field_path}")

    baselines = spec.get("baseline_sources")
    if not isinstance(baselines, list) or not baselines:
        errors.append("Missing baseline_sources: anchor materials/geometry to local verified files or explicit assumptions")
    else:
        for i, item in enumerate(baselines):
            if not item.get("role") or not item.get("logical_path"):
                errors.append(f"baseline_sources[{i}] must include role and logical_path")
            sha = str(item.get("sha256", ""))
            if sha and not re.fullmatch(r"[a-f0-9]{64}", sha):
                errors.append(f"baseline_sources[{i}].sha256 must be a 64-char hex digest when provided")

    cond = spec.get("operating_conditions", {})
    for key in ("particle", "energy_spec", "normalization_basis"):
        if not str(cond.get(key, "")).strip():
            errors.append(f"Missing operating_conditions.{key}")

    mesh = spec.get("mesh_and_binning", {})
    for key in ("spatial_mesh", "energy_bins"):
        if not str(mesh.get(key, "")).strip():
            errors.append(f"Missing mesh_and_binning.{key}")
    target_r = mesh.get("target_rel_error")
    if not isinstance(target_r, (int, float)) or not (0 < target_r <= 1):
        errors.append("mesh_and_binning.target_rel_error must be in (0, 1]")

    plan = spec.get("compute_plan", {})
    eng = str(plan.get("engine", "")).lower()
    ver = str(plan.get("engine_version", "")).strip()
    if not eng or not ver or not str(plan.get("nuclear_data", "")).strip():
        errors.append("compute_plan must declare engine, engine_version, and nuclear_data")
    if eng == "phits" and re.fullmatch(r"3\.3[67](?:\.0)?", ver):
        msg = (
            f"PHYSICS_ADVISORY: PHITS {ver} has the JAEA GEM evaporation isotropy bug (fixed in 3.371). "
            "Upgrade before running angular shielding or thin-target simulations."
        )
        advisories.append(msg)
        errors.append(msg)

    pilot = plan.get("pilot_histories")
    prod = plan.get("production_histories")
    if not isinstance(pilot, int) or pilot < 100:
        warnings.append("compute_plan.pilot_histories should be >= 100 for Stage 4 pilot sizing")
    if isinstance(pilot, int) and isinstance(prod, int) and prod < pilot:
        errors.append("compute_plan.production_histories must be >= pilot_histories")

    if errors:
        status = "FAIL"
    elif spec.get("user_confirmed") is not True:
        status = "BLOCKED"
        warnings.append("user_confirmed is not true: confirm baselines, operating conditions, and mesh density with the user before execution")
    else:
        status = "PASS"

    return {
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "advisories": advisories,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic fast-path auditor for Monte Carlo Transport.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("self-check", help="Validate SKILL.md, local links, catalog schema, freshness date, and leak hygiene")

    p_cat = sub.add_parser("catalog", help="Query offline ecosystem catalog")
    p_cat.add_argument("--engine", default=None, help="Filter by engine (mcnp, phits, openmc, geant4, opengate, opentopas, fluka, serpent, scale, egsnrc, penelope, rmc, supermc)")
    p_cat.add_argument("--category", default=None, help="Filter by category (transport-engine, parser-api, post-processing, cad-geometry, nuclear-data, medical-physics, agent-skill, benchmark, etc.)")

    p_disc = sub.add_parser("discover", help="Stage 1 read-only scan for local MC inputs, CAD, XML, and nuclear-data indexes")
    p_disc.add_argument("directory", type=Path)

    p_pre = sub.add_parser("preflight", help="Validate Stage 1 pre-run confirmation spec (baselines, operating conditions, mesh/steps)")
    p_pre.add_argument("path", type=Path)

    p_in = sub.add_parser("input", help="Run read-only static physics lint on an MCNP or PHITS input file")
    p_in.add_argument("--engine", required=True, choices=["mcnp", "phits"])
    p_in.add_argument("path", type=Path)

    p_man = sub.add_parser("manifest", help="Validate a Run Manifest JSON file")
    p_man.add_argument("path", type=Path)

    p_cmp = sub.add_parser("compare", help="Run cross-machine z-score statistical consistency check between two tally JSON files")
    p_cmp.add_argument("run_a", type=Path)
    p_cmp.add_argument("run_b", type=Path)
    p_cmp.add_argument("--max-z", type=float, default=3.0, help="Pre-declared |z| tolerance (default: 3.0)")

    sub.add_parser("openmc-env", help="Check OpenMC Python API, native binary, and OPENMC_CROSS_SECTIONS readiness")

    args = parser.parse_args(argv)

    if args.cmd == "self-check":
        res = audit_self()
    elif args.cmd == "catalog":
        res = query_catalog(args.engine, args.category)
    elif args.cmd == "discover":
        res = discover_workspace(args.directory)
    elif args.cmd == "preflight":
        res = audit_preflight(json.loads(args.path.read_text(encoding="utf-8")))
    elif args.cmd == "input":
        text = args.path.read_text(encoding="utf-8")
        res = audit_mcnp_input(text) if args.engine == "mcnp" else audit_phits_input(text)
    elif args.cmd == "manifest":
        data = json.loads(args.path.read_text(encoding="utf-8"))
        res = audit_manifest(data)
    elif args.cmd == "compare":
        res = compare_runs(
            json.loads(args.run_a.read_text(encoding="utf-8")),
            json.loads(args.run_b.read_text(encoding="utf-8")),
            max_z=args.max_z,
        )
    elif args.cmd == "openmc-env":
        res = check_openmc_env()
    else:
        parser.error("Unknown command")

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
