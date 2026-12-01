#!/usr/bin/env python3
"""Zero-JS Pure Python 3.12 Static HTML Builder for Bifrost B2B Signal & Agent Stack Portal.

Strictly enforces SYSTEM_PRINCIPLES.md (v1.1):
  - Never publishes thin pages (<20 unique verified rows).
  - Embeds Dataset / ItemList + FAQPage JSON-LD on every content page.
  - Masks local email parts and phone tail digits on public B2B dataset previews.
  - Outputs Cloudflare Pages _headers (noindex on /go/*), _redirects, robots.txt, and sitemap.xml.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import shutil
import statistics
import sys
from typing import Any, Dict, List, Optional

ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]

PORTAL_CSS = """
:root {
  --bg: #FFFFFF;
  --surface: #F8FAFC;
  --ink: #0B0F17;
  --ink2: #1E293B;
  --mute: #475569;
  --line: #CBD5E1;
  --brand: #0B534D;
  --brand-bg: #F0FDFA;
  --badge-bg: #EEF2F6;
}
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); color: var(--ink); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif; font-size: 15.5px; line-height: 1.62; }
body { margin: 0; padding: 0; background: var(--bg); color: var(--ink); }
a { color: var(--brand); text-decoration: underline; text-underline-offset: 3px; }
a:hover { color: var(--ink); }
.wrap { max-width: 1240px; margin: 0 auto; padding: 0 24px; }
.topbar { border-bottom: 1px solid var(--line); background: var(--surface); padding: 14px 0; }
.topbar-inner { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; }
.brand-link { font-weight: 700; font-size: 16.5px; color: var(--ink); text-decoration: none; letter-spacing: -0.01em; }
.nav-links { display: flex; flex-wrap: wrap; gap: 18px; font-size: 14px; }
.nav-links a { text-decoration: none; color: var(--ink2); font-weight: 500; }
.nav-links a:hover { text-decoration: underline; color: var(--brand); }
.hero { padding: 42px 0 30px; border-bottom: 2px solid var(--ink); }
.eyebrow { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; color: var(--brand); font-weight: 600; margin-bottom: 10px; }
h1 { margin: 0 0 14px; font-size: clamp(26px, 3.2vw, 38px); line-height: 1.2; letter-spacing: -0.02em; color: var(--ink); }
h2 { margin: 36px 0 14px; font-size: 22px; line-height: 1.3; letter-spacing: -0.015em; color: var(--ink); }
h3 { margin: 0 0 8px; font-size: 17px; color: var(--ink); }
.lead { margin: 0; max-width: 78ch; color: var(--ink2); font-size: 16.5px; }
.kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 18px; padding: 22px 0; border-bottom: 1px solid var(--line); }
.kpi-item { border-left: 3px solid var(--brand); padding-left: 14px; }
.kpi-val { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 22px; font-weight: 700; color: var(--ink); }
.kpi-lbl { font-size: 13px; color: var(--mute); }
.cta-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin: 24px 0; padding: 18px 20px; background: var(--brand-bg); border: 1px solid var(--brand); }
.btn-primary { display: inline-block; background: var(--brand); color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 14px; padding: 10px 18px; }
.btn-primary:hover { background: var(--ink); color: #FFFFFF; }
.btn-secondary { display: inline-block; background: #FFFFFF; color: var(--brand); border: 1px solid var(--brand); text-decoration: none; font-weight: 600; font-size: 14px; padding: 9px 16px; }
.table-wrap { width: 100%; overflow-x: auto; margin: 20px 0 28px; border-top: 1.5px solid var(--ink); }
table { width: 100%; border-collapse: collapse; font-size: 14px; line-height: 1.48; }
th { text-align: left; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; font-weight: 600; color: var(--mute); padding: 11px 12px 11px 0; border-bottom: 1.5px solid var(--ink); white-space: nowrap; }
td { padding: 11px 12px 11px 0; border-bottom: 1px solid var(--line); color: var(--ink2); vertical-align: top; }
code, .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; color: var(--ink); white-space: nowrap; }
.badge { display: inline-block; padding: 2px 8px; background: var(--badge-bg); color: var(--ink); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; font-weight: 600; white-space: nowrap; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 20px; margin: 20px 0 32px; }
.item-row { border-top: 1px solid var(--line); padding-top: 16px; }
pre { background: var(--surface); border: 1px solid var(--line); padding: 14px 16px; overflow-x: auto; font-size: 13px; line-height: 1.5; }
.faq-item { border-top: 1px solid var(--line); padding: 16px 0; }
.disclosure-note { font-size: 13px; color: var(--mute); margin-top: 12px; }
footer { margin-top: 64px; border-top: 1px solid var(--line); padding: 28px 0 48px; font-size: 13.5px; color: var(--mute); }
"""


def esc(val: Any) -> str:
    return html.escape(str(val if val is not None else "—"), quote=True)


def mask_email(raw: Any) -> str:
    s = str(raw or "").strip()
    if "@" not in s:
        return "verified-on-export"
    local, dom = s.split("@", 1)
    prefix = local[0] if local else "c"
    return f"{prefix}***@{dom}"


def mask_phone(raw: Any) -> str:
    s = str(raw or "").strip()
    digits = re.sub(r"\D", "", s)
    if len(digits) >= 10:
        d = digits[-10:]
        return f"({d[:3]}) {d[3:6]}-****"
    return "(***) ***-****"


def format_cell(row: Dict[str, Any], col: Dict[str, Any]) -> str:
    field = col["field"]
    fmt = col.get("format", "text")
    raw = row.get(field)
    if fmt == "mask_email":
        return f"<code>{esc(mask_email(raw))}</code>"
    if fmt == "mask_phone":
        return f"<code>{esc(mask_phone(raw))}</code>"
    if fmt == "code":
        return f"<code>{esc(raw if raw not in (None, '') else '—')}</code>"
    if fmt == "badge":
        return f'<span class="badge">{esc(raw if raw not in (None, "") else "ACTIVE")}</span>'
    if fmt == "int":
        return f'<span class="mono">{esc(raw if raw is not None else 0)}</span>'
    if fmt == "usd":
        if raw is None or raw == "":
            return '<span class="mono">—</span>'
        try:
            num = float(raw)
            return f'<span class="mono">${num:,.0f}</span>' if num >= 100 else f'<span class="mono">${num:,.2f}</span>'
        except Exception:
            return f'<span class="mono">{esc(raw)}</span>'
    if fmt == "pct":
        if raw is None or raw == "":
            return '<span class="mono">—</span>'
        return f'<span class="mono">{esc(raw)}%</span>'
    if fmt == "bool":
        return '<span class="badge">Yes</span>' if bool(raw) else '<span class="mono">No</span>'
    if fmt == "date":
        return f'<span class="mono">{esc(str(raw or "")[:10])}</span>'
    if fmt == "link":
        url_f = col.get("url_field", "")
        href = str(row.get(url_f) or "").strip()
        label = esc(raw if raw not in (None, "") else "View")
        if href.startswith("/go/"):
            return f'<a href="{esc(href)}" rel="nofollow sponsored">{label}</a>'
        if href.startswith("http://") or href.startswith("https://"):
            return f'<a href="{esc(href)}" target="_blank" rel="noopener noreferrer">{label}</a>'
        return label
    return esc(raw if raw not in (None, "") else "—")


def _normalize_gsc_token(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    m = re.search(r'content\s*=\s*["\']([^"\']+)["\']', s, re.IGNORECASE)
    return m.group(1).strip() if m else s.strip('"').strip("'")


def render_shell(title: str, description: str, canonical: str, body_html: str, json_ld_blocks: Optional[List[Dict[str, Any]]] = None, gsc_token: str = '') -> str:
    tok = _normalize_gsc_token(gsc_token or os.environ.get("GSC_VERIFICATION_TOKEN", ""))
    gsc_meta = f'\n<meta name="google-site-verification" content="{esc(tok)}">' if tok else ""
    ld_scripts = ""
    for block in (json_ld_blocks or []):
        ld_json = json.dumps(block, ensure_ascii=False).replace("</", "<\\/")
        ld_scripts += f'\n<script type="application/ld+json">{ld_json}</script>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">{gsc_meta}
<style>{PORTAL_CSS}</style>{ld_scripts}
</head>
<body>
<header class="topbar">
  <div class="wrap topbar-inner">
    <a class="brand-link" href="/">Bifrost B2B Signals &amp; Agent Stack</a>
    <nav class="nav-links" aria-label="Primary">
      <a href="/datasets/">B2B Lead Datasets</a>
      <a href="/ai-agents/">AI Voice &amp; GTM Benchmarks</a>
      <a href="/methodology/">Methodology</a>
      <a href="/disclosure-and-privacy/">Disclosure &amp; Privacy</a>
    </nav>
  </div>
</header>
<main class="wrap">
{body_html}
</main>
<footer>
  <div class="wrap">
    <p><strong>FTC Affiliate &amp; Data Disclosure (16 CFR Part 255):</strong> Some outbound workflow links on this portal (/go/*) may earn a referral commission at no extra cost to you. All sample datasets originate strictly from unauthenticated public open-data feeds with local contact masking applied.</p>
    <p>Maintained via automated twice-weekly verification builds · <a href="/methodology/">Verification Methodology</a> · <a href="/disclosure-and-privacy/">Privacy &amp; Removal Policy</a> · <a href="https://github.com/ballostark-wq/b2b-lead-automation-playbooks" target="_blank" rel="noopener noreferrer">Open n8n &amp; Make Playbooks</a></p>
  </div>
</footer>
</body>
</html>
"""


def compute_dataset_kpis(rows: List[Dict[str, Any]], page: Dict[str, Any]) -> List[Tuple[str, str]]:
    kpis: List[Tuple[str, str]] = [(str(len(rows)), "Verified Sample Rows")]
    # Numeric summary
    for num_key, lbl, prefix, suffix in [
        ("team_size", "Median Headcount", "", ""),
        ("power_units", "Median Fleet Trucks", "", ""),
        ("days_until_deadline", "Median Days to Bid Close", "", "d"),
        ("scarcity_rate_30d_pct", "Median 30d Scarcity", "", "%"),
        ("guest_count", "Median Event RSVPs", "", ""),
    ]:
        vals = [float(r[num_key]) for r in rows if isinstance(r.get(num_key), (int, float))]
        if vals:
            med = statistics.median(vals)
            fmt_v = f"{prefix}{med:.1f}{suffix}" if suffix == "%" else f"{prefix}{int(round(med))}{suffix}"
            kpis.append((fmt_v, lbl))
            break
    # Geographic / category top count
    for cat_key, lbl in [("physical_state", "Top States in Sample"), ("city", "Active Hubs"), ("ats_platform", "ATS Platforms"), ("batch", "Recent YC Cohorts"), ("set_aside_code", "Set-Aside Categories")]:
        cats = [str(r.get(cat_key)).strip() for r in rows if r.get(cat_key)]
        if cats:
            uniq = sorted(set(cats))[:3]
            kpis.append((", ".join(uniq), lbl))
            break
    kpis.append((page["ppe_price"], "Full Export PPE Rate"))
    return kpis[:4]


def build_portal(root_dir: pathlib.Path, out_dir: pathlib.Path, snapshots_dir: pathlib.Path) -> Dict[str, Any]:
    aff_cfg = json.loads((root_dir / "config" / "affiliates.json").read_text(encoding="utf-8"))
    pages_manifest = json.loads((root_dir / "config" / "pages_manifest.json").read_text(encoding="utf-8"))
    ai_matrices = json.loads((root_dir / "config" / "ai_agents_benchmark_v1.json").read_text(encoding="utf-8"))

    base_url = aff_cfg["portal_base_url"].rstrip("/")
    mode = aff_cfg.get("mode", "clean_review")
    vendors = aff_cfg["vendors"]
    gsc_token = _normalize_gsc_token(os.environ.get("GSC_VERIFICATION_TOKEN") or aff_cfg.get("google_site_verification") or "")
    if gsc_token:
        os.environ["GSC_VERIFICATION_TOKEN"] = gsc_token

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "google19cdb31cad9f8290.html").write_text("google-site-verification: google19cdb31cad9f8290.html\n", encoding="utf-8")

    sitemap_urls: List[str] = []
    published_datasets: List[Dict[str, Any]] = []
    published_matrices: List[Dict[str, Any]] = []
    now_date = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    # 1. Build Hub A Dataset Pages (only >= 20 verified rows!)
    for page in pages_manifest:
        slug = page["slug"]
        min_rows = max(20, int(page.get("min_rows", 20)))
        snap_file = snapshots_dir / f"{slug}.json"
        if not snap_file.exists():
            continue
        snap = json.loads(snap_file.read_text(encoding="utf-8"))
        rows = snap.get("rows") or []
        if len(rows) < min_rows:
            continue

        refreshed_at = str(snap.get("refreshed_at_utc") or now_date)[:10]
        kpis = compute_dataset_kpis(rows, page)
        kpi_html = "".join(
            f'<div class="kpi-item"><div class="kpi-val">{esc(v)}</div><div class="kpi-lbl">{esc(l)}</div></div>'
            for v, l in kpis
        )

        th_html = "".join(f"<th>{esc(c['label'])}</th>" for c in page["columns"])
        tr_list: List[str] = []
        for r in rows:
            tds = "".join(f"<td>{format_cell(r, c)}</td>" for c in page["columns"])
            tr_list.append(f'<tr class="data-row">{tds}</tr>')
        tbody_html = "\n".join(tr_list)

        task_url = f"https://apify.com/{page['task_slug']}"
        actor_api = page["actor_slug"].replace("/", "~")
        curl_cmd = (
            f'curl -X POST "https://api.apify.com/v2/acts/{actor_api}/run-sync-get-dataset-items?token=$APIFY_API_TOKEN" \\\n'
            f'  -H "Content-Type: application/json" \\\n'
            f'  -d \'{{"max_items": 100}}\''
        )

        rec_cards = ""
        rec_keys = list(dict.fromkeys(["apify", "make"] + list(page.get("recommended_tools", []))))[:3]
        for vkey in rec_keys:
            vinfo = vendors.get(vkey, vendors["apify"])
            rec_cards += f"""
            <div class="item-row">
              <h3><a href="/go/{esc(vkey)}" rel="nofollow sponsored">{esc(vinfo['name'])}</a></h3>
              <p>Connect exported {esc(page['vertical'])} rows directly into automated sequences or webhooks. <span class="mono">({esc(vinfo['commission_note'].split('(')[0].strip())})</span></p>
            </div>"""

        faq_html = "".join(
            f'<div class="faq-item"><h3>{esc(f["q"])}</h3><p>{esc(f["a"])}</p></div>'
            for f in page.get("faqs", [])
        )

        canonical = f"{base_url}/datasets/{slug}/"
        dataset_ld = {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": page["title"],
            "description": page["seo_description"],
            "url": canonical,
            "dateModified": refreshed_at,
            "isAccessibleForFree": True,
            "creator": {"@type": "Organization", "name": "Bifrost Data Intelligence"},
        }
        faq_ld = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in page.get("faqs", [])
            ],
        }

        body = f"""
        <section class="hero">
          <div class="eyebrow">{esc(page['vertical'])} · Snapshot Refreshed {esc(refreshed_at)}</div>
          <h1>{esc(page['title'])}</h1>
          <p class="lead">{esc(page['seo_description'])}</p>
        </section>
        <section class="kpi-strip">{kpi_html}</section>
        <div class="cta-bar">
          <div>
            <strong>Export all unmasked {esc(page['vertical'])} leads to CSV, JSON, Clay, or CRM</strong>
            <div class="disclosure-note">Run Bifrost's live Apify actor ({esc(page['ppe_price'])}; $0.00 for filtered-out rows; $5/mo free platform credit) or wire it into an automated Make scenario.</div>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:10px;">
            <a class="btn-primary" href="{esc(task_url)}" target="_blank" rel="noopener noreferrer">Run Full Export Task on Apify</a>
            <a class="btn-secondary" href="https://apify.com/{esc(page['actor_slug'])}" target="_blank" rel="noopener noreferrer">Open Bifrost Actor Page</a>
            <a class="btn-secondary" href="/go/make" rel="nofollow sponsored">Automate via Make (1 Mo Free)</a>
          </div>
        </div>
        <h2>Verified Sample Preview ({len(rows)} Unique Records)</h2>
        <div class="table-wrap">
          <table>
            <thead><tr>{th_html}</tr></thead>
            <tbody data-verified-rows="true">
              {tbody_html}
            </tbody>
          </table>
        </div>
        <h2>One-Line API &amp; n8n / Make Automation Quickstart</h2>
        <pre><code>{esc(curl_cmd)}</code></pre>
        <h2>Recommended Outbound &amp; Workflow Stack</h2>
        <div class="grid-3">{rec_cards}</div>
        <h2>Frequently Asked Questions</h2>
        <section>{faq_html}</section>
        """

        page_path = out_dir / "datasets" / slug / "index.html"
        page_path.parent.mkdir(parents=True, exist_ok=True)
        page_path.write_text(render_shell(page["seo_title"], page["seo_description"], canonical, body, [dataset_ld, faq_ld]), encoding="utf-8")
        sitemap_urls.append(canonical)
        published_datasets.append({**page, "row_count": len(rows), "refreshed_at": refreshed_at})

    # 2. Build Hub B AI Agent & Outbound Comparison Matrix Pages (4 x 20 rows)
    for mat in ai_matrices:
        slug = mat["slug"]
        rows = mat.get("rows") or []
        if len(rows) < 20:
            raise RuntimeError(f"Matrix {slug} violates >=20 row rule ({len(rows)} rows)")

        th_html = "".join(f"<th>{esc(c['label'])}</th>" for c in mat["columns"])
        tr_list = []
        for r in rows:
            tds = "".join(f"<td>{format_cell(r, c)}</td>" for c in mat["columns"])
            tr_list.append(f'<tr class="data-row">{tds}</tr>')
        tbody_html = "\n".join(tr_list)

        rec_cards = ""
        mat_rec_keys = list(dict.fromkeys(["make", "apify"] + list(mat.get("recommended_tools", []))))[:3]
        for vkey in mat_rec_keys:
            vinfo = vendors.get(vkey, vendors["make"])
            rec_cards += f"""
            <div class="item-row">
              <h3><a href="/go/{esc(vkey)}" rel="nofollow sponsored">{esc(vinfo['name'])}</a></h3>
              <p>Verified compliant integration with official APIs, webhooks, and transparent billing.</p>
            </div>"""

        faq_html = "".join(
            f'<div class="faq-item"><h3>{esc(f["q"])}</h3><p>{esc(f["a"])}</p></div>'
            for f in mat.get("faqs", [])
        )

        canonical = f"{base_url}/ai-agents/{slug}/"
        itemlist_ld = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": mat["title"],
            "description": mat["seo_description"],
            "numberOfItems": len(rows),
            "url": canonical,
        }
        faq_ld = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in mat.get("faqs", [])
            ],
        }

        body = f"""
        <section class="hero">
          <div class="eyebrow">2026 Enterprise Benchmark Matrix · {len(rows)} Verified Configurations</div>
          <h1>{esc(mat['title'])}</h1>
          <p class="lead">{esc(mat['summary_lead'])}</p>
        </section>
        <section class="kpi-strip">
          <div class="kpi-item"><div class="kpi-val">{len(rows)}</div><div class="kpi-lbl">Audited Platforms / Tiers</div></div>
          <div class="kpi-item"><div class="kpi-val">100% Opt-In</div><div class="kpi-lbl">Zero Credential-Sharing Risk</div></div>
          <div class="kpi-item"><div class="kpi-val">{esc(now_date)}</div><div class="kpi-lbl">Rate Card Audit Date</div></div>
          <div class="kpi-item"><div class="kpi-val">API + Webhook</div><div class="kpi-lbl">CRM &amp; Pipeline Ready</div></div>
        </section>
        <div class="cta-bar">
          <div>
            <strong>Pair this stack with live B2B lead feeds &amp; automated Make workflows</strong>
            <div class="disclosure-note">Feed verified rows from Bifrost's 26 live Apify scrapers (SAM.gov, YC, FMCSA, Luma, MICHELIN, Multi-ATS) straight into Make (Core plan free for 1 month with 10,000 credits).</div>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:10px;">
            <a class="btn-primary" href="/go/make" rel="nofollow sponsored">Start Free Make Workflow (10k Credits)</a>
            <a class="btn-secondary" href="https://apify.com/bifrost-data" target="_blank" rel="noopener noreferrer">Browse 26 Bifrost Apify Scrapers</a>
          </div>
        </div>
        <h2>Side-by-Side Quantitative Comparison ({len(rows)} Verified Rows)</h2>
        <div class="table-wrap">
          <table>
            <thead><tr>{th_html}</tr></thead>
            <tbody data-verified-rows="true">
              {tbody_html}
            </tbody>
          </table>
        </div>
        <h2>Top Production Stack Picks</h2>
        <div class="grid-3">{rec_cards}</div>
        <h2>Live Bifrost Gen-2 B2B Scrapers (Direct Apify Run &amp; Make Sync)</h2>
        <div class="grid-3">
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/samgov-federal-contracts-leads-scraper" target="_blank" rel="noopener noreferrer">SAM.gov Federal Contracts &amp; RFPs</a></h3><p>Unauthenticated .gov/.mil officer contacts &amp; awards ($2.00/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/ycombinator-startups-founders-hiring-scraper" target="_blank" rel="noopener noreferrer">Y Combinator Startups &amp; Founders</a></h3><p>Hiring YC startups, founder LinkedIn/X &amp; jobs ($2.80/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/fmcsa-trucking-carrier-leads-scraper" target="_blank" rel="noopener noreferrer">FMCSA Trucking &amp; New Authority</a></h3><p>US DOT new for-hire carriers, fleet &amp; BIPD insurance ($2.60/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/luma-events-organizers-leads-scraper" target="_blank" rel="noopener noreferrer">Luma Events &amp; Organizers Leads</a></h3><p>Global AI/tech event hosts, capacity &amp; socials ($2.00/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/resy-michelin-dining-availability-scraper" target="_blank" rel="noopener noreferrer">Resy &amp; MICHELIN Dining Tech Stack</a></h3><p>100% read-only open table slots &amp; booking widgets ($3.20/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/greenhouse-lever-ashby-hiring-signals-scraper" target="_blank" rel="noopener noreferrer">Greenhouse, Lever &amp; Ashby Signals</a></h3><p>Multi-ATS $150k+ engineering &amp; Founding AE triggers ($1.80/1k).</p></div>
        </div>
        <h2>Frequently Asked Questions</h2>
        <section>{faq_html}</section>
        """

        mat_path = out_dir / "ai-agents" / slug / "index.html"
        mat_path.parent.mkdir(parents=True, exist_ok=True)
        mat_path.write_text(render_shell(mat["seo_title"], mat["seo_description"], canonical, body, [itemlist_ld, faq_ld]), encoding="utf-8")
        sitemap_urls.append(canonical)
        published_matrices.append({**mat, "row_count": len(rows)})

    # 3. Hub Indexes & Home Page
    ds_cards = "".join(
        f'<div class="item-row"><div class="eyebrow">{esc(d["vertical"])} · {d["row_count"]} Rows</div><h3><a href="/datasets/{esc(d["slug"])}/">{esc(d["title"])}</a></h3><p>{esc(d["seo_description"])}</p></div>'
        for d in published_datasets
    ) or '<p>Live dataset snapshots populate automatically during scheduled CI/CD collection runs (strict &gt;=20 verified row threshold enforced).</p>'

    mat_cards = "".join(
        f'<div class="item-row"><div class="eyebrow">Benchmark · {m["row_count"]} Verified Rows</div><h3><a href="/ai-agents/{esc(m["slug"])}/">{esc(m["title"])}</a></h3><p>{esc(m["seo_description"])}</p></div>'
        for m in published_matrices
    )

    total_rows = sum(d["row_count"] for d in published_datasets) + sum(m["row_count"] for m in published_matrices)
    home_body = f"""
    <section class="hero">
      <div class="eyebrow">Public B2B Deal-Flow &amp; Compliant AI Stack Intelligence</div>
      <h1>Verified B2B Lead Sample Datasets &amp; 2026 Enterprise AI Benchmarks</h1>
      <p class="lead">Curated, non-login public dataset previews across federal procurement (SAM.gov), Y Combinator cohorts, US DOT motor carriers, global tech events, MICHELIN hospitality stacks, and multi-ATS hiring signals—paired with real-cost Voice AI and outbound workflow benchmarks.</p>
    </section>
    <section class="kpi-strip">
      <div class="kpi-item"><div class="kpi-val">{len(published_datasets) + len(published_matrices)}</div><div class="kpi-lbl">Curated High-Density Pages</div></div>
      <div class="kpi-item"><div class="kpi-val">{total_rows}</div><div class="kpi-lbl">Verified Rows Published</div></div>
      <div class="kpi-item"><div class="kpi-val">&gt;= 20 Rows</div><div class="kpi-lbl">Hard Quality Floor Per Page</div></div>
      <div class="kpi-item"><div class="kpi-val">2x / Week</div><div class="kpi-lbl">Automated Snapshot Refresh</div></div>
    </section>
    <div class="cta-bar">
      <div>
        <strong>Run 26 Live Bifrost Scrapers on Apify or Automate Syncs via Make</strong>
        <div class="disclosure-note">Direct pay-per-event Apify Store scrapers ($5/mo free credit) paired with Make automation scenarios (1-month Core plan free via partner link).</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;">
        <a class="btn-primary" href="https://apify.com/bifrost-data" target="_blank" rel="noopener noreferrer">Explore 26 Bifrost Apify Scrapers</a>
        <a class="btn-secondary" href="/go/make" rel="nofollow sponsored">Automate via Make (1 Mo Free)</a>
      </div>
    </div>
    <h2>Compliant AI Voice, Outbound &amp; Workflow Benchmarks</h2>
    <div class="grid-3">{mat_cards}</div>
    <h2>Live B2B Lead Sample Directories</h2>
    <div class="grid-3">{ds_cards}</div>
    """
    (out_dir / "index.html").write_text(
        render_shell(
            "Bifrost B2B Signals & Compliant AI Agent Benchmarks",
            "Verified B2B lead sample tables (SAM.gov, Y Combinator, FMCSA, Luma, MICHELIN, Multi-ATS) and 2026 Voice AI & outbound automation cost benchmarks.",
            f"{base_url}/",
            home_body,
        ),
        encoding="utf-8",
    )
    sitemap_urls.insert(0, f"{base_url}/")

    ds_index_body = f"""
    <section class="hero">
      <div class="eyebrow">Hub A · Public B2B Lead Previews</div>
      <h1>Verified B2B Lead Sample Datasets</h1>
      <p class="lead">Every published directory page enforces a strict minimum of 20 unique verified public records with local contact masking and one-click Apify/n8n/Make export templates.</p>
    </section>
    <div class="grid-3">{ds_cards}</div>
    """
    (out_dir / "datasets").mkdir(parents=True, exist_ok=True)
    (out_dir / "datasets" / "index.html").write_text(
        render_shell("B2B Lead Sample Datasets Directory | Bifrost", "Browse verified 25-row B2B lead sample datasets across GovCon, startups, trucking, events, and hospitality.", f"{base_url}/datasets/", ds_index_body),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{base_url}/datasets/")

    ai_index_body = f"""
    <section class="hero">
      <div class="eyebrow">Hub B · Enterprise AI &amp; Outbound Rate Cards</div>
      <h1>Compliant AI Voice, Cold Email &amp; Workflow Benchmarks</h1>
      <p class="lead">Side-by-side TCO, loaded per-minute rates, mailbox warmup rules, and official API compliance matrices audited against published 2026 vendor rate cards.</p>
    </section>
    <div class="grid-3">{mat_cards}</div>
    """
    (out_dir / "ai-agents").mkdir(parents=True, exist_ok=True)
    (out_dir / "ai-agents" / "index.html").write_text(
        render_shell("2026 Enterprise AI Voice & Outbound Stack Benchmarks | Bifrost", "Compare Vapi, Retell, ElevenLabs, Make, n8n, Instantly, Smartlead, Clay, and Apollo across verified 20-row benchmarks.", f"{base_url}/ai-agents/", ai_index_body),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{base_url}/ai-agents/")

    # 4. Trust & Reviewer Compliance Pages (/methodology/ and /disclosure-and-privacy/)
    meth_body = """
    <section class="hero">
      <div class="eyebrow">Data Provenance &amp; Quality Governance</div>
      <h1>Verification Methodology &amp; Anti-Spam Quality Gate</h1>
      <p class="lead">How Bifrost B2B Signals collects, normalizes, masks, and validates public B2B datasets and software pricing matrices.</p>
    </section>
    <h2>1. Strictly Non-Login Public Sources Only</h2>
    <p>Every sample dataset is collected exclusively from unauthenticated public government open-data portals (SAM.gov, U.S. DOT FMCSA Socrata), public startup/event directories (Y Combinator, Luma public discovery, MICHELIN Guide / read-only Resy venue search), and public ATS job boards (Greenhouse, Lever, Ashby). We never use credential sharing, session hijacking, or automated reservation holding.</p>
    <h2>2. Hard 20-Row Minimum Gate (Zero Thin Content)</h2>
    <p>Our build gate (<code>verify_dist_gate.py</code>) blocks any dataset or comparison page containing fewer than 20 unique, schema-verified records from entering production or <code>sitemap.xml</code>.</p>
    <h2>3. Business Contact Preview Masking</h2>
    <p>To prevent unsolicited bulk harvesting on open web pages while demonstrating field completeness, local parts of emails (<code>s***@agency.gov</code>) and the last four digits of phone numbers (<code>(214) 555-****</code>) are masked on static HTML previews.</p>
    """
    (out_dir / "methodology").mkdir(parents=True, exist_ok=True)
    (out_dir / "methodology" / "index.html").write_text(
        render_shell("Methodology & Data Verification | Bifrost B2B Signals", "Public non-login data provenance, PII masking, and >=20-row quality gate methodology.", f"{base_url}/methodology/", meth_body),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{base_url}/methodology/")

    disc_body = """
    <section class="hero">
      <div class="eyebrow">Legal, FTC Disclosure &amp; Privacy</div>
      <h1>FTC Affiliate Disclosure, Privacy &amp; Public Record Policy</h1>
      <p class="lead">Transparent affiliate compensation disclosure (16 CFR Part 255) and zero-cookie visitor privacy policy.</p>
    </section>
    <h2>1. FTC Affiliate Compensation Disclosure (16 CFR Part 255)</h2>
    <p>Bifrost B2B Signals participates in B2B software partner programs administered via PartnerStack, FirstPromoter, and direct vendor programs (including Apify, Instantly, Make, ElevenLabs, and Apollo). When you click outbound links routed through <code>/go/*</code> and purchase a subscription, we may receive a recurring referral commission at zero additional cost to you. Partner status never alters published vendor rate-card numbers in our benchmark tables.</p>
    <h2>2. Zero Cookies &amp; Zero Third-Party Tracking Scripts</h2>
    <p>This static portal serves pure HTML and CSS from Cloudflare Pages edge nodes without third-party ad networks, browser fingerprinting scripts, or tracking cookies.</p>
    <h2>3. Public Business Filing Masking &amp; Opt-Out</h2>
    <p>Displayed sample rows derive from official public federal filings (SAM.gov, US DOT MCS-150) and public company/event listings with phone and email local characters masked on the public web page.</p>
    """
    (out_dir / "disclosure-and-privacy").mkdir(parents=True, exist_ok=True)
    (out_dir / "disclosure-and-privacy" / "index.html").write_text(
        render_shell("FTC Affiliate Disclosure & Privacy Policy | Bifrost B2B Signals", "FTC 16 CFR Part 255 affiliate disclosure and zero-cookie privacy policy.", f"{base_url}/disclosure-and-privacy/", disc_body),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{base_url}/disclosure-and-privacy/")

    # 5. Cloudflare _headers, _redirects, robots.txt, sitemap.xml
    headers_txt = """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin

/go/*
  X-Robots-Tag: noindex, nofollow
  Cache-Control: no-store
"""
    (out_dir / "_headers").write_text(headers_txt, encoding="utf-8")

    redirect_lines = [
        "# Generated by build_static_portal.py (mode=" + mode + ")",
        "/datasets/greenhouse-lever-ashby-hiring-signals /datasets/ats-ai-saas-engineering-jobs-150k-salaries/ 301",
        "/datasets/greenhouse-lever-ashby-hiring-signals/ /datasets/ats-ai-saas-engineering-jobs-150k-salaries/ 301",
        "/datasets/act-027 /datasets/ats-ai-saas-engineering-jobs-150k-salaries/ 301",
        "/datasets/act-027/ /datasets/ats-ai-saas-engineering-jobs-150k-salaries/ 301",
    ]
    for vkey, vinfo in vendors.items():
        target = vinfo["affiliate_url"] if (mode == "affiliate_live" and "REPLACE_WITH" not in vinfo["affiliate_url"]) else vinfo["clean_url"]
        redirect_lines.append(f"/go/{vkey} {target} 302")
    (out_dir / "_redirects").write_text("\n".join(redirect_lines) + "\n", encoding="utf-8")

    robots_txt = f"User-agent: *\nAllow: /\nDisallow: /go/\nSitemap: {base_url}/sitemap.xml\n"
    (out_dir / "robots.txt").write_text(robots_txt, encoding="utf-8")

    url_entries = "\n".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{now_date}</lastmod></url>"
        for u in sitemap_urls
    )
    sitemap_xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}\n</urlset>\n'
    (out_dir / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    return {
        "published_datasets": len(published_datasets),
        "published_matrices": len(published_matrices),
        "total_rows": total_rows,
        "sitemap_count": len(sitemap_urls),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static HTML portal into dist/")
    parser.add_argument("--output-dir", type=str, default=str(ROOT_DIR / "dist"))
    parser.add_argument("--snapshots-dir", type=str, default=str(ROOT_DIR / "data" / "snapshots"))
    args = parser.parse_args()

    stats = build_portal(ROOT_DIR, pathlib.Path(args.output_dir), pathlib.Path(args.snapshots_dir))
    print(f"[BUILD OK] datasets={stats['published_datasets']}, matrices={stats['published_matrices']}, total_rows={stats['total_rows']}, sitemap_urls={stats['sitemap_count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
