import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestRentGuardDataset(unittest.TestCase):
    def test_seed_dataset_integrity(self) -> None:
        seed_path = ROOT / "data" / "original_seed.jsonl"
        self.assertTrue(seed_path.exists())
        rows = [
            json.loads(line)
            for line in seed_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(rows), 200)
        instructions = {r["instruction"] for r in rows}
        self.assertEqual(len(instructions), 200)

        counts: dict[str, int] = {}
        for r in rows:
            counts[r["category"]] = counts.get(r["category"], 0) + 1
        self.assertEqual(len(counts), 8)
        for cat, cnt in counts.items():
            self.assertEqual(cnt, 25, f"Category {cat} expected 25 rows, got {cnt}")

    def test_adapted_dataset_integrity(self) -> None:
        adapted_path = ROOT / "data" / "improved_adaption.jsonl"
        self.assertTrue(adapted_path.exists())
        rows = [
            json.loads(line)
            for line in adapted_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(rows), 200)
        for idx, r in enumerate(rows):
            self.assertTrue(r.get("enhanced_completion"), f"Missing enhanced_completion at row {idx}")
            self.assertTrue(r.get("reasoning_trace"), f"Missing reasoning_trace at row {idx}")

    def test_official_and_deterministic_evaluations(self) -> None:
        off = json.loads((ROOT / "reports" / "adaption_official_eval.json").read_text(encoding="utf-8"))
        ev = off["evaluation"]
        self.assertEqual(ev["status"], "succeeded")
        q = ev["quality"]
        self.assertGreater(q["score_after"], q["score_before"])
        self.assertGreater(q["improvement_percent"], 0)

        rep = json.loads((ROOT / "reports" / "before_after_eval.json").read_text(encoding="utf-8"))
        demo = json.loads((ROOT / "demo" / "demo_data.json").read_text(encoding="utf-8"))
        self.assertEqual(rep, demo["summary"])
        self.assertEqual(rep["matched_rows"], 200)
        self.assertEqual(rep["after"]["zero_pii_pct"], 100.0)
        self.assertEqual(rep["after"]["zero_foreign_contamination_pct"], 100.0)
        self.assertGreater(rep["after"]["mean_score_10"], rep["before"]["mean_score_10"])


if __name__ == "__main__":
    unittest.main()
