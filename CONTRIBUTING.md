# Contributing to Monte Carlo Transport

We welcome focused contributions that keep this vertical Monte Carlo particle transport skill accurate, vendor-neutral, and scientifically rigorous.

## High-Value Contributions

1. **Refreshing Upstream Ecosystem Entries (`references/ecosystem-catalog.json`)**:
   - When a transport vendor or research lab releases a new official AI skill, parser, CAD converter, or major version (e.g., new MCNP/PHITS/OpenMC/Geant4/FLUKA/Serpent tooling), update `ecosystem-catalog.json` with:
     - exact upstream `url`, `version_or_commit`, verified `license`, `verification_status`, `last_checked` (`YYYY-MM-DD`), honest `limitations`, and `offline_hint`;
     - bump `catalog_as_of` and `last_updated` to the verification date.
2. **Version-Specific Physics Bug Advisories**:
   - Submit officially documented physics defects (with primary vendor release notes or peer-reviewed citations) so `scripts/mc_audit.py` and `references/physics-checklist.md` warn users automatically.
3. **Open, Reproducible Benchmarks & Adversarial Tests**:
   - Add synthetic or publicly licensed analytic/OpenMC/OpenGATE/EGSnrc verification cases and negative tests proving error detection.

## Scope Boundary (Vertical Focus)

This repository serves **Monte Carlo particle transport and directly adjacent geometry/nuclear-data/dosimetry verification** only. Please do not submit unrelated general-purpose agent platforms, web dashboards, or proprietary wrappers.

## Pre-PR Checklist

```bash
python scripts/mc_audit.py self-check
python -m unittest discover -s tests -v
python examples/beer_lambert_benchmark.py
```
