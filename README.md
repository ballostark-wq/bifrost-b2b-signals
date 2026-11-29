# Bifrost B2B Signals & Compliant AI Agent Stack Portal (`v1.0.0`)

Zero-JS, zero-hosting-cost (`$0`) static data directory and enterprise AI/outbound benchmark portal built for **Cloudflare Pages** + twice-weekly **GitHub Actions**.

## Key Architecture Guarantees (`SYSTEM_PRINCIPLES.md v1.1`)
- **Hard 20-Row Quality Floor**: `scripts/verify_dist_gate.py` blocks any dataset or benchmark page with fewer than `20` unique verified rows from entering `dist/` or `sitemap.xml` (`0%` thin-page spam risk).
- **Zero-Cost 3-Tier Snapshot Engine**: `scripts/fetch_live_samples.py` reads completed public Apify task datasets (`$0` compute) and falls back to zero-proxy Direct HTTP against official public JSON feeds (`SAM.gov`, `Y Combinator`, `US DOT FMCSA`, `Luma`, read-only `Resy/MICHELIN`, and `Greenhouse/Lever/Ashby`).
- **One-Pass Affiliate Reviewer Readiness**: Ships in `clean_review` mode with explicit FTC `16 CFR Part 255` disclosure (`/disclosure-and-privacy/`), methodology documentation (`/methodology/`), and `/go/*` `X-Robots-Tag: noindex, nofollow` rules in `_headers`.

## 3-Minute Launch Commands (Windows PowerShell)
```powershell
# 1. Unzip package and run one-click local verification + GitHub sync
.\deploy_portal_to_github_and_cf.ps1

# 2. Register Cloudflare Pages Free-Plan Secrets once (enables Tuesday/Friday unmanned deploys)
gh secret set CLOUDFLARE_API_TOKEN -R ballostark-wq/bifrost-b2b-signals
gh secret set CLOUDFLARE_ACCOUNT_ID -R ballostark-wq/bifrost-b2b-signals
gh workflow run build_and_deploy_pages.yml -R ballostark-wq/bifrost-b2b-signals
```
