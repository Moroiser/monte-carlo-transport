# Academic Teaching & Research Group Adoption Guide

- **Version**: 0.1.0
- **Audience**: University faculty, nuclear/medical-physics lab advisors, graduate students, and peer reviewers

AI coding agents make drafting Monte Carlo inputs dramatically faster—but they also make it trivially easy to generate **plausible-looking, physically wrong numbers** with exit code `0`. This guide turns `monte-carlo-transport` into a drop-in **quality and academic-integrity contract** for coursework, theses, and research papers.

---

## 1. The Minimum Deliverable Package (What Students / Researchers Must Submit)

Whenever AI assistance is used to construct, modify, or analyze a particle transport simulation, require **five verifiable artifacts** alongside the report:

1. **Sanitized Run Manifest (`run-manifest.json`)**: validated cleanly with `python scripts/mc_audit.py manifest <file>` (recording exact engine version, nuclear data library/version, input SHA-256 hash, RNG seed, history count, parallel mode, and pre-declared relative-error target).
2. **Fast-Path Static Audit Output**: read-only `mc_audit.py input` (or native `MontePy` / `PyMCNP` / `openmc --geometry-debug` check) confirming zero undefined materials/surfaces, valid density signs, and zero silent partial-parse failures.
3. **Actual Rendered Geometry Evidence**: at least two orthogonal **2D geometry slices** plus a **3D view** (for non-trivial 3D models) rendered directly from the submitted input—never hand-drawn schematics masquerading as simulation geometry.
4. **Quantitative Tally Plots with Uncertainty**: labeled axes, physical units, explicit normalization factor (raw per-source vs. scaled to beam current / reactor power), and visible statistical error bars.
5. **Independent Verification Basis**: at least one comparison against an analytic limit (e.g., Beer-Lambert attenuation, 1/$r^2$ vacuum point-source falloff), published benchmark (e.g., SINBAD / ICSBEP where licensed), cross-code check (e.g., OpenMC vs. PHITS/MCNP), or experimental measurement.

---

## 2. Classroom & Lab Grading Rubric (Anti-Hallucination Checklist)

| Gate | Automatic Red Flag (`FAIL` / `BLOCKED`) |
|---|---|
| **Exit-Code Illusion** | Claiming `PASS` solely because the solver exited with code `0` without checking relative error, convergence, or lost particles. |
| **Unpatched Physics Bugs** | Reporting angular shielding or thin-target results from known-defective versions (e.g., PHITS 3.36/3.37 prior to the 3.371 GEM fix). |
| **Unit / Quantity Confusion** | Confusing surface current (`F1`/`T-Cross`) with cell track-length flux (`F4`/`T-Track`), or omitting flux-to-dose conversion citations. |
| **Missing Geometry Proof** | Submitting tally numbers without verifying 2D slices for overlaps, voids, or misplaced sources/detectors. |
| **Post-Hoc Threshold Moving** | Loosening the statistical error tolerance after seeing an unconverged run, or hiding high-variance bins. |
| **License / Confidentiality Violation** | Uploading restricted manuals, export-controlled binaries, or proprietary clinical/facility CAD models to public AI services or public GitHub repos. |

---

## 3. Recommended Open-Source Classroom Stack (Zero Export-Control Friction)

For university courses where students install software on personal laptops or run GitHub Actions CI:
- **Reactor / Neutronics / Shielding**: `OpenMC` (MIT) + `neutronics_material_maker` (MIT) + `cad_to_dagmc` (MIT) + `monte-carlo-transport`.
- **Medical Physics / Radiotherapy / Imaging**: `OpenGATE` (GATE 10, LGPL-3.0) or `OpenTOPAS` (MIT) or `EGSnrc` (AGPL-3.0) + `monte-carlo-transport`.
- **Licensed Research Labs**: pair `monte-carlo-transport` with licensed `PHITS 3.371+` (`PHITS-Tools`), `MCNP` (`MontePy` / `mcnptools` / `PyMCNP`), `FLUKA` (`Flair` / `AutoFLUKA`), or `Serpent` (`serpentTools`).
