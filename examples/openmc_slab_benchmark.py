#!/usr/bin/env python3
"""OpenMC 1D shielding slab benchmark template with honest BLOCKED environment gating.

Never fakes PASS or crashes cryptically when OpenMC or OPENMC_CROSS_SECTIONS is absent:
runs mc_audit.check_openmc_env() first and reports BLOCKED cleanly if prerequisites are missing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import mc_audit  # noqa: E402


def main() -> int:
    env_gate = mc_audit.check_openmc_env()
    if env_gate["status"] != "PASS":
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "OpenMC runtime or nuclear data prerequisites are missing in this environment.",
            "environment_gate": env_gate,
            "next_steps": [
                "Install OpenMC (MIT): https://docs.openmc.org/",
                "Download an open HDF5 nuclear data library (e.g., ENDF/B-VIII.0) and export OPENMC_CROSS_SECTIONS.",
                "Re-run this script to build a 10 cm light-water slab with openmc --geometry-debug and 2D slice plots.",
            ],
        }, ensure_ascii=False, indent=2))
        return 2

    import openmc  # type: ignore  # pragma: no cover

    water = openmc.Material(name="light_water")
    water.set_density("g/cm3", 1.0)
    water.add_nuclide("H1", 2.0, "ao")
    water.add_nuclide("O16", 1.0, "ao")
    water.add_s_alpha_beta("c_H_in_H2O")
    materials = openmc.Materials([water])

    z_min = openmc.ZPlane(z0=0.0, boundary_type="vacuum")
    z_max = openmc.ZPlane(z0=10.0, boundary_type="vacuum")
    r_cyl = openmc.ZCylinder(r=20.0, boundary_type="vacuum")

    slab_cell = openmc.Cell(name="water_slab", fill=water, region=+z_min & -z_max & -r_cyl)
    geometry = openmc.Geometry([slab_cell])

    source = openmc.IndependentSource()
    source.space = openmc.stats.Point((0.0, 0.0, 0.001))
    source.angle = openmc.stats.Monodirectional((0.0, 0.0, 1.0))
    source.energy = openmc.stats.Discrete([1.0e6], [1.0])

    settings = openmc.Settings()
    settings.run_mode = "fixed source"
    settings.batches = 20
    settings.particles = 5000
    settings.seed = 20261217
    settings.source = source

    tally = openmc.Tally(name="slab_flux")
    tally.filters = [openmc.CellFilter(slab_cell)]
    tally.scores = ["flux"]
    tallies = openmc.Tallies([tally])

    model = openmc.Model(geometry=geometry, materials=materials, settings=settings, tallies=tallies)
    model.export_to_model_xml()
    print(json.dumps({
        "status": "PASS",
        "message": "Exported model.xml cleanly. Next: run `openmc --geometry-debug`, inspect 2D slices, run transport, and validate Run Manifest.",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
