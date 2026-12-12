# RentGuard-TW: Taiwan Residential Tenant-Rights Instruction Dataset (`zh-TW` + Bilingual `EN`)

**Built for the Hackyard × Adaption Dataset Challenge (Solo Entry)**

- **Live Interactive Before/After Explorer**: https://demo-psi-beige.vercel.app
- **Original Seed Dataset (`200` rows)**: [`data/original_seed.jsonl`](data/original_seed.jsonl) / [`data/original_seed.csv`](data/original_seed.csv)
- **Adaption Improved Dataset (`200` rows + reasoning traces)**: [`data/improved_adaption.jsonl`](data/improved_adaption.jsonl) / [`data/improved_adaption.csv`](data/improved_adaption.csv)
- **License**: Code & Demo under **MIT**, Dataset & Rubric under **CC BY 4.0** ([`LICENSE`](LICENSE))

---

## 1. Problem & Underserved Locale / Domain

Open-source instruction datasets overwhelmingly center on Simplified Chinese (`zh-CN` / PRC Civil Code) or U.S./EU housing law. Yet in Taiwan (`zh-TW`), renters—including university students, young workers, and foreign nationals—frequently encounter unlawful lease clauses (excess security deposits above 2 months' rent, inflated fixed kWh electricity rates above Taipower's average, bans on household registration or Taiwan's 300B NT$ rental subsidy, and refusal to return deposits).

General-purpose LLMs prompted naively often conflate Taiwanese statutes with PRC terms (*民法典*, *12345熱線*, *居委會*), invent non-existent article numbers, or give brief, unactionable forum-style advice.

**RentGuard-TW** builds and systematically upgrades a **200-row bilingual (`zh-TW` Traditional Chinese + Foreign-Renter `EN`) instruction-tuning dataset** grounded strictly in Taiwan's 《租賃住宅市場發展及管理條例》 and 《住宅租賃契約應約定及不得約定事項》.

---

## 2. How Adaption Was Used

Using the official **Adaption Python SDK (`adaption==0.21.0`)**, we executed a reproducible data-engineering pipeline ([`scripts/run_adaption_pipeline.py`](scripts/run_adaption_pipeline.py)):

1. **Uploaded Original Zero-PII Seed (`dataset_id: 5079ee06-f3fc-42b2-8864-0f76d40e4a30`)**: 200 distinct, manually authored residential lease disputes across 8 categories (25 scenarios each), paired with brief, uncurated community-forum baseline answers (`median = 38 chars`).
2. **Pre-Flight Credit Quote (`estimate=True`)**: Verified exact cost (`2.0 Credits`) prior to launch.
3. **Adaptive Data Pipeline (`dataset_id: 63b7de89-8d10-4913-9585-95ee45524885`)**:
   - **Blueprint (`brand_controls.blueprint`)**: Enforced `zh-TW` Taiwanese legal terminology, zero PRC/US contamination, strict statutory grounding without fabricated article numbers, and a mandatory 4-part actionable response schema (`合法性與風險判定` -> `台灣法規依據` -> `具體處理步驟與證據留存` -> `申訴管道與免責聲明`, citing `1950` Consumer Protection Hotline, `消保官` / `地政局`, and `鄉鎮市區調解委員會`).
   - **Hallucination Mitigation (`hallucination_mitigation=True`)** & **Safety Analysis (`safety_categories=["harassment", "hate"]`)**
   - **Recipes (`recipe_specification.recipes`)**: `deduplication=True`, `prompt_rephrase=True`, `reasoning_traces=True`
   - **Training Type**: `instruction_dataset` (model training intentionally kept optional per Hackyard rules)

![Adaption Dashboard Proof](assets/adaption-dashboard-proof.png)

---

## 3. Before vs. After Evaluation Results

### A. Adaption Official Platform Evaluation (`datasets.get_evaluation()`)
Recorded verbatim in [`reports/adaption_official_eval.json`](reports/adaption_official_eval.json) (`status: succeeded`):

| Metric | Before (Original Seed) | After (Adaption) | Change |
|---|---:|---:|---:|
| **Overall Quality Score (0–10)** | **5.0** (Grade `D`) | **8.9** (Grade `B`) | **+78.0%** (Percentile `33.0`) |
| **Message Quality (`raw_results`, N=100)** | `5.92` (`12.2%ile`) | `8.49` (`28.9%ile`) | **+43.4%** |
| **Completion Quality (`raw_results`, N=100)** | `3.64` (`1.6%ile`, med `3`) | `9.33` (`37.0%ile`, med `10`) | **+156.3%** |

### B. Independent Deterministic Taiwan Statutory Rubric (All `200/200` Pairs)
Evaluated deterministically via [`scripts/evaluate_before_after.py`](scripts/evaluate_before_after.py) and [`data/rubric_reference.json`](data/rubric_reference.json) ([`reports/before_after_eval.json`](reports/before_after_eval.json)):

![Before vs After Metrics](assets/before_after_metrics.png)

| Metric (N=200 Matched Pairs) | Original Seed (Before) | Adaption Improved (After) |
|---|---:|---:|
| **Mean Deterministic Statutory Score (0–10)** | **0.57** | **9.74** |
| **4-Section Actionable Structure Completeness** | 0.0% | **100.0%** (200/200) |
| **Taiwan Statute Grounding Rate** | 0.0% | **100.0%** (200/200) |
| **Escalation Path (`1950` + Officer / Mediation)** | 0.0% | **100.0%** (200/200) |
| **Mandatory Legal Disclaimer Coverage** | 0.0% | **100.0%** (200/200) |
| **Category Statutory Key-Term Coverage** | 5.0% | **83.0%** |
| **Reasoning Trace Coverage** | 0.0% | **100.0%** (200/200) |
| **Zero PRC / Non-Taiwan Legal Contamination** | 100.0% | **100.0%** (0/200 hits) |
| **Zero-PII Compliance** | 100.0% | **100.0%** (0 leaks) |
| **Median Completion Length** | 38 chars | **2,436 chars** |

#### Breakdown Across All 8 Rental Dispute Categories (25 Rows Each)
| Category | Rows | Before Score | After Score | After Structure | After Statute Citation |
|---|---:|---:|---:|---:|---:|
| 押金上限與退租返還 (`deposit_cap_refund`) | 25 | 0.56 | **10.00** | 100.0% | 100.0% |
| 租屋電費計收與資訊透明 (`electricity_billing`) | 25 | 0.56 | **9.76** | 100.0% | 100.0% |
| 提前終止租約與違約金上限 (`early_termination`) | 25 | 0.92 | **10.00** | 100.0% | 100.0% |
| 禁止報稅、入籍與租金補貼限制 (`tax_and_household_reg`) | 25 | 0.50 | **9.94** | 100.0% | 100.0% |
| 房屋與設備修繕義務 (`repair_responsibility`) | 25 | 0.50 | **10.00** | 100.0% | 100.0% |
| 租期屆滿與不定期租賃 (`lease_renewal_holdover`) | 25 | 0.50 | **9.04** | 100.0% | 100.0% |
| 轉租同意與居住安全告知義務 (`sublease_and_safety`) | 25 | 0.56 | **9.22** | 100.0% | 100.0% |
| 在台外籍租客雙語契約權益 (`foreign_renter_tw`) | 25 | 0.50 | **10.00** | 100.0% | 100.0% |

---

## 4. Data Source, License & Limitations

- **Data Source**: 100% original synthetic residential lease scenarios authored specifically for this challenge (zero scraped private posts, zero real names, IDs, phone numbers, or addresses). Legal baselines strictly reflect Taiwan's 《住宅租賃契約應約定及不得約定事項》 and 《租賃住宅市場發展及管理條例》.
- **License**: Code, evaluation scripts, and web explorer are **MIT**; both `original_seed.*` and `improved_adaption.*` datasets are **CC BY 4.0**.
- **Limitations**:
  1. Model training (`AutoScientist`) was omitted as optional to focus purely on instruction-dataset synthesis, blueprint enforcement, and dual-layer evaluation.
  2. When running `prompt_rephrase`, a handful of regenerated `enhanced_prompt` texts occasionally included minor simplified Chinese wording (e.g., `是否有权`), even though `enhanced_completion` responses stayed consistently in Taiwan Traditional Chinese (`zh-TW`) or English with Traditional Chinese legal terms.
  3. All outputs represent structured educational/informational guidance and explicitly disclaim formal legal representation.

---

## 5. Reproducibility & Verification

```powershell
# 1. Generate original 200-row seed dataset + statutory rubric
python scripts/build_seed_dataset.py

# 2. (Requires ADAPTION_API_KEY) Upload, estimate (2.0 credits), run Adaption, and download
python scripts/run_adaption_pipeline.py

# 3. Run deterministic before/after evaluation + chart + demo JSON
python scripts/evaluate_before_after.py

# 4. Run dataset & evaluation invariant tests
python -m unittest discover -s tests -v
```

- **Participant**: Cheng-En Jheng (Solo)
