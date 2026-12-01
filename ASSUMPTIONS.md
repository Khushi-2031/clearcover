# Assumptions

Decisions taken where the specification (CC-SRS-003) was silent or the build environment required it.

## Product
- Built as a single static web page (mobile-first) instead of an Expo Android app, so it can be demonstrated from a link and hosted on Vercel. All P0 flows from the spec are present.
- Phone + OTP login (SCR-03) is skipped; the spec allows "Skip for now" in the pre-test build.
- App PIN (US-17) is shown as a preview only; a browser page cannot lock itself securely.
- Add policy (SCR-07/08) supports photo, PDF/image upload, manual entry and the sample policy. Only insurer, policy number, sum insured and valid-till are required (AC-05.2).
- Digital PDFs are read on the device with pdf.js to pre-fill fields, each marked "Read from your PDF. Please check." Photos and scanned PDFs are attached but not read (OCR is Phase 2 in the spec).
- Uploaded files are stored in the browser's IndexedDB, max 5 files per upload and 15 MB each. "Delete all my data" also deletes them.
- Fields left blank show "not added / Ask your insurer" (BR-05). The estimator then assumes that limit does not apply and says so on screen.
- Data is stored in browser localStorage instead of SQLite / SecureStore. "Delete all my data" clears it.
- Text-to-speech uses the browser's speech engine; if no Gujarati/Hindi voice exists the app says "Audio not available on this phone".

## Language
- Gujarati and Hindi strings are drafts written for this prototype and need native-speaker review (spec rule 8). Glossary explanations are shown in English for gu/hi in this draft.

## Estimator (BR-01)
- Implemented exactly as specified; unit cases T1–T4 match (T1: insurer ₹65,700, user ₹42,300; T2: ₹84,600 / ₹14,400; T3: not payable; T4: insurer capped at ₹50,000).
- Delivery uses the sample policy's sub-limits: ₹25,000 normal, ₹40,000 caesarean.

## Compare and Fit check
- Insurers are listed A–Z with no ranking, no premiums, no "best" labels and no lead capture, to stay neutral (IRDAI web-aggregator and advertising rules).
- "Reinsurance" in the request was read as insurer financial strength, shown as the IRDAI solvency ratio (control level 1.5).
- Suggested cover is a ClearCover rule of thumb: ₹10 lakh metro / ₹7 lakh tier-2 / ₹5 lakh town, +₹2.5 lakh per person beyond two, +₹5 lakh if the eldest is 45+, rounded up to the next ₹5 lakh. It is not a regulation or advice.
- Plans "meeting your must-haves" are matched on published features only and listed A–Z.

## Regression model
- The model report screen was removed from the app at the owner's request; the Fit check shows plain-language factor effects only.
- Dataset is synthetic (Kaggle S4E12) and not Indian; premium units are unspecified.
- ₹6 lakh household income is mapped to the dataset's median income; other incomes scale proportionally.
- Health score is not asked (privacy, CI-12) and is held at the dataset median.
- Gender, education, credit score, vehicle age and property type are excluded from the model as irrelevant or unfair for this use.
- Missing numeric values filled with the median, with a "missing" indicator where more than 5% were blank. 80/20 split, random seed 42.
