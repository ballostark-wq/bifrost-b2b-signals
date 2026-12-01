#!/usr/bin/env python3
"""Fail-Closed Deployment Gate & 10-Part Self-Test Suite for Bifrost B2B Signal Portal.

Enforces SYSTEM_PRINCIPLES.md (v1.1):
  1. Every published content page (/datasets/* and /ai-agents/*) has >= min_rows (default 20) <tr class="data-row">.
  2. Zero retired/dead slugs (substack, act-024, 10times, grants.gov, clinicaltrials.gov, g2-scraper).
  3. Zero unmasked raw US phone numbers or unmasked personal emails inside dataset preview tables.
  4. Zero external <script src=...> tags; all JSON-LD blocks parse cleanly.
  5. Cloudflare _headers (X-Robots-Tag: noindex, nofollow on /go/*), _redirects, robots.txt, sitemap.xml, and FTC disclosure present.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import tempfile
from typing import Dict, List

ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_static_portal as builder  # noqa: E402

FORBIDDEN_DEAD_TOKENS = [
    "substack-sponsorship-leads",
    "act-024",
    "10times-events-scraper",
    "grants-gov-scraper",
    "clinicaltrials-scraper",
    "g2-scraper",
]


def verify_dist(dist_dir: pathlib.Path, min_rows: int = 20, require_all_22: bool = False) -> Dict[str, int]:
    if not dist_dir.exists():
        raise AssertionError(f"dist directory missing: {dist_dir}")

    for req_file in ["index.html", "_headers", "_redirects", "robots.txt", "sitemap.xml", "methodology/index.html", "disclosure-and-privacy/index.html"]:
        if not (dist_dir / req_file).exists():
            raise AssertionError(f"Required portal artifact missing: {req_file}")

    headers_txt = (dist_dir / "_headers").read_text(encoding="utf-8")
    if "/go/*" not in headers_txt or "noindex, nofollow" not in headers_txt:
        raise AssertionError("_headers missing '/go/*' X-Robots-Tag: noindex, nofollow rule")

    disc_txt = (dist_dir / "disclosure-and-privacy" / "index.html").read_text(encoding="utf-8")
    if "16 CFR Part 255" not in disc_txt:
        raise AssertionError("FTC 16 CFR Part 255 affiliate disclosure missing")

    dataset_pages = sorted(p for p in (dist_dir / "datasets").glob("*/index.html") if p.is_file())
    matrix_pages = sorted(p for p in (dist_dir / "ai-agents").glob("*/index.html") if p.is_file())

    if len(matrix_pages) < 4:
        raise AssertionError(f"Expected 4 AI benchmark matrix pages, found {len(matrix_pages)}")
    if require_all_22 and (len(dataset_pages) + len(matrix_pages)) < 22:
        raise AssertionError(f"--require-all-22 failed: datasets={len(dataset_pages)}, matrices={len(matrix_pages)}")

    all_html_files = list(dist_dir.rglob("*.html"))
    for html_file in all_html_files:
        text = html_file.read_text(encoding="utf-8")
        low = text.lower()
        for bad in FORBIDDEN_DEAD_TOKENS:
            if bad in low:
                raise AssertionError(f"Forbidden retired/dead token '{bad}' found in {html_file}")
        # Allow only application/ld+json script blocks
        for script_tag in re.findall(r"<script\b[^>]*>", text, flags=re.I):
            if 'application/ld+json' not in script_tag.lower():
                raise AssertionError(f"Disallowed executable <script> tag in {html_file}: {script_tag}")
        for ld_payload in re.findall(r'<script type="application/ld\\+json">(.*?)</script>', text, flags=re.S):
            parsed = json.loads(ld_payload)
            if "@context" not in parsed or "@type" not in parsed:
                raise AssertionError(f"Malformed JSON-LD in {html_file}")

    for content_page in dataset_pages + matrix_pages:
        text = content_page.read_text(encoding="utf-8")
        row_matches = re.findall(r'<tr class="data-row">', text)
        if len(row_matches) < min_rows:
            raise AssertionError(f"Thin page blocked ({len(row_matches)} < {min_rows} rows): {content_page}")

    # Dataset-specific PII masking check inside <tbody data-verified-rows="true">
    unmasked_phone_re = re.compile(r"\(\d{3}\)\s*\d{3}-\d{4}")
    unmasked_email_re = re.compile(r"[A-Za-z0-9._%+-]{2,}@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    for ds_page in dataset_pages:
        text = ds_page.read_text(encoding="utf-8")
        m_body = re.search(r'<tbody data-verified-rows="true">(.*?)</tbody>', text, flags=re.S)
        if not m_body:
            raise AssertionError(f"Missing verified tbody in {ds_page}")
        tbody = m_body.group(1)
        if unmasked_phone_re.search(tbody):
            raise AssertionError(f"Unmasked raw phone number leaked in {ds_page}")
        if unmasked_email_re.search(tbody):
            raise AssertionError(f"Unmasked email local-part leaked in {ds_page}")

    return {"dataset_pages": len(dataset_pages), "matrix_pages": len(matrix_pages), "html_files": len(all_html_files)}


def run_selftest() -> int:
    print("[1/10] Verifying pages_manifest.json (18 dataset specs) & ai_agents_benchmark_v1.json (4x20=80 rows)...")
    manifest = json.loads((ROOT_DIR / "config" / "pages_manifest.json").read_text(encoding="utf-8"))
    matrices = json.loads((ROOT_DIR / "config" / "ai_agents_benchmark_v1.json").read_text(encoding="utf-8"))
    assert len(manifest) == 18, f"Expected 18 dataset specs, got {len(manifest)}"
    assert len(matrices) == 4, f"Expected 4 AI matrices, got {len(matrices)}"
    for m in matrices:
        assert len(m["rows"]) >= 20, f"Matrix {m['slug']} has <20 rows"

    print("[2/10] Verifying mask_email & mask_phone deterministic PII protection...")
    assert builder.mask_email("sarah.jenkins@gsa.gov") == "s***@gsa.gov"
    assert builder.mask_phone("(214) 555-0192") == "(214) 555-****"

    with tempfile.TemporaryDirectory(prefix="bifrost_portal_test_") as tmp:
        tmp_path = pathlib.Path(tmp)
        snap_dir = tmp_path / "snapshots"
        dist_dir = tmp_path / "dist"
        snap_dir.mkdir(parents=True, exist_ok=True)

        print("[3/10] Generating synthetic 25-row test fixtures for all 18 dataset pages (isolated temp sandbox)...")
        for p in manifest:
            rows = []
            for i in range(1, 26):
                rows.append({
                    p["primary_key"]: f"{p['id']}-pk-{i:03d}",
                    "solicitation_number": f"47QTCK26R{i:04d}",
                    "title": f"Verified Sample Record #{i} for {p['id']}",
                    "department": "GENERAL SERVICES ADMINISTRATION",
                    "primary_naics": "541512",
                    "set_aside_code": "SBA",
                    "place_state": "VA" if i % 2 == 0 else "TX",
                    "days_until_deadline": 10 + i,
                    "awardee_name": f"ACME FEDERAL SYSTEMS {i} LLC",
                    "award_amount_usd": 250000 + (i * 15000),
                    "primary_contact_email": f"officer{i}@gsa.gov",
                    "sam_url": f"https://sam.gov/opp/test-{i:03d}/view",
                    "name": f"StartupLab {i}",
                    "batch": "W26" if i % 2 == 0 else "F25",
                    "company_domain": f"startuplab{i}.ai",
                    "team_size": 12 + i,
                    "primary_industry": "B2B",
                    "primary_founder_title": "Co-Founder & CEO",
                    "open_jobs_count": 3,
                    "one_liner": "Enterprise AI workflow infrastructure",
                    "locations": "San Francisco, CA",
                    "is_hiring": True,
                    "yc_url": f"https://www.ycombinator.com/companies/startuplab-{i}",
                    "dot_number": f"4319{i:03d}",
                    "mc_docket": f"MC168{i:03d}",
                    "legal_name": f"FREIGHT CARRIER {i} LLC",
                    "physical_city": "DALLAS",
                    "physical_state": "TX",
                    "power_units": 6 + (i % 15),
                    "total_drivers": 8 + (i % 15),
                    "bipd_insurance_on_file_usd": 1000000,
                    "phone_formatted": f"(214) 555-{1000 + i:04d}",
                    "email_address": f"dispatch{i}@carrier{i}.com",
                    "safer_url": f"https://safer.fmcsa.dot.gov/?q={i}",
                    "event_url": f"https://luma.com/event-{i}",
                    "city": "SF" if i % 2 == 0 else "NYC",
                    "start_at": "2026-12-10",
                    "venue_name": "Soma Hub",
                    "calendar_name": "AI Builders",
                    "is_free": False,
                    "is_sold_out": False,
                    "require_approval": True,
                    "ticket_price_usd": 25.0,
                    "guest_count": 120 + i,
                    "primary_host_name": f"Organizer {i}",
                    "restaurant_name": f"Venue {i}",
                    "michelin_distinction": "1 Star",
                    "booking_platform": "resy",
                    "locality": "New York",
                    "neighborhood": "Flatiron",
                    "price_tier": "$$$",
                    "target_date": "2026-12-05",
                    "open_slot_count": 4,
                    "prime_window_slot_count": 2,
                    "scarcity_rate_30d_pct": 68.5,
                    "booking_url": f"https://resy.com/cities/ny/venue-{i}",
                    "michelin_url": "https://guide.michelin.com/us/en/new-york-state/new-york/restaurants",
                    "website_url": f"https://venue{i}.example.com",
                    "phone_number": f"(212) 555-{2000 + i:04d}",
                    "company_name": f"TechCorp {i}",
                    "ats_platform": "greenhouse" if i % 3 == 0 else ("ashby" if i % 3 == 1 else "lever"),
                    "department": "Engineering",
                    "workplace_type": "remote",
                    "location_raw": "San Francisco / Remote",
                    "salary_summary": "$175K - $230K",
                    "seniority_level": "senior",
                    "hiring_signal_category": "sales_gtm_expansion" if "gtm" in p["slug"] else "ai_ml_buildout",
                    "job_url": f"https://boards.greenhouse.io/techcorp/jobs/{i}",
                })
            (snap_dir / f"{p['slug']}.json").write_text(
                json.dumps({"slug": p["slug"], "actor_id": p["actor_id"], "refreshed_at_utc": "2026-11-28T12:00:00Z", "rows": rows}),
                encoding="utf-8",
            )

        print("[4/10] Building full 22-page portal & asserting --require-all-22 passes...")
        stats = builder.build_portal(ROOT_DIR, dist_dir, snap_dir)
        assert stats["published_datasets"] == 18 and stats["published_matrices"] == 4
        res = verify_dist(dist_dir, min_rows=20, require_all_22=True)
        assert res["dataset_pages"] == 18 and res["matrix_pages"] == 4

        print("[5/10] Verifying <20 row snapshot is automatically omitted (zero thin-page leak)...")
        thin_slug = manifest[0]["slug"]
        thin_data = json.loads((snap_dir / f"{thin_slug}.json").read_text(encoding="utf-8"))
        thin_data["rows"] = thin_data["rows"][:12]
        (snap_dir / f"{thin_slug}.json").write_text(json.dumps(thin_data), encoding="utf-8")
        stats2 = builder.build_portal(ROOT_DIR, dist_dir, snap_dir)
        assert stats2["published_datasets"] == 17
        assert not (dist_dir / "datasets" / thin_slug / "index.html").exists()

        print("[6/10] Verifying verify_dist hard-blocks injected thin HTML page (<20 rows)...")
        bad_dir = dist_dir / "datasets" / thin_slug
        bad_dir.mkdir(parents=True, exist_ok=True)
        (bad_dir / "index.html").write_text('<!DOCTYPE html><html><head><script type="application/ld+json">{"@context":"x","@type":"y"}</script></head><body><tbody data-verified-rows="true"><tr class="data-row"><td>1</td></tr></tbody></body></html>', encoding="utf-8")
        blocked_thin = False
        try:
            verify_dist(dist_dir, min_rows=20)
        except AssertionError as exc:
            blocked_thin = "Thin page blocked" in str(exc)
        assert blocked_thin, "Gate failed to block <20 row page!"
        (bad_dir / "index.html").unlink()
        bad_dir.rmdir()

        print("[7/10] Verifying verify_dist hard-blocks forbidden dead slug (act-024 / substack)...")
        sample_page = next((dist_dir / "datasets").glob("*/index.html"))
        orig_html = sample_page.read_text(encoding="utf-8")
        sample_page.write_text(orig_html + "<!-- substack-sponsorship-leads -->", encoding="utf-8")
        blocked_dead = False
        try:
            verify_dist(dist_dir, min_rows=20)
        except AssertionError as exc:
            blocked_dead = "Forbidden retired/dead token" in str(exc)
        assert blocked_dead, "Gate failed to block retired substack slug!"
        sample_page.write_text(orig_html, encoding="utf-8")

        print("[8/10] Verifying verify_dist hard-blocks unmasked raw phone PII...")
        sample_page.write_text(orig_html.replace("(214) 555-****", "(214) 555-0199"), encoding="utf-8")
        # ensure replacement occurred or inject into tbody
        if "(214) 555-0199" not in sample_page.read_text(encoding="utf-8"):
            sample_page.write_text(orig_html.replace('<tbody data-verified-rows="true">', '<tbody data-verified-rows="true"><tr><td>(214) 555-0199</td></tr>'), encoding="utf-8")
        blocked_pii = False
        try:
            verify_dist(dist_dir, min_rows=20)
        except AssertionError as exc:
            blocked_pii = "Unmasked raw phone" in str(exc)
        assert blocked_pii, "Gate failed to block unmasked phone!"
        sample_page.write_text(orig_html, encoding="utf-8")

        print("[9/10] Verifying _redirects affiliate_live (Make live + clean official Instantly/Apify)...")
        redir_txt = (dist_dir / "_redirects").read_text(encoding="utf-8")
        assert "/go/make https://www.make.com/en/register?pc=bifrostsignals 302" in redir_txt
        assert "/go/instantly https://instantly.ai/pricing 302" in redir_txt
        assert "/go/apify https://apify.com/bifrost-data 302" in redir_txt
        assert "REPLACE_WITH" not in redir_txt

        print("[10/10] Verifying workflow YAML Contents API / Node 24 actions compliance...")
        wf_txt = (ROOT_DIR / ".github" / "workflows" / "build_and_deploy_pages.yml").read_text(encoding="utf-8")
        assert "actions/checkout@v5" in wf_txt and "actions/setup-python@v6" in wf_txt and "workflow_dispatch: {}" in wf_txt

    print("[ALL 10/10 SELFTESTS PASSED]")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify built static portal against SYSTEM_PRINCIPLES v1.1.")
    parser.add_argument("--dist-dir", type=str, default=str(ROOT_DIR / "dist"))
    parser.add_argument("--min-rows", type=int, default=20)
    parser.add_argument("--require-all-22", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()

    res = verify_dist(pathlib.Path(args.dist_dir), min_rows=args.min_rows, require_all_22=args.require_all_22)
    print(f"[GATE PASS] dataset_pages={res['dataset_pages']}, matrix_pages={res['matrix_pages']}, total_html={res['html_files']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
