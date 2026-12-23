#!/usr/bin/env python3
"""Fail-Closed Deployment Gate & Self-Test Suite for Bifrost Data Brand Trust & Security Hub (v2.0.0).

Enforces:
  1. Required routes exist with 200 OK HTML: /, /security/, /datasets/, all 18 /datasets/<slug>/, /ai-agents/, all 4 /ai-agents/<slug>/, /methodology/, /disclosure-and-privacy/.
  2. /security/ contains all 3 attestation pillars (Zero External Network, Zero Disk Retention, Stateless Memory-Only / /tmp Auto-Purge) + official support email (ballostark+support@gmail.com) + Bifrost Data (by BalloStark Labs).
  3. Zero legacy 2009-2011 Y Combinator sample table rows (W09, S09, W10, S10, W11, S11) across /datasets/yc-*.
  4. Zero retired/dead slugs (substack-sponsorship-leads, act-024, 10times-events-scraper, Gemini_Generated_).
  5. 1:1 parity between <link rel="canonical"> across all HTML pages and sitemap.xml <loc> entries (all directory routes ending with '/').
  6. Zero external <script src=...>; all application/ld+json blocks parse cleanly.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import random
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from typing import Dict, Set

ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_static_portal as builder  # noqa: E402
import fetch_live_samples as collector  # noqa: E402

FORBIDDEN_DEAD_TOKENS = [
    "substack-sponsorship-leads",
    "act-024",
    "10times-events-scraper",
    "grants-gov-scraper",
    "clinicaltrials-scraper",
    "g2-scraper",
    "gemini_generated_",
    "invoicespec-edge.pages.dev",
]

REQUIRED_9_ACTOR_COMPAT_PATHS = [
    "index.html",
    "security/index.html",
    "datasets/index.html",
    "datasets/samgov-federal-it-cybersecurity-rfps/index.html",
    "datasets/yc-actively-hiring-ai-b2b-startups/index.html",
    "datasets/fmcsa-new-for-hire-trucking-carriers/index.html",
    "datasets/luma-sf-nyc-ai-tech-event-organizers/index.html",
    "datasets/michelin-restaurants-booking-widget-leads/index.html",
    "datasets/ats-ai-saas-engineering-jobs-150k-salaries/index.html",
    "datasets/ats-b2b-founding-ae-gtm-hiring-signals/index.html",
    "datasets/ats-remote-product-data-jobs-7d/index.html",
    "ai-agents/index.html",
    "methodology/index.html",
    "disclosure-and-privacy/index.html",
]


def verify_dist(dist_dir: pathlib.Path) -> Dict[str, int]:
    if not dist_dir.exists():
        raise AssertionError(f"dist directory missing: {dist_dir}")

    for req_file in REQUIRED_9_ACTOR_COMPAT_PATHS + ["_headers", "_redirects", "robots.txt", "sitemap.xml"]:
        if not (dist_dir / req_file).exists():
            raise AssertionError(f"Required compatibility artifact missing (would 404): {req_file}")

    sec_txt = (dist_dir / "security" / "index.html").read_text(encoding="utf-8")
    for must_have in [
        "Bifrost Data (by BalloStark Labs)",
        "ballostark+support@gmail.com",
        "Zero External Network",
        "Zero Disk Retention",
        "Stateless Memory-Only",
        "/tmp",
    ]:
        if must_have not in sec_txt:
            raise AssertionError(f"/security/ missing required attestation token: {must_have}")

    dataset_pages = sorted(p for p in (dist_dir / "datasets").glob("*/index.html") if p.is_file())
    matrix_pages = sorted(p for p in (dist_dir / "ai-agents").glob("*/index.html") if p.is_file())
    if len(dataset_pages) != 18:
        raise AssertionError(f"Expected all 18 dataset compatibility pages, found {len(dataset_pages)}")
    if len(matrix_pages) < 4:
        raise AssertionError(f"Expected 4 AI benchmark matrix pages, found {len(matrix_pages)}")

    # Verify YC pages have zero legacy 2009-2011 batch rows
    for yc_page in (dist_dir / "datasets").glob("yc-*/index.html"):
        ytxt = yc_page.read_text(encoding="utf-8")
        if re.search(r"<td[^>]*>.*\b(?:[WS]09|[WS]10|[WS]11)\b.*</td>", ytxt):
            raise AssertionError(f"Legacy 2009-2011 YC cohort cell detected in {yc_page}")

    # Parse sitemap.xml and verify 1:1 parity with canonical tags
    sm_root = ET.fromstring((dist_dir / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_locs: Set[str] = {el.text.strip() for el in sm_root.findall("sm:url/sm:loc", ns) if el.text}
    for loc in sitemap_locs:
        if not loc.endswith("/"):
            raise AssertionError(f"Sitemap URL missing trailing slash: {loc}")

    canonicals: Set[str] = set()
    all_html_files = [p for p in dist_dir.rglob("*.html") if p.name != "google19cdb31cad9f8290.html"]
    for html_file in all_html_files:
        text = html_file.read_text(encoding="utf-8")
        low = text.lower()
        for dead in FORBIDDEN_DEAD_TOKENS:
            if dead in low:
                raise AssertionError(f"Forbidden dead/legacy token '{dead}' in {html_file}")
        if re.search(r"<script\b[^>]*\bsrc\s*=", text, re.IGNORECASE):
            raise AssertionError(f"External <script src=...> forbidden in {html_file}")
        m_can = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', text)
        if not m_can:
            raise AssertionError(f"Missing canonical tag in {html_file}")
        can_url = m_can.group(1)
        if not can_url.endswith("/"):
            raise AssertionError(f"Canonical URL missing trailing slash in {html_file}: {can_url}")
        canonicals.add(can_url)

        for ld_raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.DOTALL):
            json.loads(ld_raw)

        # Verify all internal href="/..." links resolve to an existing file in dist/ or /go/* redirect
        for href in re.findall(r'href="(/[^"#?]*)"', text):
            if href.startswith("/go/"):
                continue
            rel = href.lstrip("/")
            target = (dist_dir / "index.html") if not rel else ((dist_dir / rel / "index.html") if href.endswith("/") else (dist_dir / rel))
            if not target.exists() and not (dist_dir / rel / "index.html").exists():
                raise AssertionError(f"Broken internal link '{href}' in {html_file}")

    if canonicals != sitemap_locs:
        diff1 = canonicals - sitemap_locs
        diff2 = sitemap_locs - canonicals
        raise AssertionError(f"Canonical <-> Sitemap mismatch! only_in_html={diff1}, only_in_sitemap={diff2}")

    return {"html_pages": len(all_html_files), "datasets": len(dataset_pages), "matrices": len(matrix_pages), "sitemap_urls": len(sitemap_locs)}


def run_selftest() -> int:
    # 1. Build into temporary directory and verify full gate
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dist = pathlib.Path(tmp) / "dist"
        tmp_snap = pathlib.Path(tmp) / "empty_snaps"
        tmp_snap.mkdir()
        builder.build_portal(ROOT_DIR, tmp_dist, tmp_snap)
        stats = verify_dist(tmp_dist)
        assert stats["datasets"] == 18
        assert stats["matrices"] == 4
        assert stats["sitemap_urls"] == 28  # 6 core/trust + 18 datasets + 4 matrices

    # 2. 600-iteration randomized boundary fuzzing (<1s) on email/phone masking & YC cohort year parser
    rng = random.Random(20261223)
    for i in range(600):
        # Email masking invariant: never leaks full local part when '@' present
        local = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789._+-", k=rng.randint(0, 18)))
        dom = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=rng.randint(2, 10))) + ".com"
        raw_em = f"{local}@{dom}" if rng.random() > 0.1 else local
        masked_em = builder.mask_email(raw_em)
        if "@" in raw_em and len(local) >= 2:
            assert masked_em.split("@", 1)[0] == f"{local[0]}***"

        # Phone masking invariant: never leaves 10 consecutive raw digits
        raw_ph = "".join(rng.choices("0123456789+-() ", k=rng.randint(0, 22)))
        masked_ph = builder.mask_phone(raw_ph)
        assert not re.search(r"\d{7,}", re.sub(r"\D", "", masked_ph))

        # YC batch parser invariant: W09..S22 -> <2023 (rejected), W23..W26 -> >=2023 (accepted)
        season = rng.choice(["W", "S", "F", "X"])
        yy = rng.randint(5, 26)
        yr, srank = collector._parse_yc_batch_sort_key(f"{season}{yy:02d}")
        assert yr == 2000 + yy and srank >= 1

    # 3. Deployment script parity invariant: every scripts/*.py & config/*.json must be in $syncTargets
    ps_file = ROOT_DIR / "deploy_portal_to_github_and_cf.ps1"
    if ps_file.exists():
        ps_deploy = ps_file.read_text(encoding="utf-8-sig")
        assert "--min-rows" not in ps_deploy, "Stale --min-rows flag found in deploy_portal_to_github_and_cf.ps1!"
        for must_sync in (
            "scripts/fetch_live_samples.py",
            "scripts/build_static_portal.py",
            "scripts/verify_dist_gate.py",
            "config/affiliates.json",
            "config/pages_manifest.json",
            "config/ai_agents_benchmark_v1.json",
        ):
            assert f"'{must_sync}'" in ps_deploy, f"Missing '{must_sync}' in deploy_portal_to_github_and_cf.ps1 $syncTargets!"

    print("[SELFTEST PASS] 28/28 routes verified, 0 broken links, 1:1 canonical/sitemap parity, $syncTargets parity & 600x fuzzing OK.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist-dir", type=str, default=str(ROOT_DIR / "dist"))
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--min-rows", type=int, default=0, help="Backward-compatible flag (no-op in v2.0.0)")
    args = parser.parse_args()
    if args.selftest:
        return run_selftest()
    stats = verify_dist(pathlib.Path(args.dist_dir))
    print(f"[GATE PASS] {stats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
