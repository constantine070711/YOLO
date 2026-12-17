"""Validate published records without GPU access or Git LFS downloads."""
from collections import Counter
import csv
import json
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiments/course-400"


class PublishedRecordsTests(unittest.TestCase):
    def test_scene_split_matches_published_labels(self):
        with (EXPERIMENT / "public_image_split.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        labels = json.loads((EXPERIMENT / "public_yolo_labels.json").read_text(encoding="utf-8"))
        self.assertEqual(labels["names"], {"0": "helmet_head", "1": "head"})
        self.assertEqual(len(rows), 360)
        self.assertEqual(len({r["file_name"] for r in rows}), 360)
        self.assertEqual(len({r["scene_group"] for r in rows}), 360)
        self.assertEqual(Counter(r["split"] for r in rows), dict(train=288, val=36, test=36))
        self.assertEqual(set(labels["images"]), {r["file_name"] for r in rows})
        totals = Counter()
        for row in rows:
            item = labels["images"][row["file_name"]]
            self.assertEqual(item["split"], row["split"])
            self.assertEqual(len(item["labels"]), int(row["annotation_count"]))
            counts = Counter()
            for cid, x, y, w, h in item["labels"]:
                self.assertIn(cid, (0, 1))
                self.assertTrue(all(math.isfinite(v) for v in (x, y, w, h)))
                self.assertTrue(0 < w <= 1 and 0 < h <= 1)
                self.assertGreaterEqual(x - w / 2, -1e-6)
                self.assertLessEqual(x + w / 2, 1 + 1e-6)
                self.assertGreaterEqual(y - h / 2, -1e-6)
                self.assertLessEqual(y + h / 2, 1 + 1e-6)
                counts[cid] += 1
            self.assertEqual(counts[0], int(row["helmet_head_count"]))
            self.assertEqual(counts[1], int(row["head_count"]))
            totals.update(counts)
        self.assertEqual(totals, {0: 597, 1: 316})

    def test_public_images_exist_in_upstream_index(self):
        names = []
        for split in ("train", "valid", "test"):
            data = json.loads((ROOT / f"datasets/bike-helmet-detection/annotations/{split}.coco.json").read_text(encoding="utf-8"))
            names.extend(item["file_name"] for item in data["images"])
        counts = Counter(names)
        labels = json.loads((EXPERIMENT / "public_yolo_labels.json").read_text(encoding="utf-8"))
        for name in labels["images"]:
            self.assertEqual(counts[name], 1, name)

    def test_training_summary_matches_saved_epochs(self):
        summary = json.loads((EXPERIMENT / "training_summary.json").read_text(encoding="utf-8"))
        with (EXPERIMENT / "training_results.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), summary["epochs_completed"])
        self.assertEqual([int(row["epoch"]) for row in rows], list(range(1, len(rows) + 1)))
        best = rows[summary["best_epoch_by_fitness"] - 1]
        fields = {"precision": "metrics/precision(B)", "recall": "metrics/recall(B)",
                  "map50": "metrics/mAP50(B)", "map50_95": "metrics/mAP50-95(B)"}
        for name, key in fields.items():
            self.assertAlmostEqual(float(best[key]), summary["best_epoch_metrics"][name], places=5)

    def test_metric_tables_and_json_agree(self):
        with (EXPERIMENT / "metrics.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r["split"], r["class"]) for r in rows},
                         {(s, c) for s in ("val", "test") for c in ("all", "helmet_head", "head")})
        for split in ("val", "test"):
            data = json.loads((EXPERIMENT / f"{split}_metrics.json").read_text(encoding="utf-8"))
            targets = {"all": data["overall"], **{r["class_name"]: r for r in data["per_class"]}}
            for row in rows:
                if row["split"] != split:
                    continue
                for key in ("precision", "recall", "map50", "map50_95"):
                    value = float(row[key])
                    self.assertTrue(math.isfinite(value) and 0 <= value <= 1)
                    self.assertAlmostEqual(value, targets[row["class"]][key], places=10)


if __name__ == "__main__":
    unittest.main()
