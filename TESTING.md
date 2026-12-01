# Testing

Run: `python tests/e2e_test.py index.html` (Playwright, Chromium).

**Result on 1 Dec 2026: 186 / 186 (e2e) and 43 / 43 (add policy) checks passed, 0 page errors.**
Each flow was run in 3 languages (English, Gujarati, Hindi) × 2 widths (390 px phone, 1280 px desktop).

| Area | Acceptance criterion | Check |
|---|---|---|
| Onboarding | AC-01.1/01.2 language first, persists | Language chosen, used on every later screen |
| Onboarding | AC-02.1 neutrality + anti-fraud before data entry | "OTP" message visible on trust screen |
| Onboarding | AC-04.1 cashless myth-buster | 4 cards answered, score shown |
| Home | "What you may still pay" | Shows ₹42,300 for the sample bill |
| Emergency | AC-11.1/11.2 one tap, policy number, steps | Sheet opens with SMP-2026-004512 |
| Policy | AC-07.1/07.2 CIS order, trust labels | Card flips; term explainer opens and closes |
| Estimator | AC-13.2 BR-01 test cases | T1 ₹65,700 / ₹42,300; T2 ₹84,600 / ₹14,400 |
| Estimator | AC-13.3 waiting period | Shows "Likely not payable" |
| Estimator | Sub-limit | Delivery applies sub-limit line |
| Checklist | AC-09.1 tickable, persists | Tick updates progress; discharge list loads |
| Compare | Insurer data | 31 insurers; Public filter shows 4 |
| Compare | Plan library | 15 plans |
| Compare | Fit check | Recalculates cover and structure on input |
| Compare | Model tab removed | Only Insurers, Plans, Fit check remain; Fit check uses plain words |
| Add policy | AC-05.1 four ways to add | Photo, upload, manual, sample shown |
| Add policy | AC-05.2 4 required fields | Errors shown when blank |
| Add policy | PDF pre-fill | Fictional schedule fills 17 fields: policy no., sum insured, dates, co-pay, room rent, waiting periods, TPA, helplines, grievance email |
| Add policy | AC-05.3 help | "Where do I find this?" on key fields |
| Add policy | SCR-08 review + green tick | Review shows values; save shows confirmation |
| Add policy | App uses your policy | Home, card, summary, estimator (₹25,600 for demo), emergency, complaint letter all switch |
| Add policy | Persistence, edit, documents | Survives reload; edit keeps documents; add/delete document works |
| Add policy | BR-05 missing data | Summary shows "not added"; estimator warns |
| Complaint | AC-14.1/14.2 letter + order enforced | Letter updates live; ladder steps unlock in order |
| Search | AC-16.1 Roman, native-script search | "ko pement", "room bhadu", "को-पेमेंट", "કો-પેમેન્ટ", "ombudsman" all found |
| Compliance | Register | 9 items listed |
| Settings | Text size | Extra large sets 20 px base |
| Layout | NFR-U3 no overflow | No horizontal scroll at 390 px or 1280 px |
| Privacy | AC-18.1 delete all data | Returns to first-run language screen |

Not automated: TalkBack/screen-reader walkthrough, real-device TTS voices, 200% Android system font scaling. Check these on a phone before user testing.
