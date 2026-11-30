from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from PIL import Image


DATASET_REPO = "shravya11/bike-helmet-dataset"
DATASET_URL = f"https://huggingface.co/datasets/{DATASET_REPO}"
SOURCE_SPLITS = {"train": "train", "valid": "val", "test": "test"}
COCO_TO_YOLO = {"With Helmet": 0, "Without Helmet": 1}
YOLO_NAMES = {0: "helmet_head", 1: "head"}


def parse_args() -> argparse.Namespace:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Download and convert the annotated Bike Helmet Detection dataset."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "datasets" / "bike-helmet-detection",
        help="Output dataset directory.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=24,
        help="Number of concurrent image downloads.",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=4,
        help="Download attempts per file.",
    )
    parser.add_argument(
        "--convert",
        action="store_true",
        help="Convert the downloaded COCO annotations to YOLO labels.",
    )
    return parser.parse_args()


def read_url(
    url: str,
    retries: int = 4,
) -> tuple[bytes, dict[str, str]]:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 bike-helmet-downloader/1.0"},
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read(), dict(response.headers.items())
        except (OSError, urllib.error.URLError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2**attempt, 10))
    raise RuntimeError(f"Failed to read {url}: {last_error}")


def read_json(url: str) -> dict:
    content, _ = read_url(url)
    return json.loads(content)


def list_split_files(source_split: str) -> list[str]:
    url = (
        f"https://huggingface.co/api/datasets/{DATASET_REPO}/tree/main/"
        f"{quote(source_split)}?recursive=true&expand=true"
    )
    files: list[str] = []
    visited: set[str] = set()

    while url:
        if url in visited:
            raise RuntimeError(f"Pagination loop while listing {source_split}: {url}")
        visited.add(url)
        content, headers = read_url(url)
        entries = json.loads(content)
        files.extend(
            entry["path"]
            for entry in entries
            if entry.get("type") == "file"
            and Path(entry["path"]).suffix.lower() in {".jpg", ".jpeg"}
        )

        link_header = next(
            (value for key, value in headers.items() if key.lower() == "link"),
            "",
        )
        match = re.search(r'<([^>]+)>;\s*rel="next"', link_header)
        url = match.group(1) if match else ""

    if not files:
        raise RuntimeError(f"No image files found for split {source_split!r}")
    return files


def resolve_url(path: str) -> str:
    return (
        f"https://huggingface.co/datasets/{DATASET_REPO}/resolve/main/"
        f"{quote(path, safe='/')}?download=true"
    )


def download_file(
    path: str,
    destination: Path,
    retries: int,
) -> tuple[str, bool, str]:
    if destination.exists() and destination.stat().st_size > 0:
        return path, False, ""

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial_path = destination.with_name(f"{destination.name}.part")
    try:
        content, _ = read_url(resolve_url(path), retries=retries)
        if not content:
            raise ValueError("Downloaded file is empty.")
        partial_path.write_bytes(content)
        os.replace(partial_path, destination)
        return path, True, ""
    except Exception as exc:
        partial_path.unlink(missing_ok=True)
        return path, False, str(exc)


def write_data_yaml(output: Path) -> None:
    lines = [
        "train: images/train",
        "val: images/val",
        "test: images/test",
        "names:",
    ]
    lines.extend(f"  {class_id}: {name}" for class_id, name in YOLO_NAMES.items())
    (output / "data.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def convert_coco_split(
    output: Path,
    source_split: str,
    target_split: str,
) -> tuple[int, int, Counter[int]]:
    annotation_path = output / "annotations" / f"{source_split}.coco.json"
    coco = json.loads(annotation_path.read_text(encoding="utf-8"))
    category_names = {category["id"]: category["name"] for category in coco["categories"]}
    annotations_by_image: dict[int, list[dict]] = defaultdict(list)
    for annotation in coco["annotations"]:
        annotations_by_image[annotation["image_id"]].append(annotation)

    label_dir = output / "labels" / target_split
    label_dir.mkdir(parents=True, exist_ok=True)
    class_counts: Counter[int] = Counter()
    box_count = 0

    for image_record in coco["images"]:
        image_name = Path(image_record["file_name"]).name
        image_path = output / "images" / target_split / image_name
        if not image_path.is_file() or image_path.stat().st_size == 0:
            raise FileNotFoundError(f"Missing downloaded image: {image_path}")

        width = float(image_record["width"])
        height = float(image_record["height"])
        if width <= 0 or height <= 0:
            raise ValueError(f"Invalid image dimensions in {annotation_path}: {image_name}")

        lines: list[str] = []
        for annotation in annotations_by_image.get(image_record["id"], []):
            category_name = category_names.get(annotation["category_id"])
            if category_name not in COCO_TO_YOLO:
                continue

            x, y, box_width, box_height = (
                float(value) for value in annotation["bbox"]
            )
            x_center = (x + box_width / 2) / width
            y_center = (y + box_height / 2) / height
            norm_width = box_width / width
            norm_height = box_height / height
            values = (x_center, y_center, norm_width, norm_height)
            if any(value < 0 or value > 1 for value in values):
                raise ValueError(f"Out-of-range box in {annotation_path}: {annotation}")

            class_id = COCO_TO_YOLO[category_name]
            class_counts[class_id] += 1
            box_count += 1
            lines.append(
                f"{class_id} {x_center:.8f} {y_center:.8f} "
                f"{norm_width:.8f} {norm_height:.8f}"
            )

        label_path = label_dir / f"{Path(image_name).stem}.txt"
        label_path.write_text("\n".join(lines), encoding="utf-8")

    return len(coco["images"]), box_count, class_counts


def verify_images(output: Path) -> int:
    images = sorted((output / "images").glob("*/*.jpg"))
    for image_path in images:
        with Image.open(image_path) as image:
            image.verify()
    return len(images)


def main() -> int:
    args = parse_args()
    output = args.output.resolve()
    for target_split in SOURCE_SPLITS.values():
        (output / "images" / target_split).mkdir(parents=True, exist_ok=True)
        if args.convert:
            (output / "labels" / target_split).mkdir(parents=True, exist_ok=True)
    (output / "annotations").mkdir(parents=True, exist_ok=True)

    downloads: list[tuple[str, Path]] = []
    for source_split, target_split in SOURCE_SPLITS.items():
        annotation_source = f"{source_split}/_annotations.coco.json"
        annotation_destination = output / "annotations" / f"{source_split}.coco.json"
        downloads.append((annotation_source, annotation_destination))
        for path in list_split_files(source_split):
            downloads.append(
                (path, output / "images" / target_split / Path(path).name)
            )

    completed = 0
    downloaded = 0
    failures: list[tuple[str, str]] = []
    started_at = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(download_file, path, destination, args.retries): path
            for path, destination in downloads
        }
        for future in concurrent.futures.as_completed(futures):
            path, was_downloaded, error = future.result()
            completed += 1
            downloaded += int(was_downloaded)
            if error:
                failures.append((path, error))
            if completed == len(downloads) or completed % 100 == 0:
                elapsed = time.monotonic() - started_at
                print(
                    f"{completed}/{len(downloads)} files checked, "
                    f"{downloaded} downloaded, {len(failures)} failed, {elapsed:.1f}s"
                )

    if failures:
        failure_path = output / "failed_downloads.txt"
        failure_path.write_text(
            "\n".join(f"{path}\t{error}" for path, error in failures) + "\n",
            encoding="utf-8",
        )
        print(f"{len(failures)} downloads failed; see {failure_path}")
        return 1

    if not args.convert:
        print(f"Download complete: {len(downloads)} files in {output}")
        return 0

    split_stats: dict[str, dict] = {}
    for source_split, target_split in SOURCE_SPLITS.items():
        image_count, box_count, class_counts = convert_coco_split(
            output,
            source_split,
            target_split,
        )
        split_stats[target_split] = {
            "images": image_count,
            "boxes": box_count,
            "class_boxes": {
                YOLO_NAMES[class_id]: class_counts[class_id]
                for class_id in sorted(YOLO_NAMES)
            },
        }

    verify_images(output)
    write_data_yaml(output)
    metadata = {
        "name": "Bike Helmet Detection",
        "status": "active",
        "source": {
            "repository": DATASET_REPO,
            "url": DATASET_URL,
            "roboflow_url": (
                "https://universe.roboflow.com/vehicle-tracking-wxxxy/"
                "bike-helmet-detection-2vdjo-dki1r"
            ),
            "license_metadata": "CC-BY-4.0",
            "license_source_page": "Public Domain / Public License",
        },
        "class_mapping": {
            "With Helmet": {"id": 0, "name": "helmet_head"},
            "Without Helmet": {"id": 1, "name": "head"},
        },
        "original_splits": split_stats,
        "total_images": sum(item["images"] for item in split_stats.values()),
        "total_boxes": sum(item["boxes"] for item in split_stats.values()),
    }
    (output / "dataset_info.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"Done: {metadata['total_images']} images, "
        f"{metadata['total_boxes']} boxes."
    )
    for split, stats in split_stats.items():
        print(f"  {split}: {stats['images']} images, {stats['boxes']} boxes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
