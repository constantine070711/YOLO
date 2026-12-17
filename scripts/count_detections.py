"""Count TP/FP/FN using confidence-ordered, class-aware, one-to-one IoU matching."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path

NAMES = ("helmet_head", "head")


def load_rows(path: Path, prediction: bool = False) -> list:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        values = list(map(float, line.split()))
        if (len(values) != (6 if prediction else 5) or values[0] not in (0, 1)
                or not all(math.isfinite(v) for v in values)
                or not 0 < values[3] <= 1 or not 0 < values[4] <= 1
                or not 0 <= values[1] <= 1 or not 0 <= values[2] <= 1
                or (prediction and not 0 <= values[5] <= 1)):
            raise ValueError(f"Invalid YOLO label: {path}:{number}")
        values[0] = int(values[0])
        rows.append(values)
    return rows


def iou(a: list, b: list) -> float:
    _, ax, ay, aw, ah = a[:5]
    _, bx, by, bw, bh = b[:5]
    intersection = max(0, min(ax + aw / 2, bx + bw / 2) - max(ax - aw / 2, bx - bw / 2)) * max(
        0, min(ay + ah / 2, by + bh / 2) - max(ay - ah / 2, by - bh / 2))
    return intersection / max(aw * ah + bw * bh - intersection, 1e-12)


def match(gt: list, predictions: list, threshold: float = 0.5) -> tuple:
    used = set()
    tp, fp, fn = Counter(), Counter(), Counter()
    for prediction in sorted(predictions, key=lambda row: -row[5]):
        score, index = max(((iou(prediction, target), index)
                            for index, target in enumerate(gt)
                            if index not in used and target[0] == prediction[0]), default=(0, -1))
        if index >= 0 and score >= threshold:
            used.add(index)
            tp[prediction[0]] += 1
        else:
            fp[prediction[0]] += 1
    for index, target in enumerate(gt):
        if index not in used:
            fn[target[0]] += 1
    return tp, fp, fn


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.25, 0.5])
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--missing-predictions", choices=("error", "empty"), default="error")
    parser.add_argument("--output", type=Path, default=Path("runs/threshold_counts.json"))
    args = parser.parse_args()
    if not 0 < args.iou <= 1 or any(not 0 <= t <= 1 for t in args.thresholds):
        parser.error("IoU must be in (0,1]; confidence thresholds in [0,1]")
    if not args.labels.is_dir() or not args.predictions.is_dir():
        parser.error("Label and prediction directories must exist")
    paths = sorted(args.labels.glob("*.txt"))
    if not paths:
        parser.error("No ground-truth label files")
    extra = {p.stem for p in args.predictions.glob("*.txt")} - {p.stem for p in paths}
    if extra:
        parser.error("Predictions contain images outside the ground-truth split")
    totals = {t: [Counter(), Counter(), Counter()] for t in args.thresholds}
    for path in paths:
        gt = load_rows(path)
        predicted = args.predictions / path.name
        if not predicted.is_file() and args.missing_predictions == "error":
            raise FileNotFoundError(f"{predicted}; use --missing-predictions empty only after a complete export")
        rows = load_rows(predicted, prediction=True) if predicted.is_file() else []
        for threshold, accumulated in totals.items():
            counts = match(gt, [row for row in rows if row[5] >= threshold], args.iou)
            for total, count in zip(accumulated, counts):
                total.update(count)
    summary = []
    for threshold, counts in totals.items():
        for category in ("all", 0, 1):
            tp, fp, fn = [sum(count.values()) if category == "all" else count[category] for count in counts]
            summary.append(dict(confidence=threshold, **{"class": "all" if category == "all" else NAMES[category]},
                tp=tp, fp=fp, fn=fn, precision=tp / (tp + fp) if tp + fp else 0,
                recall=tp / (tp + fn) if tp + fn else 0,
                f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0))
    result = dict(iou_threshold=args.iou, image_count=len(paths), summary=summary,
                  matching="confidence-ordered greedy; class-aware; one-to-one; saved post-NMS predictions")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
