# UCC CRM: treatment centers with UCC filings

A static site listing addiction and mental health treatment facilities in Kentucky, Indiana and Ohio. Each facility is matched against state UCC lien records, and the ones with merchant-cash-advance (MCA) lenders on file are flagged first.

The live site is served by GitHub Pages from the `main` branch root.

## Status
- **Kentucky:** UCC filings searched (Nov 30, 2026) through the free Kentucky Secretary of State UCC index.
- **Indiana:** not searched yet. INBiz has a CAPTCHA, so it needs a manual or browser-assisted search, or the state's bulk UCC file.
- **Ohio:** not searched yet. The Ohio SOS site blocks automated requests, so it needs the same treatment as Indiana.

## Files
- `index.html`: the site.
- `data.json`: facilities, locations and matched UCC filings.
- `scripts/`: the pipeline that builds `data.json`:
  - `fetch.py` pulls facilities from SAMHSA FindTreatment.gov.
  - `ky_run.py` searches Kentucky UCC filings.
  - `classify.py` sorts lenders by type.
  - `build.py` writes `data.json`.

## Signals
- **Hot:** 2+ MCA filings in the last 24 months, or 2+ different MCA lenders with active filings.
- **Warm:** one active MCA filing, or a recent filing by a filing agent ("as representative").
- **Cool:** only bank, equipment, supplier or SBA filings.
- **Targets:** for-profit facilities that aren't hospitals or VA sites.

Filings are matched by name, so confirm a filing on the state site before acting on it. A UCC filing shows a secured debt, not its amount or whether it's in default.

## Notes and call tracking
Notes save in each visitor's own browser (localStorage) and are never uploaded. Use **Save backup** and **Load backup** to move them between computers or people, and **Download notes (CSV)** for a spreadsheet.
