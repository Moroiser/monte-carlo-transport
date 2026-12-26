---
name: monte-carlo-transport
description: Cross-engine Monte Carlo particle transport navigation, scientific review, and reproducible verification for MCNP, PHITS, OpenMC, Geant4, OpenGATE, OpenTOPAS, FLUKA, Serpent, and EGSnrc. Use when setting up, auditing, visualizing, benchmarking, teaching, or troubleshooting radiation transport simulations, or when locating official and community transport skills, parsers, and CAD/material tools.
license: Apache-2.0
compatibility: Zero-dependency offline reading and Python 3.10+ stdlib read-only static/manifest auditing. Transport engines and nuclear data libraries are external and require their own licenses.
metadata:
  version: "0.1.0"
  catalog_as_of: "2026-12-17"
  tagline: "AI evolves. Physics remains."
  engines: "mcnp,phits,openmc,geant4,opengate,opentopas,fluka,serpent,scale,egsnrc,penelope,rmc,supermc"
---

# Monte Carlo Transport

> **AI evolves. Physics remains.**

A vendor-neutral, cross-engine **navigation hub and scientific verification contract** for Monte Carlo particle transport simulations (**MCNP, PHITS, OpenMC, Geant4, OpenGATE, OpenTOPAS, FLUKA, Serpent, EGSnrc**).

This skill uses a **dual-path architecture**:
- **Deterministic Fast Path (`scripts/mc_audit.py`)**: zero-dependency read-only checks for `cell`/`surface`/material referential integrity, density/fraction signs, known engine physics-bug advisories, Run Manifest anti-fake-success gates, and de-identification hygiene—preventing avoidable LLM hallucinations and cutting redundant LLM calls.
- **Reasoning Slow Path (LLM + native upstream tools)**: physics modeling, geometry design, variance reduction, visualization, and scientific interpretation—without constraining capable models or replacing native upstream tools.

---

## Step 0: Environment & Capability Triage (Do This First)

Inspect the actual runtime environment before choosing a workflow. **Never infer permissions from model brand names or self-reported claims; degrade conservatively when unknown.**

Check:
1. Target physics goal (shielding, activation, criticality, fusion neutronics, medical dosimetry/BNCT, detector response, classroom teaching, or tool discovery).
2. Installed engines, exact versions, nuclear data libraries, and valid user licenses.
3. Available local tools (shell, Python, `MontePy`, `mcnptools`, `PyMCNP`, `PHITS-Tools`, `serpentTools`, `openmc`, `pyg4ometry`, `DAGMC`) and network state (online vs. offline).
4. Compute budget and data-sensitivity boundary (never upload proprietary geometry, restricted manuals, or confidential facility data to public services).

Select the operating mode dynamically:

| Mode | When to use | What to do |
|---|---|---|
| **Navigator** | Low-resource / edge / small models, offline environments, missing engine licenses, or tool discovery | Load `references/ecosystem-catalog.json` and `references/engine-guides.md`. Act as a reliable wayfinder pointing to official AI workbenches and verified upstream tools/skills. **Never fabricate run results or auto-download third-party code.** |
| **Assistant** | General agents with local file/CLI access | Load `references/physics-checklist.md`, run read-only `scripts/mc_audit.py` on inputs and manifests, delegate engine-specific parsing/execution to authorized native tools, and hand off cleanly if licenses or compute are unavailable. |
| **Expert** | Advanced reasoning models with full authorized tooling | **You are free to choose any valid native API, upstream workflow, or newer official method.** Skip prescriptive drafting steps if a superior native approach exists—**but never skip the Non-Negotiable Physics & Evidence Gates below.** |

---

## Timeless 6-Stage Standard Workflow (Never Skipped Even by Advanced Reasoning Models)

See `references/standard-workflow.md` (中文：`references/standard-workflow.zh-CN.md`). Capable models choose *how* to execute each stage, but **never skip the gates between stages**:

1. **Local Baseline Discovery & User Confirmation**: first scan authorized local files (`python scripts/mc_audit.py discover <dir>`) for existing decks, approved material cards, cell/surface baselines, CAD, and nuclear data. Never invent densities or conditions from memory—confirm canonical baselines, operating conditions, mesh density, step/energy bins, and error target (`mc_audit.py preflight <spec.json>`).
2. **Model Construction & Pre-Flight Audit**: prefer native tools (`MontePy`, `OpenMC`, `PyMCNP`, `PHITS 3.371+`, `GEOUNED`/`DAGMC`); run static checks (`mc_audit.py input`), physics-bug version checks, broomstick cross-section checks, and pin the exact input SHA-256 (anti-stale-deck discipline).
3. **Geometry Visualization Before Physics**: render actual 2D orthogonal slices + 3D views from the real input to verify zero overlaps/voids and correct source/detector placement.
4. **Pilot Run & Mesh/VR Sizing**: run a fast pilot ($10^4$–$10^5$ histories) to check lost particles, FOM ($1/(R^2 T)$), and discretization-bias vs. variance tradeoff before production compute (max 3 bounded auto-retries).
5. **Production Run, Convergence & Multi-Machine Consistency**: verify relative error, convergence checks (MCNP 10 checks, Shannon entropy for criticality), and cross-machine statistical consistency (`mc_audit.py compare`).
6. **Standardized Analysis, Visual Presentation & Adversarial Delivery**: deliver 2D/3D geometry proof, spatial field contours, 1D profiles/spectra with $1\sigma$ error bars and normalization formulas, convergence plots, and a sanitized Run Manifest (`mc_audit.py manifest`) with honest 4-state verdict (`PASS` / `FAIL` / `BLOCKED` / `NOT-TESTED`).

---

## Non-Negotiable Physics & Evidence Gates

Regardless of model capability or engine choice, every transport result must satisfy these invariants (detailed in `references/physics-checklist.md`):

1. **Materials & Densities**: verify nuclide IDs, fraction basis (atom vs. weight fraction), density sign/units, thermal scattering (`S(α,β)`), and source provenance. Never invent missing densities or silently alter approved material specs.
2. **Geometry (`cell` / `surface` / CSG / CAD)**: verify referential integrity between cells, materials, and surfaces; check for overlaps, voids, DAGMC `.h5m` watertightness, and exterior boundaries (`imp=0` / graveyard / vacuum).
3. **Source & Nuclear Data**: record exact source spectrum/geometry provenance, cross-section library name/version/temperature, and reaction-model settings. Check known version-specific physics advisories (e.g., **PHITS 3.36–3.37 GEM evaporation isotropy bug fixed in 3.371**).
4. **Tally Semantics & Normalization**: never conflate flux, crossing current, energy deposition, and dose; state units, conversion factors (e.g., ICRP flux-to-dose), and per-source-particle normalization explicitly.
5. **Statistics & Convergence**: report relative error, convergence checks (e.g., MCNP 10 statistical checks), and pre-defined acceptance tolerances. **Exit code `0`, clean syntax, or generated plots are NOT physical verification.**
6. **Mandatory Visual Verification**: inspect actual generated **2D geometry slices**, **3D geometry views** (where applicable), and **tally profiles with uncertainty bars**, labels, units, and coordinate axes. Clearly mark conceptual diagrams vs. rendered simulation geometry.
7. **Reproducibility & Cross-Machine Consistency**: emit a sanitized Run Manifest (`references/run-manifest.schema.json`). Across machines or MPI/OpenMP layouts, distinguish configuration parity, deterministic reproducibility, and **statistical consistency**—do not demand bitwise identity across differing parallel streams, and do not loosen thresholds post-hoc.
8. **Four-State Honest Reporting**: report every verification gate explicitly as `PASS`, `FAIL`, `BLOCKED`, or `NOT-TESTED`.

---

## Progressive Resource Map (Load On Demand)

- `references/standard-workflow.md` & `references/standard-workflow.zh-CN.md` — Timeless 6-stage Monte Carlo transport workflow (local baseline discovery, operating condition/mesh confirmation, pilot FOM sizing, standardized plots, adversarial delivery).
- `references/ecosystem-catalog.json` — Verified 33-entry vertical MC directory (snapshot as of **2026-12-17**, live URL & license audited) covering upstream engines, official AI workflows, community skills (`FUSION`, `PyMCNP`, `AREX-Skill`, `AutoFLUKA`), benchmarks (`PHITSBench`, `GRACE`), parsers, CAD/CSG converters, nuclear data (`NJOY21`, `ENDFtk`, `SANDY`), medical physics, and institutional codes.
- `references/engine-guides.md` — Task-to-engine selection matrix and native-first notes across major transport codes.
- `references/physics-checklist.md` — Cross-engine scientific review checklist (including broomstick tests, Shannon entropy convergence, bounded retries, and 2D/3D visual verification).
- `references/academic-lab-guide.md` & `references/academic-lab-guide.zh-CN.md` — Drop-in bilingual adoption guides and grading rubrics for university courses and research groups.
- `references/run-manifest.schema.json` — Machine-readable JSON schema for reproducible transport Run Manifests.
- `scripts/mc_audit.py` — Zero-dependency Python 3 read-only fast-path auditor (`self-check`, `catalog`, `discover`, `preflight`, `input`, `manifest`, `compare`, `openmc-env`).
- `examples/beer_lambert_benchmark.py` & `examples/openmc_slab_benchmark.py` — Zero-dependency analytic + cross-machine $z$-score benchmark and gated OpenMC slab template.
- `assets/preflight-spec.example.json` & `assets/run-manifest.example.json` — Sanitized Stage 1 confirmation and Stage 6 Run Manifest templates.

## Safety & Licensing Boundaries

- **Upstream first**: prefer official engine tools and mature open-source parsers (`MontePy`, `mcnptools`, `PHITS-Tools`, `serpentTools`, `OpenMC` Python API) over custom re-implementations.
- **No restricted redistribution**: never bundle or bypass licenses/export controls for `MCNP`, `PHITS`, `FLUKA`, `Serpent`, or restricted nuclear data libraries.
- **De-identification**: keep public outputs, manifests, and bug reports free of facility names, hostnames, local absolute paths, credentials, and confidential material/source parameters.
