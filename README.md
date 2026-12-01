# ClearCover

A neutral, mobile-first web app that helps first-time health-insurance policyholders in India understand what "cashless" really covers, estimate what they may still pay, prepare for hospital admission, and complain through the official route.

Prototype for *Strategic Storytelling & CX Metrics* (problem statement and specification by Mrigank Dutta). Release 0.1 "Pre-test build" with sample data only.

> ClearCover is an independent information tool. It is not an insurer, broker, web aggregator or TPA, and does not sell, rank or recommend insurance. Estimates are illustrative; the insurer decides every claim. Not medical or legal advice.

## Features

| Area | What it does |
|---|---|
| Onboarding | Language first (ગુજરાતી / हिन्दी / English), trust and anti-fraud message, consent, 4-card "Myth or fact?" on cashless |
| Home | "You may still pay" amount, one-tap Emergency card, policyholder rights (1-hour cashless decision, 3-hour discharge approval) |
| Add policy | Take photo, upload PDF/image, enter manually, or use the sample. Digital PDFs are read on the device to pre-fill the form. 3 steps (Basics → Limits → Contacts & family) with "Where do I find this?" help, review screen, saved confirmation |
| My Policy | Your policy or the sample (switchable), flip card, documents, plain-language summary in CIS order; anything not added shows "Ask your insurer" |
| Hospital | Out-of-pocket estimator (room-rent proportionate deduction, co-pay, sub-limits, consumables, sum-insured cap); planned / emergency / discharge checklists |
| Compare | 31 insurers A–Z (health ICR, solvency, claims settled, paid within 3 months); 15-plan feature library; profile-based Fit check showing what moves premiums |
| Help | Complaint ladder (insurer → Bima Bharosa → Ombudsman) with ready letter; glossary with Roman-script search and text-to-speech; compliance register |
| Settings | Language, text size (Normal / Large / Extra large), delete all data |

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
├── model/
│   ├── fit.py          # regression + classification analysis
│   └── model.json      # exported weights and metrics used by the app
├── tests/
│   ├── e2e_test.py     # end-to-end test, 3 languages × 2 widths (186 checks)
│   ├── upload_test.py  # add-policy flow test (43 checks)
│   └── fixtures/       # fictional policy PDF and e-card image
├── ASSUMPTIONS.md
├── TESTING.md
└── README.md
```

## The regression model

The Fit check uses these weights to show which factors push premiums up or down. The statistics below are documentation only; they are not shown in the app.

`model/fit.py` fits a multiple linear regression on `log(1 + Premium Amount)` from the Kaggle Playground Series S4E12 dataset ("Regression with an Insurance Dataset"), and evaluates it as a high/low-premium classifier and a policy-type classifier.

| Metric | Value |
|---|---|
| R² / Adjusted R² | 0.0075 / 0.0069 |
| F-statistic | 13.15 (p < 0.0001) |
| Test R² / 5-fold CV R² | 0.0042 / 0.0059 ± 0.0015 |
| Classifier accuracy / precision / recall / F1 | 0.525 / 0.521 / 0.531 / 0.526 |
| ROC AUC | 0.537 |
| Policy-type classifier accuracy / AUC | 0.331 / 0.503 |

Finding: the variables are jointly significant but explain under 1% of premium variation, and policy type cannot be predicted from the profile. The app therefore uses the model to explain what moves premiums, and uses transparent need-based rules for the Fit check.

To reproduce, download `train.csv` from https://www.kaggle.com/competitions/playground-series-s4e12/data (or a sample of it), then:

```bash
pip install pandas numpy statsmodels scikit-learn
python model/fit.py train.csv model/out.json
```

The app's numbers come from a 50,000-row published sample (`data/sample_insurance_premium_dataset.csv` in github.com/narendrakalam2001/insurance-premium-prediction-mlops). The CSV is not included here.

## Data sources

- IRDAI Annual Report 2024-25: Statement 10 (health incurred claims ratio), Statement 12 (solvency ratios, March 2025)
- IRDAI Handbook on Indian Insurance Statistics 2024-25: claims paid within 3 months (as reported by News4Bharat)
- Claims settled by number, all lines: compiled by Algates Insurance from IRDAI data
- Plan features: MyEazyInsurance comparison of 15 Indian health plans (2025)
- IRDAI Master Circulars 2024 (Protection of Policyholders' Interests; Health Insurance), Insurance Ombudsman Rules 2017 (amended 2023), DPDP Act 2023 and DPDP Rules 2025
- Bima Bharosa: bimabharosa.irdai.gov.in, toll-free 155255 / 1800 4254 732

Figures were checked on 1 Dec 2026. Verify before any real-world use.

## Testing

```bash
pip install playwright && playwright install chromium
python tests/e2e_test.py index.html
python tests/upload_test.py index.html
```

See `TESTING.md` for the latest results.
