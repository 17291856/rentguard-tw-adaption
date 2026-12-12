#!/usr/bin/env python3
"""
Poll Adaption output dataset (run.dataset_id), wait for official quality evaluation,
and download improved_adaption.jsonl + improved_adaption.csv.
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
ENV_FILE = Path(
    r"C:\Users\Ivan\.gemini\antigravity\brain\7e445c91-f6c8-4ed3-9577-0839d9a0f186\scratch\adaption-setup\.env.adaption"
)


def load_api_key() -> str:
    if os.environ.get("ADAPTION_API_KEY"):
        return os.environ["ADAPTION_API_KEY"].strip()
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("ADAPTION_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError(f"ADAPTION_API_KEY not found in env or {ENV_FILE}")


def main() -> int:
    meta_path = REPORTS_DIR / "adaption_run_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    output_dataset_id = meta.get("run", {}).get("dataset_id")
    if not output_dataset_id:
        raise RuntimeError("run.dataset_id missing in reports/adaption_run_meta.json")

    client = Adaption(api_key=load_api_key())
    print(f"Polling output dataset {output_dataset_id}...", flush=True)

    deadline = time.monotonic() + 2700  # 45 minutes
    final_status = None
    while True:
        st = client.datasets.get_status(output_dataset_id)
        print(
            f"[{time.strftime('%H:%M:%S')}] status={st.status}, row_count={st.row_count}",
            flush=True,
        )
        if st.status in ("succeeded", "failed"):
            final_status = st
            break
        if time.monotonic() >= deadline:
            raise TimeoutError("Timed out after 45 minutes waiting for dataset adaptation")
        time.sleep(15)

    meta["final_status"] = final_status.model_dump(mode="json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    if final_status.status == "failed":
        msg = (final_status.error_data and final_status.error_data.message) or "unknown error"
        raise RuntimeError(f"Adaptation failed: {msg}")

    print("Polling Adaption official quality evaluation...", flush=True)
    eval_deadline = time.monotonic() + 900
    eval_resp = None
    while True:
        eval_resp = client.datasets.get_evaluation(output_dataset_id)
        print(f"[{time.strftime('%H:%M:%S')}] evaluation_status={eval_resp.status}", flush=True)
        if eval_resp.status in ("succeeded", "failed", "skipped"):
            break
        if time.monotonic() >= eval_deadline:
            print("Warning: Evaluation polling timed out at 15 minutes", flush=True)
            break
        time.sleep(10)

    ds_record = client.datasets.get(output_dataset_id)
    eval_dump = {
        "evaluation": eval_resp.model_dump(mode="json") if eval_resp else None,
        "dataset_record": ds_record.model_dump(mode="json"),
    }
    (REPORTS_DIR / "adaption_official_eval.json").write_text(
        json.dumps(eval_dump, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if eval_resp and eval_resp.quality:
        q = eval_resp.quality
        print(
            f"QUALITY: before={q.score_before} ({q.grade_before}), "
            f"after={q.score_after} ({q.grade_after}), "
            f"improvement={q.improvement_percent}%, percentile={q.percentile_after}",
            flush=True,
        )

    jsonl_out = DATA_DIR / "improved_adaption.jsonl"
    csv_out = DATA_DIR / "improved_adaption.csv"
    client.datasets.download(output_dataset_id, file_format="jsonl").write_to_file(jsonl_out)
    client.datasets.download(output_dataset_id, file_format="csv").write_to_file(csv_out)

    rows = [json.loads(line) for line in jsonl_out.read_text(encoding="utf-8").splitlines() if line.strip()]
    first_keys = list(rows[0].keys()) if rows else []
    print(f"Downloaded {len(rows)} rows -> {jsonl_out} & {csv_out}", flush=True)
    print(f"Row 0 keys: {first_keys}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
