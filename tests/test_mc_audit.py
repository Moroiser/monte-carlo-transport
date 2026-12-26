"""Synthetic positive and adversarial negative-case tests for mc_audit.py."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import mc_audit  # noqa: E402


VALID_MCNP_SPHERE = """Synthetic MCNP monoenergetic water sphere benchmark
c Cell block
1 1 -1.0 -1 imp:n=1 $ Water sphere
2 0 1 -2 imp:n=1 $ Vacuum scoring shell
3 0 2 imp:n=0 $ Exterior graveyard

c Surface block
1 so 10.0
2 so 15.0

c Data block
mode n
sdef pos=0 0 0 erg=1.0
m1 1001.80c 2.0 8016.80c 1.0
f4:n 1
nps 10000
"""

VALID_PHITS_SLAB = """[Title]
Synthetic PHITS water slab benchmark

[Parameters]
icntl = 0
maxcas = 1000
maxbch = 10

[Source]
s-type = 1
proj = neutron
e0 = 1.0
r0 = 1.0
z0 = -5.0
z1 = -5.0
dir = 1.0

[Material]
mat[1] 1H 2.0 16O 1.0

[Surface]
1 pz 0.0
2 pz 10.0
3 cz 20.0
4 so 50.0

[Cell]
100 1 -1.0 1 -2 -3
101 0 -4 (-1 : 2 : 3)
102 -1 4

[T-Track]
title = Synthetic flux check
mesh = reg
reg = 100
unit = 1

[End]
"""


class MonteCarloAuditTests(unittest.TestCase):
    def setUp(self):
        self.valid_manifest = json.loads((ROOT / "assets/run-manifest.example.json").read_text(encoding="utf-8"))

    def test_self_check_passes_skill_contract_and_hygiene(self):
        res = mc_audit.audit_self(ROOT)
        self.assertEqual(res["status"], "PASS", res)
        self.assertEqual(res["skill_name"], "monte-carlo-transport")
        self.assertEqual(res["catalog_as_of"], "2026-12-17")
        self.assertEqual(res["errors"], [])

    def test_offline_catalog_covers_all_target_engines(self):
        for eng in (
            "mcnp", "phits", "openmc", "geant4", "opengate", "opentopas",
            "fluka", "serpent", "scale", "egsnrc", "penelope", "rmc", "supermc",
        ):
            with self.subTest(engine=eng):
                res = mc_audit.query_catalog(eng, root=ROOT)
                self.assertEqual(res["status"], "PASS")
                self.assertEqual(res["catalog_as_of"], "2026-12-17")
                self.assertGreaterEqual(res["count"], 1)
        med = mc_audit.query_catalog(category="medical-physics", root=ROOT)
        self.assertGreaterEqual(med["count"], 4)
        cad = mc_audit.query_catalog(category="cad-geometry", root=ROOT)
        self.assertGreaterEqual(cad["count"], 5)
        nd = mc_audit.query_catalog(category="nuclear-data", root=ROOT)
        self.assertGreaterEqual(nd["count"], 1)

    def test_mcnp_clean_synthetic_input_passes(self):
        res = mc_audit.audit_mcnp_input(VALID_MCNP_SPHERE)
        self.assertEqual(res["status"], "PASS", res)
        self.assertEqual(res["info"]["cells"], [1, 2, 3])
        self.assertEqual(res["info"]["surfaces"], [1, 2])
        self.assertEqual(res["info"]["materials"], [1])

    def test_mcnp_negative_undefined_material_surface_and_zero_density_fail(self):
        broken = """Broken MCNP negative fixture
1 99 0.0 -1 -404 imp:n=1
2 0 1 imp:n=0

1 so 10.0

m1 1001.80c 2.0 8016.80c -0.5
"""
        res = mc_audit.audit_mcnp_input(broken)
        self.assertEqual(res["status"], "FAIL")
        joined = "\n".join(res["errors"])
        self.assertIn("undefined material ID m99", joined)
        self.assertIn("zero density", joined)
        self.assertIn("undefined surface ID 404", joined)
        self.assertIn("mixes positive (atom) and negative (weight)", joined)

    def test_mcnp_partial_parse_never_silently_passes(self):
        partial = VALID_MCNP_SPHERE.replace("2 0 1 -2 imp:n=1", "2 0 #1 -2 imp:n=1")
        res = mc_audit.audit_mcnp_input(partial)
        self.assertEqual(res["status"], "BLOCKED")
        self.assertTrue(res["info"]["partial_parse"])

    def test_phits_clean_synthetic_input_passes(self):
        res = mc_audit.audit_phits_input(VALID_PHITS_SLAB)
        self.assertEqual(res["status"], "PASS", res)
        self.assertEqual(res["info"]["materials"], [1])
        self.assertEqual(res["info"]["surfaces"], [1, 2, 3, 4])
        self.assertEqual(res["info"]["cells"], [100, 101, 102])

    def test_phits_negative_undefined_refs_and_mixed_fractions_fail(self):
        broken = """[Material]
mat[1] 1H 2.0 16O -0.8

[Surface]
1 pz 0.0

[Cell]
10 7 -1.0 -1 99
"""
        res = mc_audit.audit_phits_input(broken)
        self.assertEqual(res["status"], "FAIL")
        joined = "\n".join(res["errors"])
        self.assertIn("mixes positive (atom) and negative (weight)", joined)
        self.assertIn("undefined material mat[7]", joined)
        self.assertIn("undefined surface ID 99", joined)

    def test_phits_unknown_section_blocks_instead_of_silent_pass(self):
        unknown_sec = VALID_PHITS_SLAB + "\n[Experimental Custom Section]\nfoo = 1\n"
        res = mc_audit.audit_phits_input(unknown_sec)
        self.assertEqual(res["status"], "BLOCKED")
        self.assertTrue(res["info"]["partial_parse"])

    def test_manifest_valid_example_passes(self):
        res = mc_audit.audit_manifest(self.valid_manifest)
        self.assertEqual(res["status"], "PASS", res)

    def test_manifest_rejects_phits_337_known_gem_bug(self):
        bad = copy.deepcopy(self.valid_manifest)
        bad["engine"]["name"] = "phits"
        bad["engine"]["version"] = "3.37"
        res = mc_audit.audit_manifest(bad)
        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(any("GEM evaporation" in a for a in res["advisories"]))

    def test_manifest_anti_fake_success_blocks_unverified_pass(self):
        bad = copy.deepcopy(self.valid_manifest)
        bad["execution"]["exit_code"] = 0
        bad["statistics"]["max_observed_rel_error"] = 0.22
        bad["visualization"]["geometry_2d_checked"] = False
        bad["verification"]["benchmark_reference"] = "none"
        bad["verification"]["overall_status"] = "PASS"
        res = mc_audit.audit_manifest(bad)
        self.assertEqual(res["status"], "FAIL")
        joined = "\n".join(res["errors"])
        self.assertIn("exceeds target_rel_error", joined)
        self.assertIn("2D geometry slice", joined)
        self.assertIn("benchmark_reference", joined)

    def test_manifest_detects_deidentification_leaks(self):
        bad = copy.deepcopy(self.valid_manifest)
        bad["verification"]["notes"] = "Copied from " + "C:\\" + "Users\\alice\\secret\\deck.inp on 192.168.10.5"
        res = mc_audit.audit_manifest(bad)
        self.assertEqual(res["status"], "FAIL")
        joined = "\n".join(res["errors"])
        self.assertIn("windows_user_path", joined)
        self.assertIn("private_ipv4", joined)

    def test_cross_machine_compare_passes_statistically_consistent_runs(self):
        run_a = {"bins": [{"id": "b1", "mean": 0.500, "std_err": 0.010}, {"id": "b2", "mean": 0.250, "std_err": 0.008}]}
        run_b = {"bins": [{"id": "b1", "mean": 0.512, "std_err": 0.010}, {"id": "b2", "mean": 0.244, "std_err": 0.008}]}
        res = mc_audit.compare_runs(run_a, run_b, max_z=3.0)
        self.assertEqual(res["status"], "PASS", res)
        self.assertLess(res["max_observed_abs_z"], 1.5)

    def test_cross_machine_compare_fails_divergent_or_mismatched_runs(self):
        run_a = {"bins": [{"id": "b1", "mean": 0.500, "std_err": 0.005}]}
        run_b = {"bins": [{"id": "b1", "mean": 0.540, "std_err": 0.005}]}
        res = mc_audit.compare_runs(run_a, run_b, max_z=3.0)
        self.assertEqual(res["status"], "FAIL")
        self.assertGreater(res["max_observed_abs_z"], 5.0)

        mismatch = mc_audit.compare_runs(run_a, {"bins": [{"id": "b9", "mean": 0.500, "std_err": 0.005}]})
        self.assertEqual(mismatch["status"], "FAIL")

    def test_cross_machine_compare_warns_on_systematic_one_sided_shift(self):
        run_a = {"bins": [{"id": f"b{i}", "mean": 1.005, "std_err": 0.010} for i in range(6)]}
        run_b = {"bins": [{"id": f"b{i}", "mean": 1.000, "std_err": 0.010} for i in range(6)]}
        res = mc_audit.compare_runs(run_a, run_b, max_z=3.0)
        self.assertEqual(res["status"], "PASS")
        self.assertTrue(any("same direction" in w for w in res["warnings"]))

    def test_openmc_env_gate_reports_blocked_when_cross_sections_missing(self):
        res = mc_audit.check_openmc_env(env={})
        self.assertEqual(res["status"], "BLOCKED")
        self.assertFalse(res["nuclear_data_ready"])

    def test_beer_lambert_end_to_end_benchmark_passes(self):
        sys.path.insert(0, str(ROOT / "examples"))
        import beer_lambert_benchmark  # noqa: E402

        report = beer_lambert_benchmark.run_benchmark(histories=40000)
        self.assertEqual(report["status"], "PASS", report)
        self.assertLessEqual(report["max_abs_z_vs_analytic"], 3.0)
        self.assertEqual(report["cross_machine_check"]["status"], "PASS")
        self.assertEqual(report["manifest_audit"]["status"], "PASS")

    def test_discover_workspace_finds_synthetic_mc_assets_with_hashes(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "baseline.inp").write_text(VALID_PHITS_SLAB, encoding="utf-8")
            (t / "model.xml").write_text("<model/>", encoding="utf-8")
            (t / "shield.step").write_text("ISO-10303-21;", encoding="utf-8")
            (t / "notes.txt").write_text("ignore me", encoding="utf-8")
            res = mc_audit.discover_workspace(t)
            self.assertEqual(res["status"], "PASS")
            self.assertEqual(res["asset_count"], 3)
            kinds = {a["kind"] for a in res["assets"]}
            self.assertEqual(kinds, {"input_deck", "openmc_xml", "cad_or_mesh"})
            for a in res["assets"]:
                self.assertEqual(len(a["sha256"]), 64)

    def test_preflight_example_passes_and_unconfirmed_blocks(self):
        spec = json.loads((ROOT / "assets/preflight-spec.example.json").read_text(encoding="utf-8"))
        res = mc_audit.audit_preflight(spec)
        self.assertEqual(res["status"], "PASS", res)

        unconfirmed = copy.deepcopy(spec)
        unconfirmed["user_confirmed"] = False
        res_u = mc_audit.audit_preflight(unconfirmed)
        self.assertEqual(res_u["status"], "BLOCKED")

        bad_ver = copy.deepcopy(spec)
        bad_ver["compute_plan"]["engine_version"] = "3.37"
        res_v = mc_audit.audit_preflight(bad_ver)
        self.assertEqual(res_v["status"], "FAIL")
        self.assertTrue(any("GEM evaporation" in a for a in res_v["advisories"]))

        missing_mesh = copy.deepcopy(spec)
        missing_mesh["mesh_and_binning"]["spatial_mesh"] = ""
        res_m = mc_audit.audit_preflight(missing_mesh)
        self.assertEqual(res_m["status"], "FAIL")

    def test_catalog_contains_latest_2026_vertical_references(self):
        res = mc_audit.query_catalog(root=ROOT)
        self.assertEqual(res["count"], 33)
        names = {e["name"] for e in res["entries"]}
        for expected in ("PHITSBench (arXiv:2607.09789)", "GRACE (arXiv:2602.15039)", "SANDY (Nuclear Data Perturbation & Sensitivity)"):
            self.assertIn(expected, names)
        for entry in res["entries"]:
            self.assertNotIn("UNVERIFIED", entry["license"], f"Unverified license left in {entry['name']}")

    def test_showcase_mcnp_and_phits_decks_pass_with_tally_semantics(self):
        mcnp_res = mc_audit.audit_mcnp_input((ROOT / "examples/synthetic_mcnp_sphere.inp").read_text(encoding="utf-8"))
        self.assertEqual(mcnp_res["status"], "PASS", mcnp_res)
        self.assertEqual(mcnp_res["warnings"], [])
        self.assertIn("surface-current", mcnp_res["info"]["tally_semantics"]["f1:n"])
        self.assertIn("cell-track-length-flux", mcnp_res["info"]["tally_semantics"]["f4:n"])

        phits_res = mc_audit.audit_phits_input((ROOT / "examples/synthetic_phits_slab.inp").read_text(encoding="utf-8"))
        self.assertEqual(phits_res["status"], "PASS", phits_res)
        self.assertEqual(phits_res["warnings"], [])
        self.assertEqual(phits_res["info"]["tally_semantics"]["t-track"], "track-length-flux")
        self.assertEqual(phits_res["info"]["tally_semantics"]["t-cross"], "surface-crossing-current-or-flux")

    def test_missing_graveyard_and_ambiguous_tcross_emit_warnings(self):
        no_graveyard_mcnp = VALID_MCNP_SPHERE.replace("3 0 2 imp:n=0 $ Exterior graveyard\n", "")
        res_m = mc_audit.audit_mcnp_input(no_graveyard_mcnp)
        self.assertTrue(any("graveyard" in w for w in res_m["warnings"]))

        ambig_phits = VALID_PHITS_SLAB.replace("102 -1 4", "102 0 4") + "\n[T-Cross]\nmesh = reg\nreg = 1\n"
        res_p = mc_audit.audit_phits_input(ambig_phits)
        self.assertTrue(any("graveyard" in w for w in res_p["warnings"]))
        self.assertTrue(any("output = current|flux" in w for w in res_p["warnings"]))
        self.assertTrue(any("unit =" in w for w in res_p["warnings"]))

    def test_svg_verification_figure_renders_cleanly(self):
        import tempfile

        sys.path.insert(0, str(ROOT / "examples"))
        import render_verification_figure as rvf  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            svg_file = Path(tmp) / "preview.svg"
            res = rvf.render_svg(svg_file, histories=20000)
            self.assertEqual(res["status"], "PASS")
            txt = svg_file.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("<svg "))
            self.assertIn("Analytic exp(-0.25x)", txt)
            self.assertIn("Cross-Machine Consistency Residuals", txt)


if __name__ == "__main__":
    unittest.main()
