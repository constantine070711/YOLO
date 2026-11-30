from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ImageRecord:
    filename: str
    url: str
    split: str
    boxes: tuple[tuple[float, float, float, float, float], ...]


def parse_args() -> argparse.Namespace:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Download the Safety Helmet Detection NDJSON export as a YOLO dataset."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=project_root / "safety-helmet-detection.ndjson",
        help="Input NDJSON export.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "datasets" / "safety-helmet-detection",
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
        help="Download attempts per image.",
    )
    return parser.parse_args()


def load_records(source: Path) -> tuple[dict, list[ImageRecord]]:
    metadata: dict | None = None
    images: list[ImageRecord] = []

    with source.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            row_type = row.get("type")
            if row_type == "dataset":
                metadata = row
            elif row_type == "image":
                boxes = tuple(
                    tuple(float(value) for value in box)
                    for box in row.get("annotations", {}).get("boxes", [])
                )
                images.append(
                    ImageRecord(
                        filename=row["file"],
                        url=row["url"],
                        split=row["split"],
                        boxes=boxes,
                    )
                )
            else:
                raise ValueError(
                    f"Unsupported record type {row_type!r} at line {line_number}"
                )

    if metadata is None:
        raise ValueError("No dataset metadata record found.")
    if not images:
        raise ValueError("No image records found.")
    return metadata, images


def write_label(path: Path, record: ImageRecord) -> None:
    lines = []
    for box in record.boxes:
        if len(box) != 5:
            raise ValueError(f"Invalid box in {record.filename}: {box}")
        class_id, x_center, y_center, width, height = box
        lines.append(
            f"{int(class_id)} {x_center:.8f} {y_center:.8f} {width:.8f} {height:.8f}"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def download_one(
    image_path: Path,
    url: str,
    retries: int,
) -> tuple[str, bool, str]:
    if image_path.exists() and image_path.stat().st_size > 0:
        return image_path.name, False, ""

    partial_path = image_path.with_name(f"{image_path.name}.part")
    last_error = ""
    for attempt in range(1, retries + 1):
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 safety-helmet-downloader/1.0"},
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                content_type = response.headers.get("Content-Type", "")
                if not content_type.startswith("image/"):
                    raise ValueError(f"Unexpected Content-Type: {content_type!r}")
                with partial_path.open("wb") as output:
                    while chunk := response.read(1024 * 1024):
                        output.write(chunk)
            if partial_path.stat().st_size == 0:
                raise ValueError("Downloaded file is empty.")
            os.replace(partial_path, image_path)
            return image_path.name, True, ""
        except (OSError, ValueError, urllib.error.URLError) as exc:
            last_error = str(exc)
            partial_path.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(min(2**attempt, 10))
    return image_path.name, False, last_error


def write_dataset_yaml(output: Path, metadata: dict) -> None:
    names = metadata["class_names"]
    yaml_lines = [
        "train: images/train",
        "val: images/val",
        "names:",
    ]
    for class_id in sorted(names, key=int):
        yaml_lines.append(f"  {class_id}: {names[class_id]}")
    (output / "data.yaml").write_text(
        "\n".join(yaml_lines) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    args = parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Source NDJSON not found: {source}")

    metadata, records = load_records(source)
    splits = sorted({record.split for record in records})
    for split in splits:
        (output / "images" / split).mkdir(parents=True, exist_ok=True)
        (output / "labels" / split).mkdir(parents=True, exist_ok=True)

    for record in records:
        image_path = output / "images" / record.split / record.filename
        label_path = output / "labels" / record.split / f"{image_path.stem}.txt"
        write_label(label_path, record)

    write_dataset_yaml(output, metadata)
    total = len(records)
    print(f"Prepared labels and data.yaml for {total} images in {output}")

    completed = 0
    downloaded = 0
    failures: list[tuple[str, str]] = []
    started_at = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(
                download_one,
                output / "images" / record.split / record.filename,
                record.url,
                args.retries,
            ): record
            for record in records
        }
        for future in concurrent.futures.as_completed(futures):
            filename, was_downloaded, error = future.result()
            completed += 1
            downloaded += int(was_downloaded)
            if error:
                failures.append((filename, error))
            if completed == total or completed % 100 == 0:
                elapsed = time.monotonic() - started_at
                print(
                    f"{completed}/{total} checked, {downloaded} downloaded, "
                    f"{len(failures)} failed, {elapsed:.1f}s"
                )

    split_counts = {
        split: sum(record.split == split for record in records) for split in splits
    }
    manifest = {
        "dataset": metadata,
        "split_counts": split_counts,
        "image_count": total,
        "box_count": sum(len(record.boxes) for record in records),
        "failed_downloads": len(failures),
    }
    (output / "dataset_info.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    if failures:
        failure_path = output / "failed_downloads.txt"
        failure_path.write_text(
            "\n".join(f"{name}\t{error}" for name, error in failures) + "\n",
            encoding="utf-8",
        )
        print(f"{len(failures)} downloads failed; see {failure_path}")
        return 1

    print(
        f"Done: {sum(split_counts.values())} images "
        f"({', '.join(f'{k}={v}' for k, v in split_counts.items())})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
