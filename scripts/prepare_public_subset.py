"""Export the published 360-image subset as a YOLO dataset; never reads photo/."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ("train", "val", "test")


def prepare(source: Path, annotations: Path, output: Path) -> dict:
    import yaml

    if output.exists():
        raise FileExistsError(f"Output already exists; choose a new directory: {output}")
    if not source.is_dir():
        raise FileNotFoundError(source)
    data = json.loads(annotations.read_text(encoding="utf-8-sig"))
    images = data["images"]
    if not images:
        raise ValueError("Annotation manifest is empty")
    plan = []
    stems = set()
    counts = Counter()
    # Validate all inputs before writing any output files.
    for name, item in images.items():
        if Path(name).name != name or "/" in name or "\\" in name or Path(name).suffix.lower() not in (".jpg", ".jpeg", ".png"):
            raise ValueError(f"Invalid image filename: {name}")
        split = item["split"]
        if split not in SPLITS or Path(name).stem in stems:
            raise ValueError(f"Invalid split or duplicate image stem: {name}")
        stems.add(Path(name).stem)
        matches = [source / original / name for original in SPLITS if (source / original / name).is_file()]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one source image for {name}; found {len(matches)}. Run git lfs pull first.")
        if matches[0].read_bytes()[:80].startswith(b"version https://git-lfs.github.com/spec/v1"):
            raise ValueError(f"Git LFS pointer instead of image: {matches[0]}; run git lfs pull")
        lines = []
        for row in item["labels"]:
            if len(row) != 5 or row[0] not in (0, 1):
                raise ValueError(f"Invalid label: {name}: {row}")
            cid, x, y, w, h = row
            if not (all(math.isfinite(v) for v in (x, y, w, h)) and 0 < w <= 1 and 0 < h <= 1
                    and x - w / 2 >= -1e-6 and x + w / 2 <= 1 + 1e-6
                    and y - h / 2 >= -1e-6 and y + h / 2 <= 1 + 1e-6):
                raise ValueError(f"Invalid normalized box: {name}: {row}")
            lines.append(f"{int(cid)} {x:.8f} {y:.8f} {w:.8f} {h:.8f}")
        counts[split] += 1
        plan.append((matches[0], split, name, lines))
    if any(not counts[split] for split in SPLITS):
        raise ValueError("All three splits must contain images")
    output.mkdir(parents=True)
    for split in SPLITS:
        (output / "images" / split).mkdir(parents=True)
        (output / "labels" / split).mkdir(parents=True)
    for original, split, name, lines in plan:
        shutil.copyfile(original, output / "images" / split / name)
        (output / "labels" / split / (Path(name).stem + ".txt")).write_text(
            "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    config = dict(path=output.resolve().as_posix(), train="images/train", val="images/val",
                  test="images/test", names={0: "helmet_head", 1: "head"})
    (output / "data.yaml").write_text(yaml.safe_dump(config, allow_unicode=True), encoding="utf-8")
    return dict(counts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "datasets/bike-helmet-detection/images")
    parser.add_argument("--annotations", type=Path, default=ROOT / "experiments/course-400/public_yolo_labels.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.annotations, args.output), indent=2))


if __name__ == "__main__":
    main()
