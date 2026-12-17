"""Train, evaluate or predict with YOLOv8n using an explicit dataset configuration."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("train", "evaluate", "predict"))
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--weights", help="Required for evaluation and prediction; defaults to yolov8n.pt for training")
    parser.add_argument("--output", type=Path, default=Path("runs/helmet"))
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--split", choices=("val", "test"), default="val")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--patience", type=int, default=20)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--conf", type=float, default=0.25)
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error("--data must point to an existing data.yaml")
    if args.action != "train" and not args.weights:
        parser.error("--weights is required for evaluation/prediction")
    if not 0 <= args.conf <= 1 or min(args.epochs, args.imgsz, args.batch) <= 0 or min(args.workers, args.patience) < 0:
        parser.error("Invalid training or confidence parameter")
    import yaml
    from ultralytics import YOLO

    model = YOLO(args.weights or "yolov8n.pt")
    common = dict(imgsz=args.imgsz, device=args.device, project=str(args.output.resolve()))
    if args.action == "train":
        model.train(data=str(args.data.resolve()), epochs=args.epochs, patience=args.patience,
                    batch=args.batch, workers=args.workers, seed=args.seed,
                    deterministic=True, optimizer="auto", name="train", **common)
    elif args.action == "evaluate":
        metrics = model.val(data=str(args.data.resolve()), split=args.split, batch=args.batch,
                            workers=args.workers, plots=True, name=f"evaluate_{args.split}", **common)
        result = dict(split=args.split, results=metrics.results_dict, speed_ms=metrics.speed)
        (Path(metrics.save_dir) / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))
    else:
        config = yaml.safe_load(args.data.read_text(encoding="utf-8-sig"))
        base = Path(config.get("path", "."))
        if not base.is_absolute():
            base = args.data.resolve().parent / base
        if not isinstance(config.get(args.split), str):
            parser.error("Prediction requires a single image directory in the selected YAML split")
        source = base / config[args.split]
        if not source.is_dir():
            parser.error(f"Prediction source is not an image directory: {source}")
        model.predict(source=str(source), conf=args.conf, save=True, save_txt=True,
                      save_conf=True, name=f"predict_{args.split}", **common)


if __name__ == "__main__":
    main()
