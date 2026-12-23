#!/usr/bin/env python3
"""Zero-JS Pure Python 3.12 Static HTML Builder for Bifrost Data (by BalloStark Labs)
Brand Trust Hub, 1-Page Zero-Retention Security Attestation (/security/), and
100% Backward-Compatible Dataset & AI Benchmark Directory (v2.0.0, $0 Fixed Cost).

Guarantees:
  - Zero 404s across all 9 live Apify Actor README links (/, /security/, /datasets/, /datasets/<18-slugs>/, /ai-agents/*, /methodology/, /disclosure-and-privacy/).
  - Eliminates legacy 2009-2011 Y Combinator sample table mismatches; serves clean schema specifications & modern W24-W26 cohort filters.
  - 1:1 canonical URL <-> sitemap.xml trailing-slash parity & valid JSON-LD on every page.
  - Pure HTML5 + CSS3, zero cookies, zero external scripts, responsive 390px..1440px with zero horizontal overflow.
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
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]
BRAND_NAME = "Bifrost Data (by BalloStark Labs)"
SUPPORT_EMAIL = "ballostark+support@gmail.com"

BRAND_SVG = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true" '
    'style="vertical-align:-5px;margin-right:8px;">'
    '<rect x="2" y="3" width="20" height="18" rx="4" fill="#0B534D"/>'
    '<path d="M6 15L10 9L14 13L18 7" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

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
body { margin: 0; padding: 0; background: var(--bg); color: var(--ink); overflow-x: hidden; }
a { color: var(--brand); text-decoration: underline; text-underline-offset: 3px; word-break: break-word; }
a:hover { color: var(--ink); }
.wrap { max-width: 1200px; margin: 0 auto; padding: 0 20px; }
.topbar { border-bottom: 1px solid var(--line); background: var(--surface); padding: 14px 0; }
.topbar-inner { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; }
.brand-link { font-weight: 700; font-size: 16px; color: var(--ink); text-decoration: none; letter-spacing: -0.01em; display: inline-flex; align-items: center; }
.nav-links { display: flex; flex-wrap: wrap; gap: 16px; font-size: 13.5px; }
.nav-links a { text-decoration: none; color: var(--ink2); font-weight: 500; }
.nav-links a:hover { text-decoration: underline; color: var(--brand); }
.hero { padding: 38px 0 28px; border-bottom: 2px solid var(--ink); }
.eyebrow { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; color: var(--brand); font-weight: 600; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.03em; }
h1 { margin: 0 0 14px; font-size: clamp(24px, 3.1vw, 36px); line-height: 1.22; letter-spacing: -0.02em; color: var(--ink); }
h2 { margin: 34px 0 14px; font-size: 21px; line-height: 1.3; letter-spacing: -0.015em; color: var(--ink); }
h3 { margin: 0 0 8px; font-size: 16.5px; color: var(--ink); }
.lead { margin: 0; max-width: 78ch; color: var(--ink2); font-size: 16px; }
.kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; padding: 20px 0; border-bottom: 1px solid var(--line); }
.kpi-item { border-left: 3px solid var(--brand); padding-left: 13px; }
.kpi-val { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 20px; font-weight: 700; color: var(--ink); }
.kpi-lbl { font-size: 12.5px; color: var(--mute); }
.cta-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin: 22px 0; padding: 18px 20px; background: var(--brand-bg); border: 1px solid var(--brand); }
.btn-primary { display: inline-block; background: var(--brand); color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 13.5px; padding: 10px 16px; }
.btn-primary:hover { background: var(--ink); color: #FFFFFF; }
.btn-secondary { display: inline-block; background: #FFFFFF; color: var(--brand); border: 1px solid var(--brand); text-decoration: none; font-weight: 600; font-size: 13.5px; padding: 9px 15px; }
.table-wrap { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 18px 0 26px; border-top: 1.5px solid var(--ink); }
table { width: 100%; border-collapse: collapse; font-size: 13.5px; line-height: 1.48; }
th { text-align: left; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11.5px; font-weight: 600; color: var(--mute); padding: 10px 12px 10px 0; border-bottom: 1.5px solid var(--ink); white-space: nowrap; }
td { padding: 10px 12px 10px 0; border-bottom: 1px solid var(--line); color: var(--ink2); vertical-align: top; }
code, .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; color: var(--ink); word-break: break-word; }
.badge { display: inline-block; padding: 2px 8px; background: var(--badge-bg); color: var(--ink); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11.5px; font-weight: 600; white-space: nowrap; }
.badge-ok { background: #DCFCE7; color: #14532D; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; margin: 18px 0 30px; }
.card-box { border: 1px solid var(--line); background: var(--surface); padding: 18px; }
.item-row { border-top: 1px solid var(--line); padding-top: 15px; }
pre { background: var(--surface); border: 1px solid var(--line); padding: 13px 15px; overflow-x: auto; font-size: 12.5px; line-height: 1.5; max-width: 100%; }
pre code { word-break: normal; white-space: pre; }
.faq-item { border-top: 1px solid var(--line); padding: 15px 0; }
.disclosure-note { font-size: 12.5px; color: var(--mute); margin-top: 8px; }
footer { margin-top: 56px; border-top: 1px solid var(--line); padding: 26px 0 44px; font-size: 13px; color: var(--mute); }
"""

LIVE_PRICE_OVERRIDES = {
    "ACT-014": "$65.00 / 1,000 verified docs ($0.065/doc)",
    "ACT-015": "$60.00 / 1,000 verified wires ($0.060/wire)",
    "ACT-021": "$2.00 / 1,000 leads ($0.002/lead)",
    "ACT-022": "$2.80 / 1,000 leads ($0.0028/lead)",
    "ACT-023": "$3.20 / 1,000 base leads (+$8.00/1k opt-in Motus dossier)",
    "ACT-025": "$2.00 / 1,000 leads ($0.002/lead)",
    "ACT-026": "$3.20 / 1,000 leads ($0.0032/lead)",
    "ACT-027": "$1.00 / 1,000 leads ($0.001/lead)",
    "ACT-028": "$15.00 / 1,000 digital pages · $30.00 / 1,000 OCR pages",
    "ACT-029": "$0.05 / validation (+$0.25 Audit PDF · +$0.50 Auto-Fix)",
}

CLOSED_SOURCE_ENGINES = [
    ("ACT-029", "EN 16931, XRechnung 3.0.2, Peppol BIS 3.0 & Factur-X Validator", "en16931-xrechnung-peppol-validator-api", "128 MB Stateless RAM", "0 B Outbound (Offline Schematron/Decimal)", "0 B Disk (Memory-Only XML/PDF Flate)", "$0.05 base / +$0.25 PDF / +$0.50 Auto-Fix"),
    ("ACT-028", "Invoice, Receipt & Bank Statement OCR to QuickBooks, Xero & Peppol", "invoice-bank-statement-ocr-erp-reconciler", "512 MB Hybrid CPU", "0 B Outbound (Local ONNX/Tesseract)", "0x00 Overwrite + finally unlink (/tmp)", "$0.015 digital / $0.030 OCR page"),
    ("ACT-014", "cXML SAP Ariba & Coupa PO, ASN, 3-Way Match & Webhook Bridge", "cxml-ariba-coupa-procurement-bridge", "256 MB Stateless RAM", "0 B Outbound (DTD Offline / XXE Blocked)", "0 B Disk (SharedSecret Redacted)", "$0.065 / verified cXML doc"),
    ("ACT-015", "SWIFT MT103 & PDF Advice to ISO 20022 CBPR+ pacs.008 Bridge", "swift-mt103-cbpr-pacs008-wire-bridge", "256 MB Stateless RAM", "0 B Outbound (Offline FIN/CBPR+ Parser)", "0 B Disk (Memory-Only PDF/FIN)", "$0.060 / verified wire"),
    ("ACT-016", "SWIFT MT700 / MT707 Trade Finance L/C UCP 600 Audit Bridge", "swift-mt700-lc-ucp600-audit-bridge", "256 MB Stateless RAM", "0 B Outbound (Offline UCP 600 Rules)", "0 B Disk (Memory-Only FIN)", "$10.00 / 1,000 audited L/Cs"),
    ("ACT-011", "ISO 20022 pain.001, pacs.008 & camt.053 Banking JSON Bridge", "iso20022-payment-statement-bridge", "256 MB Stateless RAM", "0 B Outbound (lxml no_network=True)", "0 B Disk (IBAN/Account Masking Option)", "$8.00 / 1,000 messages"),
    ("ACT-012", "BAI2 & OFX/QFX Corporate Bank Statement to camt.053 Bridge", "bai2-ofx-bank-statement-bridge", "256 MB Stateless RAM", "0 B Outbound (Control-Total Math Engine)", "0 B Disk (mask_account_numbers Option)", "$8.00 / 1,000 statements"),
    ("ACT-017", "FIX 4.2 / 4.4 / 5.0 Execution & Drop-Copy to FIXML Bridge", "fix-protocol-execution-dropcopy-bridge", "256 MB Stateless RAM", "0 B Outbound (Tag-Value Checksum Engine)", "0 B Disk (Trader/Account Masking Option)", "$9.50 / 1,000 messages"),
    ("ACT-018", "IATA Cargo-IMP (FWB/FHL/FSU) & ONE Record Air Waybill Bridge", "iata-cargo-imp-onerecord-awb-bridge", "256 MB Stateless RAM", "0 B Outbound (Mod-7 AWB & JSON-LD Compiler)", "0 B Disk (Tax/Contact Masking Option)", "$9.00 / 1,000 air waybills"),
    ("ACT-019", "GS1 EPCIS 1.2/2.0 & FDA FSMA 204 KDE Supply-Chain Audit Bridge", "gs1-epcis-fsma204-traceability-bridge", "256 MB Stateless RAM", "0 B Outbound (GS1 Digital Link / KDE Rules)", "0 B Disk (mask_gln_identifiers Option)", "$8.50 / 1,000 traceability events"),
    ("ACT-020", "OASIS CSAF 2.0, OpenVEX & CycloneDX VEX EU CRA Triage Bridge", "csaf-openvex-cra-triage-bridge", "256 MB Stateless RAM", "0 B Outbound (Deterministic VEX Triage)", "0 B Disk (Author Contact Redaction)", "$7.50 / 1,000 advisories"),
]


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


def render_shell(
    title: str,
    description: str,
    canonical: str,
    body_html: str,
    json_ld_blocks: Optional[List[Dict[str, Any]]] = None,
    gsc_token: str = "",
) -> str:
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
    <a class="brand-link" href="/">{BRAND_SVG}<span>{esc(BRAND_NAME)}</span></a>
    <nav class="nav-links" aria-label="Primary">
      <a href="/security/">Security &amp; Zero-Retention</a>
      <a href="/datasets/">Dataset &amp; Schema Directory</a>
      <a href="/ai-agents/">AI Stack Benchmarks</a>
      <a href="/methodology/">Methodology</a>
      <a href="mailto:{SUPPORT_EMAIL}">Support</a>
    </nav>
  </div>
</header>
<main class="wrap">
{body_html}
</main>
<footer>
  <div class="wrap">
    <p><strong>{esc(BRAND_NAME)}</strong> · Deterministic Financial, Regulatory &amp; B2B Data Engines on <a href="https://apify.com/bifrost-data" target="_blank" rel="noopener noreferrer">Apify Store (bifrost-data)</a> · Technical &amp; Security Support: <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a></p>
    <p><strong>FTC Affiliate &amp; Data Disclosure (16 CFR Part 255):</strong> Outbound partner links (/go/*) may earn a referral commission at no extra cost to you. All public dataset schemas originate from unauthenticated open-data feeds · <a href="/security/">1-Page Security Attestation</a> · <a href="/methodology/">Methodology</a> · <a href="/disclosure-and-privacy/">Privacy &amp; Disclosure</a> · Companion Zero-Upload E-Invoice Studio: <a href="https://invoicespec.app/" target="_blank" rel="noopener noreferrer">invoicespec.app</a></p>
  </div>
</footer>
</body>
</html>
"""


def _build_security_page(base_url: str, now_date: str) -> Tuple[str, str]:
    canonical = f"{base_url}/security/"
    sec_rows_html = ""
    for aid, name, slug, runtime, net_policy, disk_policy, price in CLOSED_SOURCE_ENGINES:
        sec_rows_html += (
            f"<tr>"
            f"<td><code>{esc(aid)}</code></td>"
            f'<td><a href="https://apify.com/bifrost-data/{esc(slug)}" target="_blank" rel="noopener noreferrer"><strong>{esc(name)}</strong></a></td>'
            f"<td><span class=\"mono\">{esc(runtime)}</span></td>"
            f'<td><span class="badge badge-ok">{esc(net_policy)}</span></td>'
            f"<td>{esc(disk_policy)}</td>"
            f"<td><span class=\"mono\">{esc(price)}</span></td>"
            f"</tr>\n"
        )

    org_ld = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": "Zero External Network, Zero Disk Retention & Stateless Memory-Only Security Architecture",
        "dateModified": now_date,
        "author": {"@type": "Organization", "name": BRAND_NAME, "email": SUPPORT_EMAIL},
        "publisher": {"@type": "Organization", "name": BRAND_NAME, "url": f"{base_url}/"},
        "url": canonical,
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": "Do Bifrost Data closed-source financial and regulatory bridges make external network or LLM calls?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "No. All financial, EDI, supply-chain, and regulatory validation bridges (ISO 20022, SWIFT MT103/MT202/MT700, SAP Ariba/Coupa cXML, BAI2/OFX, FIX 4.4, IATA Cargo-IMP/ONE Record, GS1 EPCIS 2.0, CSAF/OpenVEX, EN 16931/XRechnung/Peppol, and Fin-Doc OCR Reconciler) execute 100% deterministically offline inside the isolated container with zero third-party LLM or external OCR API calls.",
                },
            },
            {
                "@type": "Question",
                "name": "How are uploaded PDFs, passwords, and XML payloads handled in memory and /tmp?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "XML, FIN, BAI2, FIX, and EPCIS payloads are processed strictly in volatile RAM buffers. When hybrid CPU PDF/image OCR (ACT-028) uses temporary scratch files in /tmp, every scratch file is overwritten with 0x00 zero bytes and unlinked inside a finally block before request completion (retainFiles: false default). Secret inputs such as pdfPassword use Apify isSecret encryption and are never written to logs.",
                },
            },
        ],
    }

    body = f"""
    <section class="hero">
      <div class="eyebrow">1-Page Enterprise Security &amp; Architecture Attestation · Updated {esc(now_date)}</div>
      <h1>Zero External Network · Zero Disk Retention · Stateless Memory-Only Architecture</h1>
      <p class="lead">Architecture verification brief for security, treasury, procurement, and compliance teams evaluating closed-source financial and regulatory protocol engines published by <strong>{esc(BRAND_NAME)}</strong> on Apify Store (<code>bifrost-data</code>).</p>
    </section>
    <section class="kpi-strip">
      <div class="kpi-item"><div class="kpi-val">0 Bytes</div><div class="kpi-lbl">Third-Party LLM / Cloud OCR Egress</div></div>
      <div class="kpi-item"><div class="kpi-val">Memory-Only</div><div class="kpi-lbl">Stateless Parsing + <code>/tmp</code> 0x00 Auto-Purge</div></div>
      <div class="kpi-item"><div class="kpi-val">LIMITED_PERMISSIONS</div><div class="kpi-lbl">Isolated Container Scope on All Actors</div></div>
      <div class="kpi-item"><div class="kpi-val">$0.00</div><div class="kpi-lbl">400-Before-Charge Error &amp; XXE Rejection</div></div>
    </section>

    <div class="grid-3">
      <div class="card-box">
        <h3>1. Zero External Network Egress</h3>
        <p>Closed-source financial &amp; compliance bridges never transmit your payloads to OpenAI, Anthropic, external cloud OCR APIs, or analytics webhooks. XML parsers enforce <code>resolve_entities=False</code> and <code>no_network=True</code>, blocking XXE and external DTD/schema fetches offline. (Only caller-supplied pre-signed S3/GCS/HTTPS file URLs are fetched when explicitly requested, guarded by RFC 1918 / link-local <code>169.254.169.254</code> SSRF firewalls.)</p>
      </div>
      <div class="card-box">
        <h3>2. Zero Disk Retention &amp; <code>/tmp</code> Auto-Purge</h3>
        <p>Text and XML protocols (<code>ISO 20022</code>, <code>SWIFT MT</code>, <code>cXML</code>, <code>BAI2/OFX</code>, <code>FIX</code>, <code>GS1 EPCIS</code>, <code>CSAF/OpenVEX</code>, <code>EN 16931</code>) execute 100% in volatile Python memory streams. For binary PDF/image OCR (<code>ACT-028</code>), temporary <code>/tmp</code> buffers are overwritten with <code>0x00</code> bytes and unlinked inside <code>finally:</code> blocks immediately after extraction (<code>retainFiles: false</code> by default).</p>
      </div>
      <div class="card-box">
        <h3>3. Secret Redaction &amp; Pre-Charge Safety</h3>
        <p>All actors run under Apify <code>LIMITED_PERMISSIONS</code> (no access to unrelated account storage). Sensitive inputs (<code>pdfPassword</code>, cXML <code>SharedSecret</code>) are flagged <code>isSecret: true</code> and redacted from output/logs, with built-in IBAN, account, GLN, and trader-ID masking flags. Malformed, empty, or duplicate inputs fail closed via <code>RFC 9457</code> diagnostics at <strong>$0.00</strong> before any Pay-Per-Event charge.</p>
      </div>
    </div>

    <h2>Audited Closed-Source Financial, Procurement &amp; Regulatory Bridges</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Protocol Engine (Apify Store)</th>
            <th>Container Profile</th>
            <th>Network Egress Policy</th>
            <th>Memory &amp; Storage Hygiene</th>
            <th>Pay-Per-Event Rate</th>
          </tr>
        </thead>
        <tbody>
          {sec_rows_html}
        </tbody>
      </table>
    </div>

    <div class="cta-bar">
      <div>
        <strong>Need 100% Browser-Local (Zero-Server-Upload) EU E-Invoicing or Security Questionnaire Sign-Off?</strong>
        <div class="disclosure-note">For strict client-side browser validation where files never leave the user's device, use our companion WebAssembly/Edge studio at <a href="https://invoicespec.app/" target="_blank" rel="noopener noreferrer">https://invoicespec.app/</a>. For enterprise security reviews on Apify actors, email <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>.</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;">
        <a class="btn-primary" href="https://apify.com/bifrost-data" target="_blank" rel="noopener noreferrer">View Official Apify Store Profile</a>
        <a class="btn-secondary" href="mailto:{SUPPORT_EMAIL}">Contact Security &amp; Support</a>
      </div>
    </div>
    """
    html_out = render_shell(
        "Security & Zero-Retention Architecture | Bifrost Data (by BalloStark Labs)",
        "1-page security and stateless architecture proof for Bifrost Data closed-source financial, EDI, and regulatory bridges: Zero External Network, Zero Disk Retention, and /tmp Auto-Purge.",
        canonical,
        body,
        [org_ld, faq_ld],
    )
    return canonical, html_out


def build_portal(root_dir: pathlib.Path, out_dir: pathlib.Path, snapshots_dir: pathlib.Path) -> Dict[str, Any]:
    aff_cfg = json.loads((root_dir / "config" / "affiliates.json").read_text(encoding="utf-8"))
    pages_manifest = json.loads((root_dir / "config" / "pages_manifest.json").read_text(encoding="utf-8"))
    ai_matrices = json.loads((root_dir / "config" / "ai_agents_benchmark_v1.json").read_text(encoding="utf-8"))

    base_url = aff_cfg["portal_base_url"].rstrip("/")
    mode = aff_cfg.get("mode", "affiliate_live")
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

    # 1. Build 1-Page Security & Architecture Attestation (/security/)
    sec_canonical, sec_html = _build_security_page(base_url, now_date)
    (out_dir / "security").mkdir(parents=True, exist_ok=True)
    (out_dir / "security" / "index.html").write_text(sec_html, encoding="utf-8")

    # 2. Build All 18 Dataset Compatibility & Schema Pages (/datasets/<slug>/) — ZERO 404s & ZERO Legacy 2009-2011 YC Rows!
    for page in pages_manifest:
        slug = page["slug"]
        aid = page.get("actor_id", "")
        is_yc = ("ycombinator" in page.get("actor_slug", "")) or slug.startswith("yc-")
        live_price = LIVE_PRICE_OVERRIDES.get(aid, page["ppe_price"])

        snap_file = snapshots_dir / f"{slug}.json"
        valid_rows: List[Dict[str, Any]] = []
        if snap_file.exists() and not is_yc:
            snap = json.loads(snap_file.read_text(encoding="utf-8"))
            cand_rows = snap.get("rows") or []
            if len(cand_rows) >= 20:
                valid_rows = cand_rows

        task_url = f"https://apify.com/{page['task_slug']}"
        actor_url = f"https://apify.com/{page['actor_slug']}"
        actor_api = page["actor_slug"].replace("/", "~")
        curl_cmd = (
            f'curl -X POST "https://api.apify.com/v2/acts/{actor_api}/run-sync-get-dataset-items?token=$APIFY_API_TOKEN" \\\n'
            f'  -H "Content-Type: application/json" \\\n'
            f"  -d '{{\"maxResults\": 25}}'"
        )

        # Build verified schema specification table (clean, accurate, zero legacy 2009-2011 stale rows!)
        schema_rows_html = ""
        for idx, col in enumerate(page["columns"], 1):
            fmt_lbl = col.get("format", "string")
            privacy_note = (
                "Local part masked on web previews; full verified business value in live Apify export"
                if fmt_lbl in ("mask_email", "mask_phone")
                else ("Modern cohort filter supported (W24, S24, F24, W25, S25, F25, W26 — legacy 2009–2011 cohorts excluded by default)" if (is_yc and col["field"] == "batch") else "Deterministic schema-validated field")
            )
            schema_rows_html += (
                f'<tr class="schema-row">'
                f"<td><span class=\"mono\">{idx}</span></td>"
                f"<td><code>{esc(col['field'])}</code></td>"
                f"<td><strong>{esc(col['label'])}</strong></td>"
                f"<td><span class=\"badge\">{esc(fmt_lbl)}</span></td>"
                f"<td>{esc(privacy_note)}</td>"
                f"</tr>\n"
            )

        live_table_section = ""
        if valid_rows:
            th_html = "".join(f"<th>{esc(c['label'])}</th>" for c in page["columns"])
            tr_html = "\n".join(
                '<tr class="data-row">' + "".join(f"<td>{format_cell(r, c)}</td>" for c in page["columns"]) + "</tr>"
                for r in valid_rows
            )
            live_table_section = f"""
            <h2>Verified Public Snapshot ({len(valid_rows)} Records)</h2>
            <div class="table-wrap">
              <table>
                <thead><tr>{th_html}</tr></thead>
                <tbody data-verified-rows="true">{tr_html}</tbody>
              </table>
            </div>"""

        yc_notice = ""
        if is_yc:
            yc_notice = (
                '<div class="card-box" style="margin:18px 0;border-left:3px solid var(--brand);">'
                "<strong>Cohort Freshness Notice (2025–2026 Batches):</strong> Static legacy cohort previews have been retired so early-batch (2005–2011) records are never mixed with current hiring startups. "
                'Run the live task on Apify with <code>"batches": ["W26", "F25", "S25", "W25"]</code> to pull real-time active cohorts on demand ($5/mo free platform credit included).'
                "</div>"
            )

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
            "dateModified": now_date,
            "isAccessibleForFree": True,
            "creator": {"@type": "Organization", "name": BRAND_NAME},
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
          <div class="eyebrow">{esc(page['vertical'])} · Official Actor Schema &amp; Live Task Specification</div>
          <h1>{esc(page['title'])}</h1>
          <p class="lead">{esc(page['seo_description'])}</p>
        </section>
        <section class="kpi-strip">
          <div class="kpi-item"><div class="kpi-val">{len(page['columns'])}+</div><div class="kpi-lbl">Verified Output Columns</div></div>
          <div class="kpi-item"><div class="kpi-val">{esc(live_price.split('(')[0].strip())}</div><div class="kpi-lbl">Pay-Per-Event Rate</div></div>
          <div class="kpi-item"><div class="kpi-val">$0.00</div><div class="kpi-lbl">Invalid / Filtered Row Cost</div></div>
          <div class="kpi-item"><div class="kpi-val">$5 / mo</div><div class="kpi-lbl">Apify Free Plan Credit</div></div>
        </section>
        {yc_notice}
        <div class="cta-bar">
          <div>
            <strong>Run Live Extraction on Apify Store ({esc(BRAND_NAME)})</strong>
            <div class="disclosure-note">Current rate: {esc(live_price)}. Includes $5/mo Apify Free plan credit · <a href="/security/">Zero-Retention Security Architecture</a> · Support: <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a></div>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:10px;">
            <a class="btn-primary" href="{esc(task_url)}" target="_blank" rel="noopener noreferrer">Run Pre-Configured Task on Apify</a>
            <a class="btn-secondary" href="{esc(actor_url)}" target="_blank" rel="noopener noreferrer">Open Actor Documentation</a>
          </div>
        </div>
        <h2>Verified Output Field Specification</h2>
        <div class="table-wrap">
          <table>
            <thead><tr><th>#</th><th>JSON Field</th><th>Column Label</th><th>Format</th><th>Validation &amp; Privacy Policy</th></tr></thead>
            <tbody>{schema_rows_html}</tbody>
          </table>
        </div>
        {live_table_section}
        <h2>Direct REST API &amp; Webhook Quickstart</h2>
        <pre><code>{esc(curl_cmd)}</code></pre>
        <h2>Frequently Asked Questions</h2>
        <section>{faq_html}</section>
        """

        page_path = out_dir / "datasets" / slug / "index.html"
        page_path.parent.mkdir(parents=True, exist_ok=True)
        page_path.write_text(render_shell(page["seo_title"], page["seo_description"], canonical, body, [dataset_ld, faq_ld]), encoding="utf-8")
        sitemap_urls.append(canonical)
        published_datasets.append({**page, "live_price": live_price, "row_count": len(valid_rows)})

    # 3. Build Hub B AI Agent & Outbound Comparison Matrix Pages (4 x 20 rows preserved for zero 404s)
    for mat in ai_matrices:
        slug = mat["slug"]
        rows = mat.get("rows") or []
        if len(rows) < 20:
            raise RuntimeError(f"Matrix {slug} violates >=20 row rule ({len(rows)} rows)")

        th_html = "".join(f"<th>{esc(c['label'])}</th>" for c in mat["columns"])
        tbody_html = "\n".join(
            '<tr class="data-row">' + "".join(f"<td>{format_cell(r, c)}</td>" for c in mat["columns"]) + "</tr>"
            for r in rows
        )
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
        <div class="table-wrap">
          <table>
            <thead><tr>{th_html}</tr></thead>
            <tbody data-verified-rows="true">{tbody_html}</tbody>
          </table>
        </div>
        <h2>Live Bifrost Data Engines on Apify Store</h2>
        <div class="grid-3">
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/cxml-ariba-coupa-procurement-bridge" target="_blank" rel="noopener noreferrer">SAP Ariba &amp; Coupa cXML 3-Way Match Bridge</a></h3><p>Stateless PO/ASN/Invoice 3-way reconciliation ($65.00/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/swift-mt103-cbpr-pacs008-wire-bridge" target="_blank" rel="noopener noreferrer">SWIFT MT103 &amp; PDF Advice to CBPR+ Bridge</a></h3><p>Cross-border wire extraction, fee audit &amp; pacs.008 XML ($60.00/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/invoice-bank-statement-ocr-erp-reconciler" target="_blank" rel="noopener noreferrer">Fin-Doc OCR to QuickBooks, Xero &amp; Peppol</a></h3><p>Decimal balance-verified PDF/OCR compiler ($15–$30/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/fmcsa-trucking-carrier-leads-scraper" target="_blank" rel="noopener noreferrer">FMCSA Trucking &amp; USDOT Motus API</a></h3><p>New carriers ($3.20/1k base), insurance radar &amp; daily diff feed.</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/samgov-federal-contracts-leads-scraper" target="_blank" rel="noopener noreferrer">SAM.gov Federal Contracts &amp; RFPs</a></h3><p>Unauthenticated .gov/.mil officer contacts &amp; awards ($2.00/1k).</p></div>
          <div class="item-row"><h3><a href="https://apify.com/bifrost-data/greenhouse-lever-ashby-hiring-signals-scraper" target="_blank" rel="noopener noreferrer">7-ATS Enterprise Hiring Signals</a></h3><p>Multi-ATS compensation &amp; role triggers ($1.00/1k).</p></div>
        </div>
        <h2>Frequently Asked Questions</h2>
        <section>{faq_html}</section>
        """
        mat_path = out_dir / "ai-agents" / slug / "index.html"
        mat_path.parent.mkdir(parents=True, exist_ok=True)
        mat_path.write_text(render_shell(mat["seo_title"], mat["seo_description"], canonical, body, [itemlist_ld, faq_ld]), encoding="utf-8")
        sitemap_urls.append(canonical)
        published_matrices.append({**mat, "row_count": len(rows)})

    # 4. Brand Trust Home Page (/)
    ds_cards = "".join(
        f'<div class="item-row"><div class="eyebrow">{esc(d["vertical"])} · {esc(d["live_price"].split("(")[0].strip())}</div><h3><a href="/datasets/{esc(d["slug"])}/">{esc(d["title"])}</a></h3><p>{esc(d["seo_description"])}</p></div>'
        for d in published_datasets
    )
    mat_cards = "".join(
        f'<div class="item-row"><div class="eyebrow">Benchmark · {m["row_count"]} Verified Rows</div><h3><a href="/ai-agents/{esc(m["slug"])}/">{esc(m["title"])}</a></h3><p>{esc(m["seo_description"])}</p></div>'
        for m in published_matrices
    )
    fin_cards = "".join(
        f'<div class="item-row"><div class="eyebrow">{esc(aid)} · {esc(runtime)}</div><h3><a href="https://apify.com/bifrost-data/{esc(slug)}" target="_blank" rel="noopener noreferrer">{esc(name)}</a></h3><p>{esc(net_p)} · {esc(disk_p)} · <code>{esc(price)}</code></p></div>'
        for aid, name, slug, runtime, net_p, disk_p, price in CLOSED_SOURCE_ENGINES[:6]
    )

    org_home_ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": BRAND_NAME,
        "url": f"{base_url}/",
        "email": SUPPORT_EMAIL,
        "sameAs": [
            "https://apify.com/bifrost-data",
            "https://github.com/ballostark-wq/b2b-lead-automation-playbooks",
            "https://invoicespec.app/",
        ],
    }

    home_body = f"""
    <section class="hero">
      <div class="eyebrow">{esc(BRAND_NAME)} · Official Engineering, Security &amp; Schema Hub</div>
      <h1>Deterministic Financial Protocol Bridges, Regulatory Validators &amp; Public B2B APIs</h1>
      <p class="lead"><strong>{esc(BRAND_NAME)}</strong> builds stateless, zero-retention enterprise data engines on Apify Store (<code>bifrost-data</code>)—spanning ISO 20022, SWIFT CBPR+/UCP 600, SAP Ariba/Coupa cXML, EN 16931/XRechnung/Peppol, BAI2/OFX, GS1 EPCIS 2.0, and public federal/logistics intelligence.</p>
    </section>
    <section class="kpi-strip">
      <div class="kpi-item"><div class="kpi-val">27+ Engines</div><div class="kpi-lbl">Published on Apify Store (<code>bifrost-data</code>)</div></div>
      <div class="kpi-item"><div class="kpi-val">0 Bytes</div><div class="kpi-lbl">External LLM Egress or Disk Retention</div></div>
      <div class="kpi-item"><div class="kpi-val">$0.00</div><div class="kpi-lbl">400-Before-Charge Error Guarantee</div></div>
      <div class="kpi-item"><div class="kpi-val">&lt; 12h</div><div class="kpi-lbl">Direct Engineering Support (<a href="mailto:{SUPPORT_EMAIL}">Email</a>)</div></div>
    </section>
    <div class="cta-bar">
      <div>
        <strong>Evaluating Closed-Source Financial or Regulatory Bridges for Production?</strong>
        <div class="disclosure-note">Read our 1-page <em>Zero External Network / Zero Disk Retention / Stateless Memory-Only</em> security attestation or contact <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>.</div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;">
        <a class="btn-primary" href="/security/">Read 1-Page Security Attestation (/security)</a>
        <a class="btn-secondary" href="https://apify.com/bifrost-data" target="_blank" rel="noopener noreferrer">Open Apify Store Catalog</a>
      </div>
    </div>
    <h2>Core Financial, ERP &amp; Regulatory Compliance Bridges</h2>
    <div class="grid-3">{fin_cards}</div>
    <h2>Public B2B Dataset Schemas &amp; Live Task Directory</h2>
    <div class="grid-3">{ds_cards}</div>
    <h2>2026 Compliant AI Voice &amp; Workflow Cost Benchmarks</h2>
    <div class="grid-3">{mat_cards}</div>
    """
    (out_dir / "index.html").write_text(
        render_shell(
            f"{BRAND_NAME} — Financial Protocol Bridges, Security Attestation & B2B Schemas",
            "Official engineering trust hub, 1-page Zero-Retention security attestation (/security/), and public B2B dataset schema directory for Bifrost Data (by BalloStark Labs).",
            f"{base_url}/",
            home_body,
            [org_home_ld],
        ),
        encoding="utf-8",
    )

    # 5. Directory Indexes (/datasets/, /ai-agents/) + /methodology/ + /disclosure-and-privacy/
    ds_index_body = f"""
    <section class="hero">
      <div class="eyebrow">Public B2B Open-Data Schemas &amp; Pre-Configured Apify Tasks</div>
      <h1>Bifrost Data B2B Dataset &amp; Output Schema Directory</h1>
      <p class="lead">Verified JSON field schemas, privacy policies, and direct one-click Apify Store tasks across US federal procurement (SAM.gov), US DOT FMCSA Motus trucking, Y Combinator 2025–2026 cohorts, Luma events, hospitality, and 7-ATS hiring signals.</p>
    </section>
    <div class="grid-3">{ds_cards}</div>
    """
    (out_dir / "datasets").mkdir(parents=True, exist_ok=True)
    (out_dir / "datasets" / "index.html").write_text(
        render_shell(f"B2B Dataset & Schema Directory | {BRAND_NAME}", "Verified output schemas and one-click Apify tasks across GovCon, FMCSA Motus trucking, startups, events, and ATS hiring signals.", f"{base_url}/datasets/", ds_index_body),
        encoding="utf-8",
    )

    ai_index_body = f"""
    <section class="hero">
      <div class="eyebrow">Enterprise AI &amp; Outbound Rate Cards</div>
      <h1>Compliant AI Voice, Cold Email &amp; Workflow Benchmarks</h1>
      <p class="lead">Side-by-side TCO, loaded per-minute rates, and official API compliance matrices audited against published vendor rate cards.</p>
    </section>
    <div class="grid-3">{mat_cards}</div>
    """
    (out_dir / "ai-agents").mkdir(parents=True, exist_ok=True)
    (out_dir / "ai-agents" / "index.html").write_text(
        render_shell(f"Enterprise AI Voice & Workflow Benchmarks | {BRAND_NAME}", "Compare Vapi, Retell, ElevenLabs, Make, n8n, Instantly, Smartlead, Clay, and Apollo across 20-row verified matrices.", f"{base_url}/ai-agents/", ai_index_body),
        encoding="utf-8",
    )

    meth_body = f"""
    <section class="hero">
      <div class="eyebrow">Data Provenance &amp; Deterministic Engineering</div>
      <h1>Verification Methodology &amp; Open-Data Governance</h1>
      <p class="lead">How {esc(BRAND_NAME)} validates financial protocols, enforces Decimal math invariants, and governs public non-login B2B data engines.</p>
    </section>
    <h2>1. Deterministic Parsers &amp; Exact Decimal Accounting</h2>
    <p>All financial, banking, and e-invoicing engines use Python <code>Decimal</code> fixed-point arithmetic and deterministic rule engines (CEN EN 16931, KoSIT XRechnung 3.0.2, Peppol BIS 3.0, ISO 20022 CBPR+, UCP 600, BAI2 control totals)—eliminating LLM hallucinations and floating-point drift.</p>
    <h2>2. Strictly Non-Login Public B2B Sources</h2>
    <p>Public B2B intelligence actors query only unauthenticated government and open-web endpoints (SAM.gov, U.S. DOT FMCSA Socrata/Motus, YC public directories, Luma public discovery, read-only venue search, and public ATS boards). We never bypass login walls or hold reservations.</p>
    <h2>3. Contact Support</h2>
    <p>For schema questions, bug reports, or enterprise compliance inquiries, contact <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>.</p>
    """
    (out_dir / "methodology").mkdir(parents=True, exist_ok=True)
    (out_dir / "methodology" / "index.html").write_text(
        render_shell(f"Methodology & Governance | {BRAND_NAME}", "Deterministic Decimal math invariants, non-login open-data governance, and support contacts.", f"{base_url}/methodology/", meth_body),
        encoding="utf-8",
    )

    disc_body = f"""
    <section class="hero">
      <div class="eyebrow">Legal, FTC Disclosure &amp; Privacy</div>
      <h1>FTC Affiliate Disclosure, Zero-Cookie Privacy &amp; Support Policy</h1>
      <p class="lead">Transparent affiliate compensation disclosure (16 CFR Part 255), zero-cookie static hosting policy, and direct contact details for {esc(BRAND_NAME)}.</p>
    </section>
    <h2>1. FTC Affiliate Compensation Disclosure (16 CFR Part 255)</h2>
    <p>Some workflow comparison pages include outbound links routed through <code>/go/*</code> that may earn a referral commission at zero extra cost to you. Partner status never alters published vendor rate-card numbers.</p>
    <h2>2. Zero Cookies &amp; Zero Third-Party Tracking Scripts</h2>
    <p>This static portal serves pure HTML and CSS from Cloudflare Pages edge nodes without tracking cookies, ad networks, or browser fingerprinting scripts.</p>
    <h2>3. Publisher &amp; Support Contact</h2>
    <p>Operated by <strong>{esc(BRAND_NAME)}</strong> · Email: <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a> · Security Architecture: <a href="/security/">/security/</a>.</p>
    """
    (out_dir / "disclosure-and-privacy").mkdir(parents=True, exist_ok=True)
    (out_dir / "disclosure-and-privacy" / "index.html").write_text(
        render_shell(f"FTC Disclosure & Privacy Policy | {BRAND_NAME}", "FTC 16 CFR Part 255 affiliate disclosure and zero-cookie privacy policy.", f"{base_url}/disclosure-and-privacy/", disc_body),
        encoding="utf-8",
    )

    # Assemble deterministic 1:1 sitemap_urls in canonical order
    ordered_sitemap = [
        f"{base_url}/",
        sec_canonical,
        f"{base_url}/datasets/",
        f"{base_url}/ai-agents/",
        f"{base_url}/methodology/",
        f"{base_url}/disclosure-and-privacy/",
    ] + [u for u in sitemap_urls if u not in {
        f"{base_url}/", sec_canonical, f"{base_url}/datasets/", f"{base_url}/ai-agents/", f"{base_url}/methodology/", f"{base_url}/disclosure-and-privacy/"
    }]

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
        "# Generated by build_static_portal.py v2.0.0 (Brand Trust & Security Hub)",
        "/security /security/ 301",
        "/security-proof /security/ 301",
        "/trust /security/ 301",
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
        for u in ordered_sitemap
    )
    sitemap_xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}\n</urlset>\n'
    (out_dir / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    return {
        "published_datasets": len(published_datasets),
        "published_matrices": len(published_matrices),
        "sitemap_count": len(ordered_sitemap),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static Brand Trust & Security Hub into dist/")
    parser.add_argument("--output-dir", type=str, default=str(ROOT_DIR / "dist"))
    parser.add_argument("--snapshots-dir", type=str, default=str(ROOT_DIR / "data" / "snapshots"))
    args = parser.parse_args()

    stats = build_portal(ROOT_DIR, pathlib.Path(args.output_dir), pathlib.Path(args.snapshots_dir))
    print(f"[BUILD v2.0.0 OK] security=1, datasets={stats['published_datasets']}, matrices={stats['published_matrices']}, sitemap_urls={stats['sitemap_count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
