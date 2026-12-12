# Hackyard × Adaption Dataset Challenge Submission Copy

- **Project Name**: `RentGuard-TW`
- **Tagline**: `Bilingual Taiwan Residential Tenant-Rights Instruction Dataset (zh-TW + EN) Built & Audited with Adaption`
- **Public GitHub Repository**: https://github.com/17291856/rentguard-tw-adaption
- **Live Interactive Before/After Demo**: https://demo-psi-beige.vercel.app
- **Adaption Platform Dataset ID**: `63b7de89-8d10-4913-9585-95ee45524885` (Seed: `5079ee06-f3fc-42b2-8864-0f76d40e4a30`, `2.0 Credits` consumed)

## Short Description / Summary
**RentGuard-TW** addresses the acute lack of `zh-TW` (Traditional Chinese Taiwan) and foreign-renter bilingual instruction-tuning datasets for Taiwan residential rental law. Open-source Chinese datasets overwhelmingly follow PRC law (*民法典* / *12345*), causing LLMs to hallucinate foreign statutes when Taiwanese students or foreign workers face unlawful deposits (>2 months' rent), inflated electricity rates, or illegal bans on household registration and the NT$300B rental subsidy.

Starting from 200 original, zero-PII Taiwan rental dispute scenarios with brief community-forum responses (`original_seed.jsonl`), we processed all 200 rows via **Adaption's Adaptive Data SDK (`adaption==0.21.0`)** using a custom statutory Blueprint, Hallucination Mitigation, Reasoning Traces, Prompt Rephrasing, and Deduplication (`2.0 Credits` total):
- **Adaption Official Quality Evaluation**: **`5.0` (Grade `D`) → `8.9` (Grade `B`), `+78.0%`** (`Completion Quality: 3.64 → 9.33, +156.3%`).
- **Independent Deterministic Taiwan Statute Rubric (N=200)**: **`0.57` → `9.74`**, `0% → 100%` 4-section actionable format, `0% → 100%` Taiwan statute grounding & `1950`/消保官/調解委員會 escalation path, `100%` Zero-PRC/foreign error, and `100%` Zero-PII.

## Account Verification Google Form Details
- **Form URL**: https://docs.google.com/forms/d/e/1FAIpQLSeQeCQYvvjB2QQA8E_vvboWg324g53gXtK6dekXWaM4QbjfnQ/viewform
- **Team name**: `RentGuard-TW`
- **Team leader's email**: `[same email registered with Adaption & Hackyard]`
- **Team size**: `1`
- **Team leader's Adaption account status**: `Created before this challenge`
- **Verification PDF**: `verification/adaption-account-verification.pdf` (2-page screenshot PDF showing Adaption Profile & Registered Email, gitignored locally)
