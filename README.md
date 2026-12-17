# Monte Carlo Transport

> **AI evolves. Physics remains.**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-111827.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v0.1.0-2563EB.svg)](CHANGELOG.md)
[![Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-0F766E.svg)](SKILL.md)

[English](README.md) · [简体中文](README.zh-CN.md)

<p align="center">
  <img src="assets/benchmark-verification-preview.svg" alt="Monte Carlo Transport verified Beer-Lambert attenuation and cross-machine z-score preview" width="940" />
</p>

A vendor-neutral, cross-engine **Agent Skill** (`agentskills.io` compatible) and **scientific verification hub** for Monte Carlo particle transport across **MCNP, PHITS, OpenMC, Geant4, OpenGATE (GATE 10), OpenTOPAS, FLUKA, Serpent, and EGSnrc**.

## Why This Project Exists

Every major Monte Carlo transport ecosystem on GitHub today is **code-specific** (`MontePy`/`PyMCNP`/`mcnptools` for MCNP, `PHITS-Tools` for PHITS, `AREX-Skill`/`CAD_to_OpenMC` for OpenMC, `FUSION`/`geant4-mcp` for Geant4, `AutoFLUKA` for FLUKA, `serpentTools` for Serpent).

Meanwhile, researchers, university faculty, and AI coding agents face the **same universal problem** across every code: an AI agent can generate syntactically valid inputs and return exit code `0` while quietly producing physically wrong results (wrong density signs, dangling `cell`/`surface` references, conflated flux vs. current tallies, uninspected 2D/3D geometry, unconverged tails, or unpatched engine physics bugs).

`monte-carlo-transport` fills that cross-engine gap with three durable pillars:

1. **Unified Vertical Wayfinder (33 Live-Checked Tools Across 13 Engines — Snapshot As Of `2026-12-17`)** — offline-readable `references/ecosystem-catalog.json` with explicit `last_checked` dates and verified URLs/licenses covering official AI workflows (`PHITS 3.371+`, `FUSION`, `PyMCNP`, `AREX-Skill`, `AutoFLUKA 2.0`), benchmarks (`PHITSBench`, `GRACE`), parsers, CAD/CSG converters (`DAGMC`, `GEOUNED`, `McCad`, `pyg4ometry`), nuclear data (`NJOY21`, `ENDFtk`, `SANDY`), and medical-physics frameworks (`OpenGATE`, `OpenTOPAS`, `EGSnrc`, `PENELOPE`).
2. **Timeless 6-Stage Standard Workflow ([English](references/standard-workflow.md) · [简体中文](references/standard-workflow.zh-CN.md))** — starts by **discovering the user's own local baseline assets** (`mc_audit.py discover`) and **confirming operating conditions, mesh density, step/energy bins, and baselines** (`mc_audit.py preflight`) before writing a single tally, followed by 2D/3D geometry slices, pilot FOM sizing, cross-machine $z$-score comparison, and standardized error-bar figures.
3. **Ready for University Courses & Research Groups** — drop-in bilingual Academic Lab Guides ([English](references/academic-lab-guide.md) · [简体中文](references/academic-lab-guide.zh-CN.md)) + runnable zero-dependency [Beer-Lambert Monte Carlo Benchmark](examples/beer_lambert_benchmark.py) + gated [OpenMC Slab Template](examples/openmc_slab_benchmark.py).

## Covered Ecosystem at a Glance

| Engine / Domain | Official & Mature Open Tooling Indexed | AI Skills / Workflows Indexed |
|---|---|---|
| **MCNP** (LANL) | `MontePy` (INL, MIT), `mcnptools` (LANL, BSD-3), `PyMCNP` (`BSD-3-Clause-LBNL`) | `PyMCNP` native `SKILL.md`, `mcnp-skills` (candidate) |
| **PHITS** (JAEA) | `PHITS-Tools` (MPL-2.0, JOSS) | JAEA Official AI Workflow (`3.37+`, `3.371` GEM fix), `phits-ai-editor` (alpha) |
| **OpenMC / CAD & Nuclear Data** | `openmc`, `DAGMC`, `cad_to_dagmc`, `CAD_to_OpenMC`, `GEOUNED` (EUPL-1.2), `McCad` (LGPL-2.1), `neutronics_material_maker`, `NJOY21` / `ENDFtk` | `AREX-Skill` (`openmc`) |
| **Geant4 / Medical Physics** | `Geant4`, `OpenGATE` (GATE 10, Python), `OpenTOPAS` (MIT), `pyg4ometry` (GPL-3.0), `EGSnrc` (AGPL-3.0), `PENELOPE` / `penEasy` | `FUSION` (MIT Geant4 skill), `geant4_claude`, `geant4-mcp` |
| **FLUKA** (CERN/INFN) | `Flair`, `pyg4ometry` | `AutoFLUKA 2.0` (`fluka_skills/SKILL.md`) |
| **Serpent / SCALE / Academic Codes** | `serpentTools` (MIT), `SCALE/MAVRIC/KENO` (ORNL), `RMC` (Tsinghua), `SuperMC/TopMC` | Cross-engine checklist, Run Manifest & `z`-score comparison |

## Quick Start & Self-Verification (Zero External Dependencies)

```bash
# 1. Validate SKILL.md (agentskills.io), local links, catalog schema, and leak hygiene
python scripts/mc_audit.py self-check

# 2. Query offline ecosystem catalog by engine or category
python scripts/mc_audit.py catalog --engine mcnp
python scripts/mc_audit.py catalog --category medical-physics

# 3. Audit synthetic MCNP & PHITS decks, Stage 1 preflight, and Stage 6 Run Manifest
python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp
python scripts/mc_audit.py input --engine phits examples/synthetic_phits_slab.inp
python scripts/mc_audit.py preflight assets/preflight-spec.example.json
python scripts/mc_audit.py manifest assets/run-manifest.example.json

# 4. Run zero-dependency 1D Beer-Lambert benchmark & render SVG verification figure
python examples/beer_lambert_benchmark.py
python examples/render_verification_figure.py

# 5. Check OpenMC runtime & nuclear data readiness (returns PASS or honest BLOCKED)
python scripts/mc_audit.py openmc-env

# 6. Run positive synthetic + adversarial negative-case unit tests
python -m unittest discover -s tests -v
```

## Licensing & Compliance

- **Skill & auditor code**: **Apache-2.0** (see [LICENSE](LICENSE)).
- **Zero restricted binaries or data**: contains no binaries, manuals, nuclear data libraries, or confidential facility files for `MCNP`, `PHITS`, `FLUKA`, or `Serpent`. Users obtain engines through official licensed channels.
