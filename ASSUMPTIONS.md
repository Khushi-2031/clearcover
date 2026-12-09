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

## Scope changes
- The Compare section (insurer data, plan library, fit check, regression model) was removed at the owner's request to keep the app simple for first-time users.
- Text was cut to the minimum on every screen; detail sits behind taps (folded sections, term explainers). Trust labels appear once per summary rather than on every row.
- The compliance register moved to a short "About ClearCover" list in Settings.
