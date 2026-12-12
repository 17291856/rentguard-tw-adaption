# Hackyard × Adaption Dataset Challenge — Final Submission Kit (`RentGuard-TW`)

> **Deadline**: `Dec 15, 2026 11:59 PM IST` = **Taipei `2026-12-16 02:29`**  
> **Critical Official Rule**: *"Submit once, on one platform only: the Unstop listing, or your team page in the Hackyard app at `app.hackyard.org/e/adaption-labs`. Share one link to your work that contains everything listed above."*  
> (**Do NOT submit on both Hackyard and Unstop.**)

---

## 1. Pre-Submit Verification Status

| Check | Status | Details |
| :--- | :--- | :--- |
| **Account Verification Google Form** | **SUBMITTED** | Confirmed live response (`"我們已經收到您回覆的表單。"`) under `a0902028305@gmail.com` (`RentGuard-TW`, 2-page PDF `adaption-account-verification.pdf`) |
| **Public GitHub Repo** | **HTTP 200** | https://github.com/17291856/rentguard-tw-adaption (public signed-out verified) |
| **Live Interactive Demo (Vercel)** | **HTTP 200** | https://demo-psi-beige.vercel.app (public signed-out verified) |
| **Adaption Platform Run** | **VERIFIED** | Seed ID `5079ee06-f3fc-42b2-8864-0f76d40e4a30` -> Improved ID `63b7de89-8d10-4913-9585-95ee45524885` (`2.0 Credits` spent, `998` remaining) |
| **Automated Unit Tests (`unittest`)** | **3/3 PASS** | `tests/test_dataset.py` |
| **Official 6-Item Submission Audit** | **6/6 PRESENT** | Original dataset, improved dataset, before/after evals, README (use case, Adaption usage, source & license, results, limitations, team member `Cheng-En Jheng`), live demo URL, optional model training explicitly documented as omitted |

---

## 2. Copy-Paste Ready Submission Fields (Official Platform Form)

### Project Title *(75 chars, limit 120)*
```text
RentGuard-TW — Bilingual Taiwan Residential Tenant-Rights Instruction Dataset
```

### Short One-Liner / Tagline *(147 chars)*
```text
200-row zh-TW/EN Taiwan residential lease instruction dataset upgraded with Adaption (+78.0% official score, 0.57 -> 9.74 statutory audit, Zero-PII).
```

### Primary Single Submission Link *(Share one link containing everything)*
```text
https://github.com/17291856/rentguard-tw-adaption
```

### Live Demo Link
```text
https://demo-psi-beige.vercel.app
```

### Suggested Platform Tags *(5/5)*
```text
adaption, dataset, zh-tw, taiwan-law, evaluation
```

### Full Project Write-Up / Description *(Copy-paste into Body / Description field)*
```text
PROBLEM & VALUE:
Open-source Chinese instruction datasets overwhelmingly reflect PRC law (民法典 / 12345 hotline) rather than Taiwan law (zh-TW). Both local Taiwanese renters and foreign residents urgently need accurate, actionable legal guidance against unlawful excess deposits (>2 months' rent), overcharged electricity rates, illegal bans on household registration or Taiwan's NT$300B rental subsidy, and repair disputes.

HOW WE USED ADAPTION:
Starting from 200 original, zero-PII Taiwan residential lease disputes across 8 categories (25 scenarios each, median 38-char forum answers), we ran Adaption's Adaptive Data SDK (adaption==0.21.0, Seed ID 5079ee06-f3fc-42b2-8864-0f76d40e4a30 -> Improved ID 63b7de89-8d10-4913-9585-95ee45524885, 2.0 Credits) with a custom Taiwan statutory Blueprint (《租賃住宅市場發展及管理條例》 / 《住宅租賃契約應約定及不得約定事項》), Hallucination Mitigation, Safety Analysis, Deduplication, Prompt Rephrase, and Reasoning Traces. Model training via AutoScientist was intentionally omitted per challenge optionality.

MEASURABLE BEFORE / AFTER IMPROVEMENT:
- Adaption Official Evaluation (datasets.get_evaluation()): 5.0 (Grade D) -> 8.9 (Grade B), +78.0% (Completion Quality 3.64 -> 9.33, +156.3%).
- Independent Deterministic Taiwan Statute Rubric (N=200): 0.57 -> 9.74, 4-section actionable format 0% -> 100%, Taiwan statute grounding & 1950/消保官/調解委員會 escalation path 0% -> 100%, Zero PRC contamination 100% (0/200), Zero PII 100%.

WHAT'S INCLUDED:
Public GitHub repo (https://github.com/17291856/rentguard-tw-adaption) contains original & improved datasets (JSONL + CSV, CC BY 4.0), pipeline & deterministic evaluation scripts (MIT), official & custom JSON reports, interactive Vercel before/after explorer (https://demo-psi-beige.vercel.app), unit tests (3/3 pass), data sources/licenses, and documented limitations. Participant: Cheng-En Jheng (Solo).
```

---

## 3. Team & Registration Reference Metadata
- **Registered Email (Hackyard & Adaption)**: `a0902028305@gmail.com`
- **Team / Entry Name**: `RentGuard-TW` (Solo `1` member, `Created before this challenge`)
- **Hackyard Registration Note**: Confirmed registered on `hackyard.org/events/adaption-labs/register` (`STEP 3 OF 3`). *Minor optional polish*: your Country input currently reads `"Tawan"` — feel free to fix to `"Taiwan"` and click `Save changes` if convenient.

---

## 4. One-Platform Final Submit Guide for Ivan (Before `2026-12-16 02:29` Taipei)

> **Why inspect before choosing**: As of `2026-12-12`, Ivan registered on **Hackyard**, while the **Hackyard app** page (`app.hackyard.org/e/adaption-labs`) currently displays a stale `6 Dec` timer (`No open challenge to enter` when signed out), whereas **Unstop** shows `Project Submission` open until `16 Dec 26, 02:29 AM`.

1. **First check Hackyard (Primary, since you registered there)**:
   - Open `https://app.hackyard.org/e/adaption-labs` in `TaskSpace 25` and sign in with `a0902028305@gmail.com`.
   - Look for your **team submission / Ship project** option and check if `Challenge` dropdown lets you select `Adaption Dataset Challenge` once signed in.
   - If YES -> paste **Title**, **Write-Up**, **GitHub Link (`Repo`)**, **Vercel Link (`Live link`)**, and **Tags**, verify, and submit **ONLY on Hackyard**.
2. **Fallback ONLY if Hackyard's stale Dec 6 timer blocks submission after login**:
   - Open the **Unstop** tab (`https://unstop.com/hackathons/adaption-dataset-challenge-hackyard-technologies-pvt-limited-1799281`), sign in, paste the single link `https://github.com/17291856/rentguard-tw-adaption` + summary above, and submit **ONLY on Unstop** (never double-submit).
