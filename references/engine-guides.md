# Engine Selection Matrix & Native-First Guides

- **Version**: 0.1.0
- **Principle**: **Navigation coverage ≠ verified runtime support.** Never claim execution verification for an engine unless an authorized binary, nuclear data library, and independent benchmark actually ran in the current environment.

---

## Quick Selection Matrix (Task → Primary Engines & Open Python Tooling)

| Research / Teaching Domain | Primary Engines | Mature Open Python / Geometry Tooling |
|---|---|---|
| **Shielding, Criticality & Nuclear Engineering** | `MCNP`, `OpenMC`, `PHITS`, `Serpent` | `MontePy` (MIT), `mcnptools` (BSD-3), `PyMCNP`, `neutronics_material_maker` (MIT) |
| **Fusion Neutronics & Complex CAD Geometries** | `OpenMC`, `MCNP`, `FLUKA` | `DAGMC`, `cad_to_dagmc` (MIT), `CAD_to_OpenMC`, `openmc-plotter` |
| **Medical Physics, BNCT, Proton/Ion Therapy & Imaging** | `PHITS`, `Geant4`, `OpenGATE` (GATE 10), `OpenTOPAS`, `EGSnrc` | `PHITS-Tools` (MPL-2.0), `opengate` (LGPL-3.0), `GateTools`, `OpenTOPAS` (MIT) |
| **Accelerators, Spallation & High-Energy Activation** | `FLUKA`, `PHITS`, `Geant4` | `AutoFLUKA 2.0`, `PHITS-Tools` (DCHAIN), `pyg4ometry` (GPL-3.0) |
| **Reactor Burnup & Lattice Physics** | `Serpent`, `OpenMC`, `MCNP` | `serpentTools` (MIT), `OpenMC` depletion API |
| **Detectors & Space Radiation** | `Geant4`, `PHITS`, `FLUKA` | `FUSION` Geant4 skill (MIT), `pyg4ometry`, `uproot` |
| **Classroom Teaching & Open CI Reproducibility** | `OpenMC` (MIT), `OpenGATE` / `OpenTOPAS`, `EGSnrc` | Zero export-control friction; ideal for open university courses & GitHub CI |

---

## 1. MCNP (LANL)
- **Access & Licensing**: Restricted/export-controlled via RSICC / NEA (`https://mcnp.lanl.gov/`). Never redistribute binaries, manuals, or restricted data.
- **Native-First Ecosystem**: `idaholab/MontePy` (MIT, object-oriented deck editing), `lanl/mcnptools` (BSD-3-Clause, official `mctal`/`ptrac`/weight-window bindings), `FSIBT/PyMCNP` (`BSD-3-Clause-LBNL`, native `SKILL.md` + PyVista plotting).
- **Critical Physics Pitfalls**: cell density sign (`-` mass $\mathrm{g/cm^3}$ vs. `+` atom density), checking all 10 MCNP statistical checks (not just final $R$), and distinguishing `F1` (current) vs. `F2`/`F4` (flux).

## 2. PHITS (JAEA)
- **Access & Licensing**: Registration-licensed via JAEA (`https://phits.jaea.go.jp/`).
- **Native-First Ecosystem**: **JAEA Official AI Workflow (PHITS 3.37+, arXiv:2607.11309)**, `Lindt8/PHITS-Tools` (MPL-2.0, tallies/dumps/DCHAIN), `y-ozawa039/phits-ai-editor` (community Windows alpha diff editor).
- **Critical Version Advisory**: **PHITS 3.36 / 3.37 GEM evaporation isotropy bug** — fixed in **PHITS 3.371 (2026-12-03)**; angular shielding and thin-target runs on 3.36–3.37 must be recalculated on 3.371+.
- **Critical Physics Pitfalls**: `[Material]` fraction sign consistency, `[Cell]` density sign, `[T-Track]` vs. `[T-Cross]` vs. `[T-Deposit]` units, and mandatory `[T-Gshow]` (2D) + `[T-3Dshow]` (3D) checks.

## 3. OpenMC (Open-Source Reference Standard)
- **Access & Licensing**: **MIT License** (`https://github.com/openmc-dev/openmc`). Best choice for publicly reproducible academic benchmarks and CI.
- **Native-First Ecosystem**: Official Python API, `openmc-plotter`, `svalinn/DAGMC`, `fusion-energy/cad_to_dagmc`, `fusion-energy/neutronics_material_maker`, and `VectorSpaceLab/AREX-Skill` (`openmc`).
- **Critical Physics Pitfalls**: verify `OPENMC_CROSS_SECTIONS` provenance/temperature, check `openmc --geometry-debug` for overlaps, and verify DAGMC `.h5m` watertightness.

## 4. Geant4, OpenGATE (GATE 10) & OpenTOPAS
- **Access & Licensing**: Geant4 Software License; `OpenGATE` (`LGPL-3.0`, pure Python `pip install opengate`); `OpenTOPAS` (`MIT`).
- **Native-First Ecosystem**: Official Geant4 examples, `g4edge/pyg4ometry` (GPL-3.0), `jinleiphys/FUSION` (MIT Geant4 skill + adversarial verification), `zhaozhiwen/geant4_claude` & `abhich2507/geant4-mcp` (community agent/MCP integrations).
- **Critical Physics Pitfalls**: explicit low-energy neutron physics list (`QGSP_BIC_HP` / `FTFP_BERT_HP`), production cuts, DICOM coordinate conventions in medical physics, and `CheckOverlaps()`.

## 5. FLUKA (CERN / INFN)
- **Access & Licensing**: Restricted academic/research license (`https://fluka.cern/`).
- **Native-First Ecosystem**: Official Flair GUI; `SmartLabNuclear/AutoFLUKA` (AutoFLUKA 2.0 layered skills; verify license before reusing files); `pyg4ometry`.
- **Critical Physics Pitfalls**: `DEFAULTS` presets (`PRECISIO`, `HADROTHE`), fixed/free card syntax, and `USRBIN`/`USRBDX` normalization.

## 6. Serpent (VTT)
- **Access & Licensing**: Restricted license via VTT / RSICC / NEA (`https://serpent.vtt.fi/`).
- **Native-First Ecosystem**: `CORE-GATECH-GROUP/serpent-tools` (MIT Python parser for `_res.m`, `_det0.m`, `_dep.m`).
- **Status**: Navigation & cross-engine review invariants apply; engine parser/runner verification is currently `NOT-TESTED`.

## 7. EGSnrc (NRC Canada)
- **Access & Licensing**: **AGPL-3.0** (`https://github.com/nrc-cnrc/EGSnrc`).
- **Role**: Reference open-source gold standard for medical physics coupled electron-photon dosimetry and ionization-chamber calibration benchmarks (not neutron/hadron transport).
