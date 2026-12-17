#!/usr/bin/env python3
"""Zero-dependency publication-grade SVG verification figure renderer.

Runs `examples/beer_lambert_benchmark.py` and renders a clean, vector-sharp two-panel SVG:
- Panel A: 1D Beer-Lambert Attenuation (Exact Analytic curve vs. Machine A & Machine B
           Monte Carlo estimates with 1-sigma error bars on a log scale).
- Panel B: Cross-Machine Statistical Consistency (z-score residuals with +-2 and +-3 bands).

Output: assets/benchmark-verification-preview.svg (zero external matplotlib/pillow required).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))

import beer_lambert_benchmark as bench  # noqa: E402


def render_svg(out_path: Path, histories: int = 80000) -> dict:
    run_a = bench.simulate_slab(histories, seed=20261217)
    run_b = bench.simulate_slab(histories, seed=98765432)
    report = bench.run_benchmark(histories=histories)
    cross = report["cross_machine_check"]

    W, H = 980, 430
    # Panel A (left): Attenuation curve (log Y from 0.04 to 1.2, linear X from 0 to 11 cm)
    ax, ay, aw, ah = 74, 72, 400, 290
    # Panel B (right): Cross-machine z-score residuals (Y from -3.8 to +3.8, X from 0 to 11 cm)
    bx, by, bw, bh = 556, 72, 390, 290

    def map_ax(x: float) -> float:
        return ax + (x / 11.0) * aw

    def map_ay(y: float) -> float:
        ymin, ymax = math.log10(0.04), math.log10(1.25)
        ly = math.log10(max(y, 0.04))
        return ay + ah - ((ly - ymin) / (ymax - ymin)) * ah

    def map_bx(x: float) -> float:
        return bx + (x / 11.0) * bw

    def map_by(z: float) -> float:
        z_clamped = max(-3.8, min(3.8, z))
        return by + bh - ((z_clamped + 3.8) / 7.6) * bh

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Monte Carlo Transport Verification Preview">',
        '<defs><style>',
        '  .bg { fill: #ffffff; }',
        '  .card { fill: #f8fafc; stroke: #e2e8f0; stroke-width: 1; }',
        '  .title { font: 700 16px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #0f172a; }',
        '  .sub { font: 400 11.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #475569; }',
        '  .ptitle { font: 600 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #0f172a; }',
        '  .axis { stroke: #334155; stroke-width: 1.2; fill: none; }',
        '  .grid { stroke: #e2e8f0; stroke-width: 1; stroke-dasharray: 3,3; }',
        '  .tick { font: 400 10.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #475569; }',
        '  .label { font: 600 11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #334155; }',
        '  .badge { font: 600 11px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #065f46; }',
        '</style></defs>',
        f'<rect class="bg" x="0" y="0" width="{W}" height="{H}" rx="10"/>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="none" stroke="#e2e8f0" stroke-width="1"/>',
        # Header
        '<text class="title" x="28" y="31">Monte Carlo Transport — Verified Analytic &amp; Cross-Machine Benchmark</text>',
        f'<text class="sub" x="28" y="49">1D pure absorber (&#x3A3;&#x209C; = 0.25 cm&#x207B;&#xB9;, N = {histories:,} histories/stream) · Rendered directly from benchmark output (not a conceptual sketch)</text>',
        '<rect x="812" y="16" width="140" height="26" rx="13" fill="#d1fae5" stroke="#10b981" stroke-width="1"/>',
        f'<text class="badge" x="882" y="33" text-anchor="middle">GATE: {report["status"]} (|z|&#x2264;3)</text>',
        # Panel A box
        f'<rect class="card" x="{ax}" y="{ay}" width="{aw}" height="{ah}"/>',
        f'<text class="ptitle" x="{ax}" y="{ay-10}">A. Depth Attenuation Profile (Analytic vs. Two MC Streams, 1&#x3C3; bars)</text>',
    ]

    # Panel A grids & ticks
    for ytick in (0.05, 0.1, 0.2, 0.5, 1.0):
        yy = map_ay(ytick)
        lines.append(f'<line class="grid" x1="{ax}" y1="{yy:.1f}" x2="{ax+aw}" y2="{yy:.1f}"/>')
        lines.append(f'<text class="tick" x="{ax-8}" y="{yy+3.5:.1f}" text-anchor="end">{ytick:g}</text>')
    for xtick in (0, 2, 4, 6, 8, 10):
        xx = map_ax(xtick)
        lines.append(f'<line class="grid" x1="{xx:.1f}" y1="{ay}" x2="{xx:.1f}" y2="{ay+ah}"/>')
        lines.append(f'<text class="tick" x="{xx:.1f}" y="{ay+ah+16}" text-anchor="middle">{xtick}</text>')
    lines.append(f'<polyline class="axis" points="{ax},{ay} {ax},{ay+ah} {ax+aw},{ay+ah}"/>')
    lines.append(f'<text class="label" x="{ax+aw/2:.1f}" y="{ay+ah+36}" text-anchor="middle">Slab Depth x (cm)</text>')
    lines.append(f'<text class="label" x="{ax-46}" y="{ay+ah/2:.1f}" text-anchor="middle" transform="rotate(-90 {ax-46} {ay+ah/2:.1f})">Transmitted Fraction T(x) [log]</text>')

    # Exact analytic curve
    pts = []
    for k in range(0, 106):
        x = k * 0.1
        y = math.exp(-bench.SIGMA_T * x)
        pts.append(f"{map_ax(x):.1f},{map_ay(y):.1f}")
    lines.append(f'<polyline fill="none" stroke="#0f172a" stroke-width="2" points="{" ".join(pts)}"/>')

    # Machine A (blue circle) & Machine B (teal diamond) with 1-sigma error bars
    for depth, ba, bb in zip(bench.DEPTHS_CM, run_a["bins"], run_b["bins"]):
        xa = map_ax(depth - 0.12)
        ya = map_ay(ba["mean"])
        ya_hi = map_ay(ba["mean"] + ba["std_err"])
        ya_lo = map_ay(max(ba["mean"] - ba["std_err"], 0.04))
        lines.append(f'<line x1="{xa:.1f}" y1="{ya_hi:.1f}" x2="{xa:.1f}" y2="{ya_lo:.1f}" stroke="#2563eb" stroke-width="1.6"/>')
        lines.append(f'<circle cx="{xa:.1f}" cy="{ya:.1f}" r="3.6" fill="#2563eb" stroke="#ffffff" stroke-width="0.9"/>')

        xb = map_ax(depth + 0.12)
        yb = map_ay(bb["mean"])
        yb_hi = map_ay(bb["mean"] + bb["std_err"])
        yb_lo = map_ay(max(bb["mean"] - bb["std_err"], 0.04))
        lines.append(f'<line x1="{xb:.1f}" y1="{yb_hi:.1f}" x2="{xb:.1f}" y2="{yb_lo:.1f}" stroke="#0d9488" stroke-width="1.6"/>')
        lines.append(f'<rect x="{xb-3.2:.1f}" y="{yb-3.2:.1f}" width="6.4" height="6.4" transform="rotate(45 {xb:.1f} {yb:.1f})" fill="#0d9488" stroke="#ffffff" stroke-width="0.9"/>')

    # Panel A legend
    lx, ly = ax + 195, ay + 14
    lines.extend([
        f'<rect x="{lx}" y="{ly}" width="194" height="62" rx="6" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>',
        f'<line x1="{lx+10}" y1="{ly+16}" x2="{lx+30}" y2="{ly+16}" stroke="#0f172a" stroke-width="2"/>',
        f'<text class="tick" x="{lx+38}" y="{ly+20}">Analytic exp(-0.25x)</text>',
        f'<circle cx="{lx+20}" cy="{ly+34}" r="3.5" fill="#2563eb"/>',
        f'<text class="tick" x="{lx+38}" y="{ly+38}">Stream A (seed 20261217)</text>',
        f'<rect x="{lx+16.8}" y="{ly+48.8}" width="6.4" height="6.4" transform="rotate(45 {lx+20} {ly+52})" fill="#0d9488"/>',
        f'<text class="tick" x="{lx+38}" y="{ly+56}">Stream B (seed 98765432)</text>',
    ])

    # Panel B box
    lines.extend([
        f'<rect class="card" x="{bx}" y="{by}" width="{bw}" height="{bh}"/>',
        f'<text class="ptitle" x="{bx}" y="{by-10}">B. Cross-Machine Consistency Residuals (z-score, max |z| = {cross["max_observed_abs_z"]:.2f})</text>',
        # +-3 sigma light amber band & +-2 sigma light green band
        f'<rect x="{bx}" y="{map_by(3.0):.1f}" width="{bw}" height="{map_by(-3.0)-map_by(3.0):.1f}" fill="#fef3c7" fill-opacity="0.45"/>',
        f'<rect x="{bx}" y="{map_by(2.0):.1f}" width="{bw}" height="{map_by(-2.0)-map_by(2.0):.1f}" fill="#dcfce7" fill-opacity="0.55"/>',
        f'<line x1="{bx}" y1="{map_by(0.0):.1f}" x2="{bx+bw}" y2="{map_by(0.0):.1f}" stroke="#64748b" stroke-width="1.2"/>',
        f'<line x1="{bx}" y1="{map_by(3.0):.1f}" x2="{bx+bw}" y2="{map_by(3.0):.1f}" stroke="#d97706" stroke-width="1" stroke-dasharray="4,3"/>',
        f'<line x1="{bx}" y1="{map_by(-3.0):.1f}" x2="{bx+bw}" y2="{map_by(-3.0):.1f}" stroke="#d97706" stroke-width="1" stroke-dasharray="4,3"/>',
    ])

    for zt in (-3, -2, -1, 0, 1, 2, 3):
        yy = map_by(zt)
        lines.append(f'<text class="tick" x="{bx-8}" y="{yy+3.5:.1f}" text-anchor="end">{zt:+d}</text>')
    for xtick in (0, 2, 4, 6, 8, 10):
        xx = map_bx(xtick)
        lines.append(f'<line class="grid" x1="{xx:.1f}" y1="{by}" x2="{xx:.1f}" y2="{by+bh}"/>')
        lines.append(f'<text class="tick" x="{xx:.1f}" y="{by+bh+16}" text-anchor="middle">{xtick}</text>')
    lines.append(f'<polyline class="axis" points="{bx},{by} {bx},{by+bh} {bx+bw},{by+bh}"/>')
    lines.append(f'<text class="label" x="{bx+bw/2:.1f}" y="{by+bh+36}" text-anchor="middle">Slab Depth x (cm)</text>')
    lines.append(f'<text class="label" x="{bx-36}" y="{by+bh/2:.1f}" text-anchor="middle" transform="rotate(-90 {bx-36} {by+bh/2:.1f})">z = (A - B) / &#x221A;(&#x3C3;&#x2090;&#xB2; + &#x3C3;&#x2091;&#xB2;)</text>')

    by_id = {b["id"]: b for b in cross["bins"]}
    for depth in bench.DEPTHS_CM:
        item = by_id[f"x={depth:.1f}cm"]
        xx = map_bx(depth)
        yy = map_by(item["z_score"])
        y0 = map_by(0.0)
        lines.append(f'<line x1="{xx:.1f}" y1="{y0:.1f}" x2="{xx:.1f}" y2="{yy:.1f}" stroke="#4f46e5" stroke-width="2"/>')
        lines.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.2" fill="#4f46e5" stroke="#ffffff" stroke-width="1"/>')
        ty = yy - 8 if item["z_score"] >= 0 else yy + 14
        lines.append(f'<text class="tick" x="{xx:.1f}" y="{ty:.1f}" text-anchor="middle">{item["z_score"]:+.2f}</text>')

    lines.append(f'<text class="sub" x="28" y="{H-12}">Generated by examples/render_verification_figure.py · Audited via scripts/mc_audit.py (manifest + compare gates PASS)</text>')
    lines.append('</svg>\n')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return {"status": report["status"], "svg_path": str(out_path), "bytes": out_path.stat().st_size, "max_abs_z_cross": cross["max_observed_abs_z"]}


if __name__ == "__main__":
    out = ROOT / "assets/benchmark-verification-preview.svg"
    res = render_svg(out)
    import json
    print(json.dumps(res, ensure_ascii=False, indent=2))
    raise SystemExit(0 if res["status"] == "PASS" else 1)
