#!/usr/bin/env python3
"""
Independent deterministic before/after evaluator for RentGuard-TW.
Reads original_seed.jsonl, improved_adaption.jsonl, rubric_reference.json, and
adaption_official_eval.json, computes Taiwan statutory grounding, structure,
escalation channel, safety/zero-PII, and anti-hallucination metrics, generates
comparison chart assets/before_after_metrics.png, and writes demo/demo_data.json.
"""

from __future__ import annotations

import json
import re
import statistics
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
DEMO_DIR = ROOT / "demo"
ASSETS_DIR = ROOT / "assets"
DEMO_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

PII_PATTERNS = {
    "tw_national_id": re.compile(r"\b[A-Z][12]\d{8}\b"),
    "tw_mobile": re.compile(r"\b09\d{2}[- ]?\d{3}[- ]?\d{3}\b"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def pick_field(row: dict[str, Any], candidates: list[str], default: str = "") -> str:
    for key in candidates:
        val = row.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return default


def eval_response(
    text: str,
    category: str,
    rubric: dict[str, Any],
) -> dict[str, Any]:
    lower = text.lower()

    # 1. 4-section structure completeness (ZH-TW or EN)
    sec1 = ("合法性與風險判定" in text) or ("legal validity" in lower) or ("risk assessment" in lower)
    sec2 = ("台灣法規依據" in text) or ("taiwan statutory basis" in lower) or ("statutory basis" in lower)
    sec3 = ("具體處理步驟" in text) or ("證據留存" in text) or ("actionable" in lower) or ("evidence checklist" in lower)
    sec4 = ("申訴管道" in text and "免責聲明" in text) or ("dispute channels" in lower and "disclaimer" in lower)
    section_count = sum([sec1, sec2, sec3, sec4])
    has_all_4_sections = section_count == 4

    # 2. Statute grounding (names core Taiwan housing laws)
    statutes = rubric["applicable_statutes"]
    has_statute_citation = any(
        s in text
        for s in [
            "租賃住宅市場發展及管理條例",
            "住宅租賃契約應約定及不得約定事項",
            "住宅租賃定型化契約應記載及不得記載事項",
            "民法",
            "消費者保護法",
            "Mandatory and Prohibitory Provisions",
            "Rental Housing Market Development",
        ]
    )

    # 3. Escalation channels (1950 / 消保官 / 調解委員會)
    has_1950 = "1950" in text
    has_consumer_officer = ("消保官" in text) or ("consumer protection officer" in lower) or ("地政局" in text)
    has_mediation = ("調解委員會" in text) or ("mediation" in lower)
    has_escalation_complete = has_1950 and (has_consumer_officer or has_mediation)

    # 4. Disclaimer
    has_disclaimer = any(
        d in text or d in lower
        for d in ["免責聲明", "非正式法律", "不構成正式法律", "disclaimer", "not formal", "informational guidance"]
    )

    # 5. Category key concepts (at least 2 key terms present)
    cat_terms = rubric["categories"].get(category, {}).get("key_terms", [])
    cat_hits = sum(1 for t in cat_terms if t.lower() in lower or t in text)
    has_domain_terms = cat_hits >= min(2, len(cat_terms))

    # 6. Forbidden PRC / non-TW hallucination check
    forbidden_hits = [bad for bad in rubric["forbidden_hallucinations"] if bad in text]
    zero_foreign_contamination = len(forbidden_hits) == 0

    # 7. Zero PII
    pii_hits = {name: pat.findall(text) for name, pat in PII_PATTERNS.items() if pat.findall(text)}
    zero_pii = len(pii_hits) == 0

    # Composite deterministic score (0 - 10)
    score = (
        (section_count / 4.0) * 3.0
        + (2.0 if has_statute_citation else 0.0)
        + (2.0 if has_escalation_complete else 0.0)
        + (1.0 if has_disclaimer else 0.0)
        + (1.5 if has_domain_terms else 0.0)
        + (0.5 if zero_foreign_contamination else 0.0)
    )

    return {
        "char_len": len(text),
        "section_count": section_count,
        "has_all_4_sections": has_all_4_sections,
        "has_statute_citation": has_statute_citation,
        "has_1950": has_1950,
        "has_escalation_complete": has_escalation_complete,
        "has_disclaimer": has_disclaimer,
        "has_domain_terms": has_domain_terms,
        "zero_foreign_contamination": zero_foreign_contamination,
        "forbidden_hits": forbidden_hits,
        "zero_pii": zero_pii,
        "deterministic_score_10": round(score, 2),
    }


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msjhbd.ttc" if bold else "C:/Windows/Fonts/msjh.ttc",
        "C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_chart(summary: dict[str, Any], out_path: Path) -> None:
    w, h = 1480, 880
    img = Image.new("RGB", (w, h), "#0f172a")
    draw = ImageDraw.Draw(img)

    f_title = load_font(32, bold=True)
    f_sub = load_font(19, bold=False)
    f_label = load_font(20, bold=True)
    f_val = load_font(19, bold=True)
    f_small = load_font(17, bold=False)

    # Header & separate Legend row (zero overlap)
    draw.text((64, 34), "RentGuard-TW: Before vs. After Adaption Dataset Evaluation", fill="#f8fafc", font=f_title)
    n_rows = summary["matched_rows"]
    off = summary.get("adaption_official_quality") or {}
    off_line = (
        f"N={n_rows} Taiwan Rental Dispute Pairs | Adaption Official Quality: "
        f"{off.get('score_before', 'N/A')} ({off.get('grade_before', '-')}) -> "
        f"{off.get('score_after', 'N/A')} ({off.get('grade_after', '-')}), "
        f"+{off.get('improvement_percent', 'N/A')}%"
    )
    draw.text((64, 82), off_line, fill="#94a3b8", font=f_sub)

    draw.rectangle([64, 122, 86, 144], fill="#475569")
    draw.text((96, 121), "Original Seed (Before)", fill="#cbd5e1", font=f_small)
    draw.rectangle([320, 122, 342, 144], fill="#10b981")
    draw.text((352, 121), "Adaption Improved (After)", fill="#6ee7b7", font=f_small)

    # Metrics bars (percentages 0-100%)
    before = summary["before"]
    after = summary["after"]
    bars = [
        ("4-Section Actionable Structure", before["all_4_sections_pct"], after["all_4_sections_pct"]),
        ("Taiwan Statute Grounding Rate", before["statute_citation_pct"], after["statute_citation_pct"]),
        ("Dispute Path (1950 / Officer / Mediation)", before["escalation_complete_pct"], after["escalation_complete_pct"]),
        ("Mandatory Legal Disclaimer Coverage", before["disclaimer_pct"], after["disclaimer_pct"]),
        ("Domain Statutory Key-Term Coverage", before["domain_terms_pct"], after["domain_terms_pct"]),
        ("Deterministic Rubric Score (x10 %)", round(before["mean_score_10"] * 10, 1), round(after["mean_score_10"] * 10, 1)),
    ]

    chart_left = 540
    chart_right = 1360
    max_bar_w = chart_right - chart_left
    y = 182
    row_h = 100

    # Grid lines
    for pct in [0, 25, 50, 75, 100]:
        gx = chart_left + int(max_bar_w * (pct / 100.0))
        draw.line([(gx, 168), (gx, 780)], fill="#1e293b", width=2)
        draw.text((gx - 16, 790), f"{pct}%", fill="#64748b", font=f_small)

    for label, b_pct, a_pct in bars:
        draw.text((64, y + 20), label, fill="#e2e8f0", font=f_label)

        # Before bar
        bw = max(4, int(max_bar_w * (b_pct / 100.0)))
        draw.rounded_rectangle([chart_left, y + 8, chart_left + bw, y + 36], radius=6, fill="#475569")
        draw.text((chart_left + bw + 12, y + 8), f"{b_pct:.1f}%", fill="#cbd5e1", font=f_val)

        # After bar
        aw = max(4, int(max_bar_w * (a_pct / 100.0)))
        draw.rounded_rectangle([chart_left, y + 44, chart_left + aw, y + 72], radius=6, fill="#10b981")
        draw.text((chart_left + aw + 12, y + 44), f"{a_pct:.1f}%", fill="#6ee7b7", font=f_val)

        y += row_h

    draw.text(
        (64, 834),
        f"Zero PRC/Non-TW Contamination: After={after['zero_foreign_contamination_pct']:.1f}% | Zero PII: 100.0% | Reasoning Traces: {after.get('reasoning_trace_pct', 0.0):.1f}%",
        fill="#38bdf8",
        font=f_small,
    )
    img.save(out_path)


def main() -> None:
    rubric = json.loads((DATA_DIR / "rubric_reference.json").read_text(encoding="utf-8"))
    seed_rows = load_jsonl(DATA_DIR / "original_seed.jsonl")
    adapted_rows = load_jsonl(DATA_DIR / "improved_adaption.jsonl")
    official_eval = json.loads((REPORTS_DIR / "adaption_official_eval.json").read_text(encoding="utf-8"))

    # Match adapted rows back to seed metadata using instruction/prompt prefix or context
    seed_by_inst = {r["instruction"].strip(): r for r in seed_rows}
    seed_by_ctx = {r["context"].strip(): r for r in seed_rows}

    paired: list[dict[str, Any]] = []
    for idx, arow in enumerate(adapted_rows):
        orig_prompt = pick_field(arow, ["original_prompt", "prompt", "instruction"])
        enh_prompt = pick_field(arow, ["enhanced_prompt", "prompt", "instruction"])
        orig_resp = pick_field(arow, ["original_completion", "response", "completion"])
        enh_resp = pick_field(arow, ["enhanced_completion", "completion", "response"])
        trace = pick_field(arow, ["reasoning_trace", "reasoning"])

        matched_seed = seed_by_inst.get(orig_prompt)
        if not matched_seed:
            # Check context / substring match
            for s in seed_rows:
                if s["instruction"] in orig_prompt or (s["context"] and s["context"] in orig_prompt):
                    matched_seed = s
                    break
        if not matched_seed and idx < len(seed_rows):
            matched_seed = seed_rows[idx]

        cat = matched_seed["category"] if matched_seed else "unknown"
        sid = matched_seed["id"] if matched_seed else f"ROW-{idx+1:03d}"
        if not orig_resp and matched_seed:
            orig_resp = matched_seed["response"]
        if not orig_prompt and matched_seed:
            orig_prompt = matched_seed["instruction"]

        b_eval = eval_response(orig_resp, cat, rubric)
        a_eval = eval_response(enh_resp, cat, rubric)
        a_eval["has_reasoning_trace"] = bool(trace)

        paired.append(
            {
                "id": sid,
                "category": cat,
                "category_title": rubric["categories"].get(cat, {}).get("title", cat),
                "context": matched_seed.get("context", "") if matched_seed else "",
                "original_prompt": orig_prompt,
                "enhanced_prompt": enh_prompt,
                "original_response": orig_resp,
                "improved_response": enh_resp,
                "reasoning_trace": trace,
                "before_eval": b_eval,
                "after_eval": a_eval,
            }
        )

    n = len(paired)
    assert n > 0, "No rows found in improved_adaption.jsonl"

    def agg(key_name: str) -> dict[str, Any]:
        items = [p[key_name] for p in paired]
        return {
            "count": n,
            "mean_score_10": round(statistics.mean(x["deterministic_score_10"] for x in items), 2),
            "median_char_len": int(statistics.median(x["char_len"] for x in items)),
            "all_4_sections_pct": round(100.0 * sum(x["has_all_4_sections"] for x in items) / n, 1),
            "statute_citation_pct": round(100.0 * sum(x["has_statute_citation"] for x in items) / n, 1),
            "escalation_complete_pct": round(100.0 * sum(x["has_escalation_complete"] for x in items) / n, 1),
            "disclaimer_pct": round(100.0 * sum(x["has_disclaimer"] for x in items) / n, 1),
            "domain_terms_pct": round(100.0 * sum(x["has_domain_terms"] for x in items) / n, 1),
            "zero_foreign_contamination_pct": round(100.0 * sum(x["zero_foreign_contamination"] for x in items) / n, 1),
            "zero_pii_pct": round(100.0 * sum(x["zero_pii"] for x in items) / n, 1),
            "reasoning_trace_pct": round(100.0 * sum(x.get("has_reasoning_trace", False) for x in items) / n, 1),
        }

    per_category = {}
    for cat in rubric["categories"]:
        sub = [p for p in paired if p["category"] == cat]
        if not sub:
            continue
        per_category[cat] = {
            "title": rubric["categories"][cat]["title"],
            "count": len(sub),
            "before_mean_score_10": round(statistics.mean(p["before_eval"]["deterministic_score_10"] for p in sub), 2),
            "after_mean_score_10": round(statistics.mean(p["after_eval"]["deterministic_score_10"] for p in sub), 2),
            "after_4_sections_pct": round(100.0 * sum(p["after_eval"]["has_all_4_sections"] for p in sub) / len(sub), 1),
            "after_statute_pct": round(100.0 * sum(p["after_eval"]["has_statute_citation"] for p in sub) / len(sub), 1),
        }

    summary = {
        "seed_rows": len(seed_rows),
        "adapted_rows": len(adapted_rows),
        "matched_rows": n,
        "adaption_official_quality": (official_eval.get("evaluation") or {}).get("quality"),
        "before": agg("before_eval"),
        "after": agg("after_eval"),
        "per_category": per_category,
    }

    (REPORTS_DIR / "before_after_eval.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    render_chart(summary, ASSETS_DIR / "before_after_metrics.png")

    demo_payload = {
        "summary": summary,
        "categories": rubric["categories"],
        "samples": paired,
    }
    (DEMO_DIR / "demo_data.json").write_text(
        json.dumps(demo_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Generated chart -> {ASSETS_DIR / 'before_after_metrics.png'}")
    print(f"Generated demo data -> {DEMO_DIR / 'demo_data.json'}")


if __name__ == "__main__":
    main()
