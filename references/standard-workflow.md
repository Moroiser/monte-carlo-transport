# Timeless 6-Stage Monte Carlo Transport Workflow

- **Version**: 0.1.0
- **Core Thesis**: Foundation models will keep improving, but **physical reality, local baseline grounding, discretization-vs-variance physics ($\text{Total Error}^2 = \text{Bias}^2(\Delta x) + \text{Variance}(N)$), and human-auditable visual/statistical evidence never become obsolete.**

AI agents are free to choose *how* to script or call native tools inside each stage—**but must not skip the scientific gates between stages.**

---

## Stage 1 · Local Baseline Discovery & User Confirmation (Do Before Drafting Anything)

**Never invent material compositions, densities, cell baselines, or operating conditions from textbook memory when the user has existing local project assets.**

1. **Discover local assets first** (within authorized directories, e.g., via `python scripts/mc_audit.py discover <dir>`):
   - Existing input decks (`.inp`, `.i`, `model.xml`, `materials.xml`, `geometry.xml`, `.fluka`, `.gdml`);
   - Approved material libraries, nuclide cards, cell/surface templates, and CAD files (`.step`, `.stp`, `.h5m`);
   - Installed nuclear data indexes (`cross_sections.xml`, ACE/ENDF directories) and prior validated runs/reports.
2. **Record baseline provenance**: map every material, cell, surface, source spectrum, and nuclear-data choice to either an **exact local file + SHA-256** or an **explicit user-approved assumption**.
3. **Mandatory Pre-Run Confirmation Gate** (validate with `mc_audit.py preflight <spec.json>`): explicitly confirm any missing or ambiguous items with the user before launching runs:
   - **Approved material & geometry baseline**: which deck/CAD revision is canonical (prevents running a stale file);
   - **Operating conditions**: particle type, beam energy/spectrum, beam current or thermal power, irradiation & cooling schedule (for activation), and boundary conditions;
   - **Discretization & mesh density**: spatial mesh resolution ($\Delta x, \Delta y, \Delta z$), energy binning/step size, time bins, and tally scoring regions;
   - **Statistical & compute budget**: pre-declared relative-error target $R$, history budget, engine version, and nuclear data library.

---

## Stage 2 · Model Construction & Pre-Flight Deterministic Audit

1. **Native-first modeling**: prefer official/mature libraries (`MontePy`, `OpenMC` Python API, `PyMCNP`, `PHITS 3.371+`, `OpenGATE`, `GEOUNED`/`DAGMC`) over fragile hand-rolled generators.
2. **Deterministic fast-path audit**: run `mc_audit.py input` (or native syntax/overlap checkers) to catch undefined material/surface IDs, density/fraction sign errors, and partial-parse hazards.
3. **Version & physics-model gate**: verify the installed engine version against known physics advisories (e.g., **PHITS 3.36–3.37 GEM evaporation bug fixed in 3.371**).
4. **Broomstick sanity check** (for critical shielding/breeding materials): verify macroscopic total cross-sections or 1D attenuation before launching expensive 3D CAD runs.
5. **Anti-stale-deck discipline**: pin the exact SHA-256 of the executed input file in the Run Manifest so an agent never accidentally executes or reports an outdated deck.

---

## Stage 3 · Geometry Visualization Before Transport

**Always inspect geometry before burning compute on physics:**
- Render at least two orthogonal **2D geometry slices** (`xy`, `xz`, `yz`) directly from the actual input (`[T-Gshow]`, MCNP plotter, `openmc-plotter`, `Flair`, `pyg4ometry`).
- Render a **3D geometry view** (`[T-3Dshow]`, VTK/ParaView, CAD/DAGMC viewer) for non-trivial 3D shielding, target stations, or detector assemblies.
- Confirm: zero unintended cell overlaps or voids, correct source placement/direction, correct tally/detector bounds, and verified exterior graveyard/vacuum termination.

---

## Stage 4 · Pilot Run, Mesh Convergence & Variance Reduction Sizing

Before production-scale compute, run a fast pilot ($10^4$–$10^5$ histories):
1. Check lost-particle rate, RAM footprint, and wall-clock scaling.
2. Monitor the **Figure of Merit**: $\text{FOM} = \frac{1}{R^2 T}$.
3. Balance the **Bias–Variance Tradeoff**:
   $$\text{Total Error}^2 = \text{Bias}^2(\Delta x, \Delta E, \Delta t) + \text{Statistical Variance}(N)$$
   - Too coarse a mesh/step smears sharp gradients (Bragg peaks, hot spots, thin shields);
   - Too fine a mesh starves voxels of tracks and explodes statistical noise unless $N$ or variance reduction (weight windows, importance splitting, MAVRIC) is increased accordingly.
4. Enforce a **bounded retry budget** (e.g., max 3 automated repair attempts) before escalating to human review.

---

## Stage 5 · Production Execution, Convergence & Multi-Machine Verification

1. Verify convergence beyond a single mean value: inspect relative error decay ($R \propto 1/\sqrt{N}$), engine statistical tests (MCNP 10 checks), largest history scores, and **Shannon entropy convergence** for $k$-eigenvalue criticality problems.
2. **Cross-machine / parallel consistency**: when comparing runs across different hosts, compilers, or MPI/OpenMP layouts, run `mc_audit.py compare <run_a.json> <run_b.json> --max-z 3.0` to verify **statistical consistency** and check for one-sided systematic bias (never demand bitwise identity across differing parallel RNG streams).

---

## Stage 6 · Standardized Analysis, Visual Presentation & Adversarial Delivery

Every completed study should deliver a clear, human-auditable evidence package:

| Deliverable | Mandatory Standards |
|---|---|
| **1. Geometry Evidence** | Actual input-rendered 2D slices + 3D view with material legend and scale/axes (any schematic sketch MUST be labeled `CONCEPTUAL DIAGRAM`). |
| **2. Spatial Field Maps** | 2D flux / dose / heating contour plots with explicit physical units, appropriate log/linear colorbar, and geometry boundary overlay. |
| **3. 1D Profiles & Spectra** | Depth/lateral attenuation curves or energy spectra with **explicit $1\sigma$ error bars/bands**, explicit normalization formula (per-source vs. scaled to current/power), and independent reference overlay. |
| **4. Convergence Diagnostics** | Relative error / FOM / Shannon entropy trend showing converged sampling. |
| **5. Audited Run Manifest & Honest Status** | Sanitized `run-manifest.json` passing `mc_audit.py manifest`, independent benchmark reference, and explicit 4-state verdict (`PASS` / `FAIL` / `BLOCKED` / `NOT-TESTED`). |
| **6. Adversarial Self-Check** | Verify the executed file hash matches the reported input, assertions actually ran, and no stale outputs or fabricated references leaked into conclusions. |
