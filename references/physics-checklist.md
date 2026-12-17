# Cross-Engine Physics & Scientific Verification Checklist

- **Version**: 0.1.0
- **Scope**: Engine-agnostic physics review, visualization requirements, statistical rigor, and cross-machine consistency

Use this checklist before declaring any Monte Carlo particle transport result scientifically acceptable. Native engine syntax stays native—this document defines **what must be verified**, not a new input language.

---

## 1. Materials, Densities & Nuclear Data

- [ ] **Fraction basis explicit**: atom fractions vs. weight fractions are unambiguous and consistent with the engine's sign convention (e.g., negative weight fraction vs. positive atom fraction in MCNP/PHITS; `ao` vs. `wo` in OpenMC).
- [ ] **Density magnitude & units verified**: mass density ($\mathrm{g/cm^3}$) vs. atom density ($\mathrm{atoms/(b\cdot cm)}$) matches engine sign/keyword rules and is strictly non-zero and physical.
- [ ] **Nuclide & thermal scattering completeness**: isotopic vs. natural elemental definitions match available nuclear data; thermal scattering tables (`S(α,β)` / `mt` / `add_s_alpha_beta`) are attached for moderators (light water, heavy water, graphite, polyethylene) when thermal neutrons matter.
- [ ] **Nuclear data & physics-model provenance**: library name/version (e.g., ENDF/B-VIII.0, JENDL-5, JEFF-3.3), temperature, and high-energy reaction models are recorded in the Run Manifest.
- [ ] **Single-collision ("broomstick") & cross-code sanity check**: for critical shielding or breeding materials, verify total macroscopic cross-sections and simplified 1D attenuation before launching expensive 3D CAD runs.
- [ ] **Known engine physics advisories checked**:
  - *Example (verified 2026-12)*: **PHITS 3.36 / 3.37** had a GEM evaporation isotropy bug affecting INCL/JQMD/JAM/Bertini angular distributions; upgrade to **PHITS 3.371+** and recalculate affected angular shielding/thin-target runs.

## 2. Geometry (`cell`, `surface`, CSG & Boundary Conditions)

- [ ] **Terminology clarity**: a bounded volumetric region is a **`cell`** (defined via Boolean combinations of `surface`s in CSG or CAD/DAGMC meshes).
- [ ] **Referential integrity**: every material ID and surface ID referenced by a cell exists and is uniquely defined; no silent dangling references.
- [ ] **Overlap & void audit**: geometry checked for unintended overlapping cells or undefined voids (e.g., lost-particle checks, native geometry plotter slices, or `openmc --geometry-debug`).
- [ ] **Outer boundary / graveyard**: transport terminates cleanly at a well-defined exterior vacuum/zero-importance region (`imp=0`, blackhole, or vacuum boundary).

## 3. Source Definition & Normalization

- [ ] **Source provenance**: energy spectrum, angular distribution, spatial profile, and particle type trace back to a cited specification or explicit synthetic benchmark.
- [ ] **Normalization factor explicit**: tallies are raw per-source-particle values unless explicitly multiplied by beam current, source emission rate ($\mathrm{s^{-1}}$), irradiation time, or reactor power; state the exact conversion chain and units.

## 4. Tally Semantics & Variance Reduction

- [ ] **Physical quantity unambiguous**: never confuse track-length flux ($\mathrm{cm^{-2}}$), surface crossing current, energy deposition ($\mathrm{MeV/g}$ or $\mathrm{Gy}$), reaction rate, and effective/ambient dose equivalent ($\mathrm{Sv}$).
- [ ] **Response / conversion functions cited**: flux-to-dose coefficients (e.g., ICRP-74 / ICRP-116) or activation response functions are versioned and cited.
- [ ] **Variance reduction sanity**: if weight windows, cell importance splitting, or biased sources are used, verify unbiased mean consistency against an analog or less-biased reference run where feasible.

## 5. Statistics, Convergence & Multi-Machine Consistency

- [ ] **Pre-defined statistical targets**: acceptable relative error ($R$) and convergence criteria are declared *before* inspecting final numbers (not loosened post-hoc).
- [ ] **Convergence beyond mean/error**: inspect relative-error decay ($R \propto 1/\sqrt{N}$), largest history scores, engine statistical checks (e.g., MCNP 10 statistical checks), and **Shannon entropy convergence** for $k$-eigenvalue / criticality problems so unconverged fission sources or rare high-weight histories do not mask errors.
- [ ] **Bounded automated retry budget**: automated self-healing loops (syntax repair or batch expansion) must enforce strict retry caps (e.g., max 3 retries) and memory/queue limits to prevent runaway HPC or token consumption.
- [ ] **Multi-machine / parallel consistency**:
  - **Configuration parity**: identical inputs, nuclear data hashes, and engine major/minor versions.
  - **Deterministic reproducibility**: identical RNG seed + identical parallel execution schedule may match closely, but **bitwise identity is NOT a universal requirement** across differing OS/compilers/MPI/OpenMP layouts.
  - **Statistical consistency**: independent runs across machines or seeds should agree within combined statistical uncertainty (e.g., $|x_1 - x_2| / \sqrt{\sigma_1^2 + \sigma_2^2}$ consistent with pre-defined $z$-score tolerance, checking for systematic bias).

## 6. Mandatory Visualization & Inspection

AI models will grow stronger, but **visual geometry & result inspection remains timeless**:
- [ ] **2D orthogonal slices** (`xy`, `xz`, `yz`) rendered directly from the *actual* transport input showing material/cell boundaries and source/detector placement.
- [ ] **3D geometry inspection** rendered from the actual model (native 3D plotter, `T-3Dshow`, VTK/ParaView, `openmc-plotter`, or CAD/pyg4ometry export) whenever complex 3D shielding/beamlines exist.
- [ ] **Quantitative tally plots** with explicit axes, units, legends, log/linear scales as appropriate, and **statistical uncertainty bands or error bars**.
- [ ] **Conceptual vs. actual labeling**: any schematic sketch not rendered from the simulation input must be explicitly labeled `CONCEPTUAL DIAGRAM — NOT RENDERED FROM INPUT`.

## 7. Independent Benchmarking & Honest Status Reporting

- [ ] **Independent reference**: validate against an analytic solution (e.g., Beer-Lambert attenuation in pure absorber), published open benchmark (e.g., SINBAD / ICSBEP where licensed), cross-code comparison, or experimental measurement—never treat a model's own unverified output as ground truth.
- [ ] **Four-state gate reporting**: mark every check `PASS`, `FAIL`, `BLOCKED` (missing engine/license/data), or `NOT-TESTED`. Exit code `0` alone is never `PASS`.
