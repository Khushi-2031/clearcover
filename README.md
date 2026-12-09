# ClearCover

A neutral, mobile-first web app that helps first-time health-insurance policyholders in India understand what "cashless" really covers, estimate what they may still pay, prepare for hospital admission, and complain through the official route.

Prototype for *Strategic Storytelling & CX Metrics* (problem statement and specification by Mrigank Dutta). Release 0.1 "Pre-test build" with sample data only.

> ClearCover is an independent information tool. It is not an insurer, broker, web aggregator or TPA, and does not sell, rank or recommend insurance. Estimates are illustrative; the insurer decides every claim. Not medical or legal advice.

## Features

| Area | What it does |
|---|---|
| Onboarding | Language first (ગુજરાતી / हिन्दी / English), short trust screen, 4-card "Myth or fact?" on cashless |
| Home | What you may still pay, one-tap Emergency card, 4 shortcuts |
| Add policy | Photo, PDF/image, manual entry or sample. Digital PDFs are read on the device to pre-fill. 3 short steps, review, saved tick |
| My Policy | Policy card, 4 key numbers (cover, co-pay, room limit, existing-illness wait), details folded away |
| Hospital | Bill estimator (two sliders; more options folded away) and admission / emergency / discharge checklists |
| Help | 3-step complaint path (insurer → Bima Bharosa → Ombudsman) with a ready letter; word search |
| Settings | Language, text size, app lock, About, delete all data |

Design: minimal and low-text for first-time policyholders. Details sit behind taps.

All data stays in the browser: details in localStorage, uploaded documents in IndexedDB. No backend and no analytics. Network is used only for Google Fonts and, when a PDF is uploaded, to load the pdf.js reader from cdnjs (the PDF itself never leaves the device).

To try the PDF auto-fill, upload `tests/fixtures/ClearCover_demo_policy_schedule.pdf` (a fictional policy).

## Run locally

It is one static file. Open `index.html` in a browser, or serve the folder:

```bash
npx serve .
# or
python3 -m http.server 8000
```

## Deploy to Vercel

**Option A: from GitHub (recommended)**
1. Push this folder to a new GitHub repository (steps below).
2. Go to vercel.com → Add New → Project → Import the repository.
3. Framework preset: **Other**. Build command: *leave empty*. Output directory: *leave empty* (root).
4. Click Deploy. Your app will be live at `https://<project-name>.vercel.app`.

**Option B: Vercel CLI**
```bash
npm i -g vercel
vercel        # first deploy (preview)
vercel --prod # production
```

## Push to GitHub

```bash
cd clearcover
git init
git add .
git commit -m "ClearCover 0.1 pre-test build"
git branch -M main
git remote add origin https://github.com/<your-username>/clearcover.git
git push -u origin main
```

## Project structure

```
clearcover/
├── index.html          # the whole app (HTML, CSS, JS, data)
├── vercel.json         # static hosting config + security headers
├── tests/
│   ├── e2e_test.py     # end-to-end test, 3 languages × 2 widths (162 checks)
│   ├── upload_test.py  # add-policy flow test (40 checks)
│   └── fixtures/       # fictional policy PDF and e-card image
├── ASSUMPTIONS.md
├── TESTING.md
└── README.md
```

## Sources

- IRDAI Master Circulars 2024 (Protection of Policyholders' Interests; Health Insurance): 1-hour cashless decision, 14-day grievance reply
- Insurance Ombudsman Rules 2017 (amended 2023): free, within 1 year, claims up to ₹50 lakh
- Bima Bharosa: bimabharosa.irdai.gov.in, toll-free 155255 / 1800 4254 732
- DPDP Act 2023 and DPDP Rules 2025

Checked Dec 2026. Verify before any real-world use.

## Testing

```bash
pip install playwright && playwright install chromium
python tests/e2e_test.py index.html
python tests/upload_test.py index.html
```

See `TESTING.md` for the latest results.
