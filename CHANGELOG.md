# Changelog

All notable changes to `monte-carlo-transport` are documented in this file. This project follows [Semantic Versioning](https://semver.org/).

## 0.1.0 (2026-12-17)

Initial public release of **Monte Carlo Transport** (`agentskills.io` compatible, Apache-2.0).

### Included in `v0.1.0`
- **Cross-Engine Agent Skill (`SKILL.md`)**: environment-driven progressive routing (`Navigator` / `Assistant` / `Expert`) supporting edge/small models offline without constraining frontier models.
- **Timeless 6-Stage Standard Workflow (`references/standard-workflow.md`, `references/standard-workflow.zh-CN.md`)**: local baseline discovery & user confirmation (operating conditions, mesh density, step/energy binning, approved material/cell baselines), pre-flight audit, 2D/3D geometry visualization before transport, pilot FOM sizing, convergence & cross-machine consistency, and standardized visual/statistical delivery.
- **Verified Vertical Ecosystem Catalog (`references/ecosystem-catalog.json`)**: 33 live-checked tools, official AI workflows, community skills, Python parsers, CAD/CSG converters, nuclear data libraries, and medical-physics frameworks across 13 engines (`MCNP`, `PHITS`, `OpenMC`, `Geant4`, `OpenGATE`, `OpenTOPAS`, `FLUKA`, `Serpent`, `SCALE`, `EGSnrc`, `PENELOPE`, `RMC`, `SuperMC`), clearly dated `catalog_as_of: 2026-12-17`.
- **Zero-Dependency Fast-Path Auditor (`scripts/mc_audit.py`)**: read-only `self-check`, `catalog`, `discover`, `preflight`, `input` (MCNP/PHITS static & tally-semantics checks), `manifest` (anti-fake-success + PHITS 3.36–3.37 GEM physics bug advisory + leak scan), `compare` (cross-machine $z$-score consistency), and `openmc-env` readiness gate.
- **Bilingual University Teaching & Lab Adoption Guides (`references/academic-lab-guide.md`, `references/academic-lab-guide.zh-CN.md`)** and de-identified synthetic showcase decks (`examples/synthetic_mcnp_sphere.inp`, `examples/synthetic_phits_slab.inp`).
- **Runnable Zero-Dependency Verification Benchmark & CI Template**: 1D Beer-Lambert analytic + two-stream cross-machine benchmark (`examples/beer_lambert_benchmark.py`), vector SVG figure renderer (`examples/render_verification_figure.py` -> `assets/benchmark-verification-preview.svg`), gated OpenMC template (`examples/openmc_slab_benchmark.py`), 23 unit/adversarial tests (`tests/test_mc_audit.py`), and Ubuntu/Windows GitHub Actions CI template (`examples/ci.github-workflow.yml`).
