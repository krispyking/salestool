# SalesTOOL — landing page

Landing page for SalesTOOL — the TAM-builder and target-company tool for APAC B2B sales teams.

**Live:** https://krispyking.github.io/salestool/

Single static file, no build step, no external dependencies. Served via GitHub Pages from `main`.

## TAM builder (beta)

**Live:** https://krispyking.github.io/salestool/tam/

The beta page reads `tam/data.json` in the browser: a criteria-matched view of the
ACRA company spine (35,831 live local software/IT companies). To rebuild the data
from the local spine:

```sh
python3 site/tam/build_data.py \
  --db "$HOME/Library/Application Support/SalesTool-spine/spine.db" \
  --out site/tam/data.json
```

## Domain

**No custom domain is configured, deliberately.**

`salestool.io` expired on 28 September 2024 (renewal payments failed at Squarespace) and was
re-registered by a third party on 29 May 2026. It is not ours, so GitHub Pages is left on the
`krispyking.github.io/salestool/` URL.

Important: do **not** set a custom domain in Pages settings or add a `CNAME` file while
`salestool.io` is not ours — GitHub Pages will 301-redirect the github.io URL to that domain and
take the working page offline (this happened on 2026-12-16 and was reverted the same day).

If a domain is bought later: set it in Pages settings **after** the DNS records point at
`krispyking.github.io`.
