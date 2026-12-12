# FACTS.md — RentGuard-TW Verified Sources & Metrics

Every metric, ID, file path, and claim in `README.md`, `HACKYARD_SUBMISSION.md`, and the live demo traces directly to these recorded sources inside this repository:

## 1. Adaption Platform Artifacts & Spend
- **SDK**: `adaption==0.21.0` (Python 3.13.9)
- **Uploaded Seed Dataset ID**: `5079ee06-f3fc-42b2-8864-0f76d40e4a30` (`tw_rental_disputes_qa`, 200 rows)
- **Adapted Output Dataset ID**: `63b7de89-8d10-4913-9585-95ee45524885`
- **Run ID**: `dataset-63b7de89-8d10-4913-9585-95ee45524885-1797048339878`
- **Adaption Credits Consumed**: `2.0 Credits` (verified pre-run via `estimate=True` and post-run account balance `1,000 -> 998 Credits`)
- **Recipes Enabled**: `deduplication=True`, `prompt_rephrase=True`, `reasoning_traces=True`
- **Brand Controls Enabled**: `length="detailed"`, `safety_categories=["harassment", "hate"]`, `hallucination_mitigation=True`, custom `blueprint` enforcing Taiwan residential rental statutes (`《租賃住宅市場發展及管理條例》`, `《住宅租賃契約應約定及不得約定事項》`) and 4-section structure.
- **Record File**: `reports/adaption_run_meta.json`

## 2. Adaption Official Evaluation (`reports/adaption_official_eval.json`)
- **Evaluation Status**: `succeeded`
- **Overall Quality Score (0–10)**: `5.0` (Grade `D`) -> `8.9` (Grade `B`)
- **Official Relative Improvement**: `+78.0%` (`percentile_after = 33.0`)
- **Detailed Sample Metrics (`raw_results`, N=100 evaluated rows)**:
  - Overall score in raw evaluation: `4.8` (`D`, percentile `6.9`) -> `8.9` (`B`, percentile `33.0`), `+86.4%` gain
  - Message Quality: `5.92` -> `8.49` (`+43.4%`, percentile `12.2` -> `28.9`)
  - Completion Quality: `3.64` -> `9.33` (`+156.3%`, median `3` -> `10`, percentile `1.6` -> `37.0`)

## 3. Independent Deterministic Statutory Audit (`reports/before_after_eval.json`)
Evaluated across all `200` matched pairs (`8` dispute categories × `25` original synthetic scenarios each) via `scripts/evaluate_before_after.py`:
- **Mean Deterministic Statutory Rubric Score (0–10)**: `0.57` -> `9.74`
- **Median Response Length**: `38` chars -> `2,436` chars
- **4-Section Actionable Format Completeness**: `0.0%` -> `100.0%` (`200/200`)
- **Taiwan Statute Grounding Rate**: `0.0%` -> `100.0%` (`200/200`)
- **Dispute Escalation Path (`1950` + `消保官`/`地政局`/`調解委員會`)**: `0.0%` -> `100.0%` (`200/200`)
- **Mandatory Legal Disclaimer Coverage**: `0.0%` -> `100.0%` (`200/200`)
- **Category Statutory Key-Term Coverage**: `5.0%` -> `83.0%`
- **Zero PRC / Non-Taiwan Legal Contamination**: `100.0%` (`0/200` hits against `民法典`, `人民幣`, `住房城鄉建設`, `12345熱線`, etc.)
- **Zero PII Check**: `100.0%` (0 Taiwan National IDs, mobile numbers, or real emails)
- **Reasoning Trace Coverage**: `0.0%` -> `100.0%` (`200/200`)

## 4. Per-Category Deterministic Rubric Gains (`reports/before_after_eval.json`)
| Category Key | Title | Rows | Before (0–10) | After (0–10) | After 4-Section % | After Statute % |
|---|---|---:|---:|---:|---:|---:|
| `deposit_cap_refund` | 押金上限與退租返還 | 25 | 0.56 | 10.00 | 100.0% | 100.0% |
| `electricity_billing` | 租屋電費計收與資訊透明 | 25 | 0.56 | 9.76 | 100.0% | 100.0% |
| `early_termination` | 提前終止租約與違約金上限 | 25 | 0.92 | 10.00 | 100.0% | 100.0% |
| `tax_and_household_reg` | 禁止報稅、入籍與租金補貼限制 | 25 | 0.50 | 9.94 | 100.0% | 100.0% |
| `repair_responsibility` | 房屋與設備修繕義務 | 25 | 0.50 | 10.00 | 100.0% | 100.0% |
| `lease_renewal_holdover` | 租期屆滿與不定期租賃 | 25 | 0.50 | 9.04 | 100.0% | 100.0% |
| `sublease_and_safety` | 轉租同意與居住安全告知義務 | 25 | 0.56 | 9.22 | 100.0% | 100.0% |
| `foreign_renter_tw` | 在台外籍租客雙語契約權益 | 25 | 0.50 | 10.00 | 100.0% | 100.0% |

## 5. Observed Limitations
- Model fine-tuning (AutoScientist) was intentionally omitted in favor of pure dataset quality optimization (optional per challenge rules).
- In a small number of rephrased prompts (`enhanced_prompt`), Adaption's `prompt_rephrase` recipe occasionally emitted simplified Chinese phrasing (e.g., `是否有权`) even though the target `enhanced_completion` remained clean Traditional Chinese / English+Traditional Chinese.
- Synthetic disputes intentionally exclude personal identifiable details and serve informational guidance, not formal attorney representation.
