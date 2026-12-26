<p align="center">
  <img src="assets/hero-banner.svg" alt="Monte Carlo Transport — AI evolves. Physics remains." width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-111827.svg?style=for-the-badge" alt="License: Apache-2.0" /></a>
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Standard-agentskills.io-0F766E.svg?style=for-the-badge" alt="AgentSkills Standard" /></a>
  <img src="https://img.shields.io/badge/Status-Active_Development-2563EB.svg?style=for-the-badge" alt="Status: Active Development" />
  <img src="https://img.shields.io/badge/Engines-13_Indexed-0284C7.svg?style=for-the-badge" alt="13 Engines Indexed" />
  <img src="https://img.shields.io/badge/Catalog-33_Verified_Tools-059669.svg?style=for-the-badge" alt="33 Live-Verified Tools" />
  <img src="https://img.shields.io/badge/Dependencies-Zero_(Python_Stdlib)-7C3AED.svg?style=for-the-badge" alt="Zero External Dependencies" />
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="#why-this-project-exists">Why This Exists</a> ·
  <a href="#architecture--timeless-6-stage-workflow">Architecture</a> ·
  <a href="#verification-showcase">Verification Showcase</a> ·
  <a href="#covered-ecosystem-at-a-glance">Ecosystem Matrix</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#academic--lab-adoption">Academic Adoption</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#citation">Citation</a>
</p>

---

**Monte Carlo Transport** is a vendor-neutral, cross-engine **Agent Skill** (`agentskills.io` compatible), **vertical ecosystem wayfinder**, and **zero-dependency scientific verification hub** for radiation and particle transport simulations across **MCNP, PHITS, OpenMC, Geant4, OpenGATE (GATE 10), OpenTOPAS, FLUKA, Serpent, SCALE, EGSnrc, PENELOPE, RMC, and SuperMC/TopMC**.

> **Core philosophy:** Foundation models will keep getting smarter, faster, and cheaper — yet **physical reality never negotiates**. Whether an engineer uses a compact local LLM or an advanced reasoning model, baseline locking, 2D/3D geometry inspection, nuclear data provenance, statistical convergence, and cross-host reproducibility remain invariant.

---

## Why This Project Exists

Today, nearly every Monte Carlo tool or AI skill on GitHub is **siloed inside a single transport code** (`MontePy` / `PyMCNP` for MCNP, `PHITS-Tools` for PHITS, `AREX-Skill` for OpenMC, `FUSION` for Geant4, `AutoFLUKA` for FLUKA, `serpentTools` for Serpent).

Meanwhile, university labs, nuclear engineers, medical physicists, and AI coding agents keep running into the **exact same silent failure mode**: an AI agent generates syntactically valid input decks, gets **exit code `0`**, and renders a smooth plot — while quietly producing **physically wrong numbers** (inverted density signs, dangling `cell`/`surface` references, conflated surface current vs. flux tallies, uninspected 2D/3D overlaps, unconverged tails, or unpatched engine physics bugs).

| Dimension | Unconstrained AI Prompting | Single-Engine Wrapper / Skill | **Monte Carlo Transport** |
|---|:---:|:---:|:---:|
| Cross-engine coverage (`13` codes) | Ad-hoc / hallucinated | Single engine only | **Unified hub across `13` engines** |
| Offline verified tool wayfinder (`33` tools) | Relies on stale memory | Narrow scope | **Timestamped catalog (`2026-12-17`)** |
| Model-adaptive routing (edge vs. flagship reasoning) | One-size-fits-all | Fixed prompt | **Dual-track Stage 0 routing** |
| Local baseline & preflight locking | Often skipped | Rarely enforced | **Mandatory Stage 1 & 2 (`mc_audit.py`)** |
| Zero-dependency static deck & tally audit | None | Heavy runtime deps | **Pure Python stdlib fast-path** |
| 2D/3D geometry + `z`-score + Run Manifest | Manual | Partial | **End-to-end 6-stage reproducible gates** |
| Bilingual university & lab ready | None | English-only | **Complete EN + 简体中文 guides** |

---

## Architecture & Timeless 6-Stage Workflow

<p align="center">
  <img src="assets/workflow-architecture.svg" alt="Model-Adaptive Entry Routing and Timeless 6-Stage Physical Verification Pipeline" width="100%" />
</p>

### Three Durable Pillars

1. **Stage 0 · Model-Adaptive Routing (Built for Both Edge & Advanced Reasoning AI)**
   - **Compact / Edge / Local LLMs**: Uses our offline-readable `references/ecosystem-catalog.json` as a reliable vertical wayfinder (so even small models without web search can discover official skills like `PHITS 3.371+ AI`, `FUSION`, `PyMCNP`, `AREX-Skill`, or `AutoFLUKA 2.0`), while offloading deterministic checks to `scripts/mc_audit.py`.
   - **Advanced Reasoning Models**: Imposes **zero artificial ceiling** on modeling creativity, CAD/CSG scripting, or variance-reduction strategy — enforcing only the physical verification invariants that never go obsolete.
2. **Timeless 6-Stage Standard Workflow ([English](references/standard-workflow.md) · [简体中文](references/standard-workflow.zh-CN.md))**
   - **Stage 1 (`discover`)**: Audit the user's own local baseline assets first (existing material cards, CSG/CAD geometry, cross-section libraries, prior validated decks) before authoring anything new.
   - **Stage 2 (`preflight`)**: Explicitly confirm operating conditions, mesh density, step/energy bins, normalization, and uncertainty targets with the researcher.
   - **Stages 3–6**: Mandatory 2D/3D geometry slice inspection, pilot FOM sizing, cross-host / multi-seed statistical `$z$`-score agreement, and SHA-256 Run Manifest + error-bar visualization.
3. **Zero-Dependency Fast-Path Auditor & Positive/Adversarial Test Suite**
   - `scripts/mc_audit.py` runs anywhere with **Python 3.9+ standard library only** (`0` third-party packages) and ships with **23 unit tests** covering synthetic valid decks, broken topology, invalid density signs, missing preflight fields, and de-identification hygiene.

---

## Verification Showcase

Every verification claim in this repository is backed by runnable code — not hand-waving prose.

<p align="center">
  <img src="assets/benchmark-verification-preview.svg" alt="Monte Carlo Transport verified Beer-Lambert attenuation and cross-machine z-score preview" width="960" />
</p>

### Deterministic Fast-Path Audit Example (`mc_audit.py`)

Running `python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp` immediately validates cell/surface/material topology and explicitly disambiguates tally physics (`F1` surface current vs. `F2`/`F4` flux):

```json
{
  "status": "PASS",
  "errors": [],
  "warnings": [],
  "info": {
    "engine": "mcnp",
    "cells": [1, 2, 3],
    "surfaces": [1, 2],
    "materials": [1],
    "tallies": ["f1:n", "f2:n", "f4:n"],
    "partial_parse": false,
    "tally_semantics": {
      "f1:n": "surface-current (particles crossing surface, NOT flux)",
      "f2:n": "surface-flux (particles/cm^2)",
      "f4:n": "cell-track-length-flux (particles/cm^2)"
    }
  }
}
```

---

## Covered Ecosystem at a Glance

> **Catalog Transparency (`catalog_as_of: 2026-12-17`)**: Every entry in [`references/ecosystem-catalog.json`](references/ecosystem-catalog.json) carries an explicit `last_checked` date, upstream URL, license, and maturity tier (`official` / `mature` / `candidate` / `alpha`). When upstream labs release newer skills or engine fixes, refresh the catalog rather than assuming static completeness.

| Engine / Domain | Official & Mature Open Tooling Indexed | AI Skills / Benchmarks Indexed |
|---|---|---|
| **MCNP** (LANL) | `MontePy` (INL, MIT), `mcnptools` (LANL, BSD-3), `PyMCNP` (`BSD-3-Clause-LBNL`) | `PyMCNP` native `SKILL.md`, `mcnp-skills` (candidate) |
| **PHITS** (JAEA) | `PHITS-Tools` (MPL-2.0, JOSS) | JAEA Official AI Workflow (`3.37+`, `3.371` GEM fix), `PHITSBench`, `phits-ai-editor` (alpha) |
| **OpenMC / CAD & Nuclear Data** | `openmc`, `DAGMC`, `cad_to_dagmc`, `CAD_to_OpenMC`, `GEOUNED` (EUPL-1.2), `McCad` (LGPL-2.1), `neutronics_material_maker`, `NJOY21`, `ENDFtk`, `SANDY` | `AREX-Skill` (`openmc`) |
| **Geant4 / Medical Physics** | `Geant4`, `OpenGATE` (GATE 10, Python), `OpenTOPAS` (MIT), `pyg4ometry` (GPL-3.0), `EGSnrc` (AGPL-3.0), `PENELOPE` / `penEasy` | `FUSION` (MIT Geant4 Skill), `GRACE`, `geant4_claude`, `geant4-mcp` |
| **FLUKA** (CERN/INFN) | `Flair`, `pyg4ometry` | `AutoFLUKA 2.0` (`fluka_skills/SKILL.md`) |
| **Serpent / SCALE / Academic Codes** | `serpentTools` (MIT), `SCALE/MAVRIC/KENO` (ORNL), `RMC` (Tsinghua), `SuperMC/TopMC` | Cross-engine checklist, Run Manifest & cross-host `z`-score comparison |

---

## Quick Start

### 1. Use as an Agent Skill (`agentskills.io`)

Point any `agentskills.io`-compatible AI coding agent (Codex, Claude Code, Antigravity, Cursor, Gemini CLI, etc.) to this repository or clone it into your skills directory:

```bash
git clone https://github.com/Moroiser/monte-carlo-transport.git
```

The agent automatically discovers [`SKILL.md`](SKILL.md) and loads reference modules on demand without bloating context windows.

### 2. Run Self-Check, Audits & Benchmarks Locally (30 Seconds, Zero External Dependencies)

```bash
# 1. Validate SKILL.md, internal links, catalog schema, and public leak hygiene
python scripts/mc_audit.py self-check

# 2. Query the offline ecosystem catalog by engine or category
python scripts/mc_audit.py catalog --engine mcnp
python scripts/mc_audit.py catalog --category medical-physics

# 3. Discover local project baselines (read-only) before modeling
python scripts/mc_audit.py discover .

# 4. Audit synthetic MCNP & PHITS decks, Stage 2 preflight, and Stage 6 Run Manifest
python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp
python scripts/mc_audit.py input --engine phits examples/synthetic_phits_slab.inp
python scripts/mc_audit.py preflight assets/preflight-spec.example.json
python scripts/mc_audit.py manifest assets/run-manifest.example.json

# 5. Run zero-dependency 1D Beer-Lambert benchmark & regenerate SVG verification figure
python examples/beer_lambert_benchmark.py
python examples/render_verification_figure.py

# 6. Check OpenMC runtime & nuclear data readiness (honest PASS or BLOCKED)
python scripts/mc_audit.py openmc-env

# 7. Run all 23 positive & adversarial negative-case unit tests
python -m unittest discover -s tests -v
```

---

## Academic & Lab Adoption

Designed to be shared directly with **nuclear engineering & medical physics faculty, graduate students, and research groups**:

- **Bilingual Adoption Playbooks**: [Academic & Research Group Guide (English)](references/academic-lab-guide.md) · [高校教学与课题组采用指南 (简体中文)](references/academic-lab-guide.zh-CN.md)
- **Complete Physics & Code Checklists**:
  - [Standard 6-Stage Workflow](references/standard-workflow.md) / [六阶段标准工作流](references/standard-workflow.zh-CN.md)
  - [Engine Selection & Version Advisories](references/engine-guides.md)
  - [Physical Verification, FOM & Cross-Host Statistics](references/physics-checklist.md)
  - [OpenMC End-to-End Slab Benchmark Template](examples/openmc_slab_benchmark.py)

<details>
<summary><strong>Explore Repository Structure</strong></summary>

```text
monte-carlo-transport/
├── SKILL.md                               # agentskills.io canonical skill entry point
├── README.md / README.zh-CN.md            # Flagship bilingual documentation
├── CHANGELOG.md                           # Iteration log
├── LICENSE                                # Apache-2.0
├── assets/
│   ├── hero-banner.svg                    # Repository hero artwork
│   ├── workflow-architecture.svg          # Stage 0 + 6-Stage pipeline diagram
│   ├── benchmark-verification-preview.svg # Analytic Beer-Lambert & z-score figure
│   ├── preflight-spec.example.json        # Stage 2 operating-condition lock template
│   └── run-manifest.example.json          # Stage 6 reproducible provenance template
├── scripts/
│   └── mc_audit.py                        # Zero-dep CLI: self-check, catalog, discover, input, preflight, manifest, openmc-env
├── references/
│   ├── ecosystem-catalog.json             # 33 live-verified tools across 13 engines (as of 2026-12-17)
│   ├── standard-workflow.md / .zh-CN.md   # Timeless 6-stage physical workflow
│   ├── engine-guides.md                   # Cross-engine selection, syntax, tally & version advisories
│   ├── physics-checklist.md               # 2D/3D inspection, 10 statistical tests & z-score protocol
│   ├── run-manifest.schema.json           # Machine-readable Run Manifest provenance schema
│   └── academic-lab-guide.md / .zh-CN.md  # University course & research group rollout guide
├── examples/
│   ├── beer_lambert_benchmark.py          # Zero-dep 1D analytic vs. MC benchmark
│   ├── render_verification_figure.py      # Reproducible SVG plot generator
│   ├── openmc_slab_benchmark.py           # Gated OpenMC verification template
│   ├── synthetic_mcnp_sphere.inp          # Clean synthetic MCNP test deck
│   ├── synthetic_phits_slab.inp           # Clean synthetic PHITS test deck
│   └── ci.github-workflow.yml             # Ready-to-enable GitHub Actions CI template
└── tests/
    └── test_mc_audit.py                   # 23 positive & adversarial negative-case unit tests
```

</details>

---

## Roadmap

This repository is actively iterating on `main` before cutting its first milestone GitHub Release:

- [x] `agentskills.io` compliant cross-engine Skill structure & Stage 0 model-adaptive routing
- [x] 33 live-verified ecosystem tools across 13 transport engines (`2026-12-17` baseline)
- [x] Zero-dependency `mc_audit.py` fast-path auditor (`discover`, `input`, `preflight`, `manifest`, `self-check`)
- [x] Runnable 1D Beer-Lambert benchmark, SVG verification plot & 23 unit tests
- [ ] Extended static parsers for OpenMC Python API, Geant4 macro (`.mac`), and FLUKA card checks
- [ ] Live OpenMC & Geant4 container benchmark CI matrix
- [ ] Community-contributed synthetic verification benchmarks (shielding, criticality, medical dosimetry)
- [ ] First curated milestone Release after multi-round real-world academic & engineering feedback

---

## Citation

If you use **Monte Carlo Transport** in coursework, research workflows, or AI-assisted simulation pipelines, you may cite it as:

```bibtex
@software{morois_monte_carlo_transport,
  title   = {Monte Carlo Transport: Cross-Engine Agent Skill and Scientific Verification Hub},
  author  = {Morois Open Science},
  year    = {2026},
  url     = {https://github.com/Moroiser/monte-carlo-transport},
  license = {Apache-2.0}
}
```

## Licensing & Compliance

- **Skill, documentation & auditor code**: **Apache-2.0** (see [LICENSE](LICENSE)).
- **Zero restricted binaries or proprietary data**: This repository ships **no** binaries, manuals, nuclear data libraries, or confidential facility files for `MCNP`, `PHITS`, `FLUKA`, or `Serpent`. Users obtain transport engines and cross-section libraries solely through official licensed channels.

---

<p align="center">
  Built with rigor by <a href="https://github.com/Moroiser"><strong>Morois</strong></a> · <em>AI evolves. Physics remains.</em>
</p>
