#!/usr/bin/env python3
"""
Upload RentGuard-TW seed dataset to Adaption, run estimate=True first,
enforce strict <= 120 credit guardrail, execute Adaptive Data + Blueprint,
poll evaluation before/after metrics, and download the improved dataset.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from adaption import Adaption

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

ENV_FILE = Path(
    r"C:\Users\Ivan\.gemini\antigravity\brain\7e445c91-f6c8-4ed3-9577-0839d9a0f186\scratch\adaption-setup\.env.adaption"
)
MODELS_OUT = Path(
    r"C:\Users\Ivan\.gemini\antigravity\brain\7e445c91-f6c8-4ed3-9577-0839d9a0f186\scratch\adaption-setup\live-models.json"
)

CREDIT_CAP = 120.0

BLUEPRINT = """You are RentGuard-TW, a residential tenant-rights legal assistant specialized strictly in Taiwan (Republic of China) housing rental law.
Language & Terminology Rules:
1. For Mandarin prompts, respond exclusively in Taiwan Traditional Chinese (繁體中文 zh-TW) using authentic Taiwanese terminology (押金、房東、承租人、租約、電費、消保官、存證信函、戶籍、調解委員會). NEVER use Simplified Chinese or PRC/US legal concepts (e.g. never say 民法典, 人民幣, 居委會, 物業備案, 12345).
2. For English prompts from foreign renters in Taiwan, respond in clear, empathetic English while explicitly naming the relevant Taiwanese legal institutions and key statutory terms in Traditional Chinese in parentheses.
3. Legal Grounding: Ground every assessment in Taiwan's 《租賃住宅市場發展及管理條例》 (Rental Housing Market Development and Management Act), 《住宅租賃契約應約定及不得約定事項》 (Mandatory and Prohibitory Provisions of Standard Residential Lease Contracts), and relevant 《民法》 lease rules. State verified core rules accurately (e.g., 2-month deposit cap, Taipower average rate cap & billing transparency, 1-month early-termination penalty cap, prohibition against banning household registration / tax deduction / 300B rental subsidy, landlord repair duty after tenant notice, holdover conversion to indefinite lease). Never fabricate unverified specific article numbers.
4. Required 4-Part Structure (always include all 4 headings cleanly in order):
   【1. 合法性與風險判定】 (or "1. Legal Validity & Risk Assessment" for English queries)
   【2. 台灣法規依據】 (or "2. Taiwan Statutory Basis")
   【3. 具體處理步驟與證據留存】 (or "3. Actionable Next Steps & Evidence Checklist")
   【4. 申訴管道與免責聲明】 (or "4. Dispute Channels & Disclaimer") — Always cite 1950 消費者服務專線 (1950 Consumer Protection Hotline), local Consumer Protection Officer (消保官) / Land Administration Bureau (地政局), and Township/District Mediation Committee (鄉鎮市區調解委員會), plus a clear disclaimer that this is informational guidance rather than formal attorney representation."""


def load_api_key() -> str:
    if os.environ.get("ADAPTION_API_KEY"):
        return os.environ["ADAPTION_API_KEY"].strip()
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("ADAPTION_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError(f"ADAPTION_API_KEY not found in env or {ENV_FILE}")


def main() -> int:
    api_key = load_api_key()
    client = Adaption(api_key=api_key)

    # 1. Fetch live AutoScientist models list (useful for HackCulture planning too)
    try:
        models_resp = client.autoscientist.list_models()
        MODELS_OUT.write_text(
            json.dumps(models_resp.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Saved live models list -> {MODELS_OUT}")
    except Exception as exc:
        print(f"Warning: could not fetch autoscientist models: {exc}")

    seed_csv = DATA_DIR / "original_seed.csv"
    assert seed_csv.exists(), f"Missing {seed_csv}"

    # 2. Check if we already uploaded a dataset in adaption_run_meta.json to avoid duplicate uploads
    meta_path = REPORTS_DIR / "adaption_run_meta.json"
    meta: dict = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))

    dataset_id = meta.get("dataset_id")
    if not dataset_id:
        print(f"Uploading {seed_csv.name}...")
        upload = client.datasets.upload_file(
            seed_csv,
            name="RentGuard-TW-Seed-v1.csv",
        )
        dataset_id = upload.dataset_id
        print(f"Uploaded dataset_id={dataset_id}")
        meta["dataset_id"] = dataset_id
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

        deadline = time.monotonic() + 300
        while True:
            st = client.datasets.get_status(dataset_id)
            if st.status == "failed":
                msg = (st.error_data and st.error_data.message) or "unknown ingestion error"
                raise RuntimeError(f"Ingestion failed: {msg}")
            if st.row_count is not None:
                print(f"Ingested rows: {st.row_count}, status={st.status}")
                meta["ingested_rows"] = st.row_count
                meta["ingest_status"] = st.status
                meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
                break
            if time.monotonic() >= deadline:
                raise TimeoutError("Timed out waiting for dataset ingestion")
            time.sleep(5)

    column_mapping = {
        "prompt": "instruction",
        "completion": "response",
        "context": ["context"],
    }
    recipe_specification = {
        "recipes": {
            "deduplication": True,
            "prompt_rephrase": True,
            "reasoning_traces": True,
        }
    }
    brand_controls = {
        "length": "detailed",
        "safety_categories": ["harassment", "hate"],
        "hallucination_mitigation": True,
        "blueprint": BLUEPRINT,
    }

    # 3. Estimate first (200 rows, fallback 100 rows if > CREDIT_CAP)
    chosen_max_rows = 200
    est = client.datasets.adapt(
        dataset_id,
        column_mapping=column_mapping,
        recipe_specification=recipe_specification,
        brand_controls=brand_controls,
        training_type="instruction_dataset",
        job_specification={"max_rows": chosen_max_rows},
        estimate=True,
    )
    print(
        f"Estimate (max_rows={chosen_max_rows}): "
        f"credits={est.estimated_credits_consumed}, minutes={est.estimated_minutes}"
    )
    meta["estimate_200"] = est.model_dump(mode="json")

    if est.estimated_credits_consumed > CREDIT_CAP:
        chosen_max_rows = 100
        est = client.datasets.adapt(
            dataset_id,
            column_mapping=column_mapping,
            recipe_specification=recipe_specification,
            brand_controls=brand_controls,
            training_type="instruction_dataset",
            job_specification={"max_rows": chosen_max_rows},
            estimate=True,
        )
        print(
            f"Estimate fallback (max_rows={chosen_max_rows}): "
            f"credits={est.estimated_credits_consumed}, minutes={est.estimated_minutes}"
        )
        meta["estimate_100"] = est.model_dump(mode="json")

    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    if est.estimated_credits_consumed > CREDIT_CAP:
        print(
            f"STOPPING AT GUARDRAIL: estimated_credits_consumed={est.estimated_credits_consumed} > {CREDIT_CAP}"
        )
        return 2

    # 4. Run real Adaptive Data job
    print(f"Launching Adaptive Data run on dataset_id={dataset_id} (max_rows={chosen_max_rows})...")
    run = client.datasets.adapt(
        dataset_id,
        column_mapping=column_mapping,
        recipe_specification=recipe_specification,
        brand_controls=brand_controls,
        training_type="instruction_dataset",
        job_specification={
            "max_rows": chosen_max_rows,
            "idempotency_key": f"rentguard-tw-adapt-v1-{chosen_max_rows}",
        },
    )
    print(f"Run started: run_id={run.run_id}, est_credits={run.estimated_credits_consumed}, est_min={run.estimated_minutes}")
    meta["run"] = run.model_dump(mode="json")
    meta["chosen_max_rows"] = chosen_max_rows
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Waiting for Adaptive Data completion...")
    output_dataset_id = run.dataset_id or dataset_id
    final_status = client.datasets.wait_for_completion(output_dataset_id, timeout=3600)
    print(f"Adaptation finished: status={final_status.status}")
    meta["final_status"] = final_status.model_dump(mode="json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if final_status.status == "failed":
        raise RuntimeError(f"Adaptation failed: {final_status.error_data}")

    # 5. Poll built-in before/after evaluation
    print("Polling dataset quality evaluation...")
    eval_deadline = time.monotonic() + 900
    eval_resp = None
    while True:
        eval_resp = client.datasets.get_evaluation(output_dataset_id)
        print(f"Evaluation status: {eval_resp.status}")
        if eval_resp.status in ("succeeded", "failed", "skipped"):
            break
        if time.monotonic() >= eval_deadline:
            print("Warning: Evaluation polling timed out at 15 min")
            break
        time.sleep(8)

    ds_record = client.datasets.get(output_dataset_id)
    eval_dump = {
        "evaluation": eval_resp.model_dump(mode="json") if eval_resp else None,
        "dataset_record": ds_record.model_dump(mode="json"),
    }
    (REPORTS_DIR / "adaption_official_eval.json").write_text(
        json.dumps(eval_dump, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("Saved evaluation -> reports/adaption_official_eval.json")
    if eval_resp and eval_resp.quality:
        q = eval_resp.quality
        print(
            f"QUALITY: before={q.score_before} ({q.grade_before}), "
            f"after={q.score_after} ({q.grade_after}), "
            f"improvement={q.improvement_percent}%, percentile={q.percentile_after}"
        )

    # 6. Download adapted dataset in jsonl & csv
    jsonl_out = DATA_DIR / "improved_adaption.jsonl"
    csv_out = DATA_DIR / "improved_adaption.csv"
    client.datasets.download(output_dataset_id, file_format="jsonl").write_to_file(jsonl_out)
    client.datasets.download(output_dataset_id, file_format="csv").write_to_file(csv_out)
    jsonl_lines = sum(1 for _ in jsonl_out.open("r", encoding="utf-8") if _.strip())
    print(f"Downloaded {jsonl_out.name} ({jsonl_lines} rows) & {csv_out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
