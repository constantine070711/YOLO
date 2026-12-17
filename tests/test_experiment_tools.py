import json
from pathlib import Path
import tempfile
import unittest

from scripts.count_detections import load_rows, match
from scripts.prepare_public_subset import prepare


class DetectionCountsTests(unittest.TestCase):
    def test_duplicate_predictions_only_match_once(self):
        gt = [[0, .5, .5, .2, .2]]
        predictions = [[0, .5, .5, .2, .2, .8], [0, .5, .5, .2, .2, .9]]
        tp, fp, fn = match(gt, predictions)
        self.assertEqual((tp[0], fp[0], fn[0]), (1, 1, 0))

    def test_wrong_class_counts_as_fp_and_fn(self):
        tp, fp, fn = match([[0, .5, .5, .2, .2]], [[1, .5, .5, .2, .2, .9]])
        self.assertEqual((sum(tp.values()), fp[1], fn[0]), (0, 1, 1))

    def test_background_and_missing_detection(self):
        tp, fp, fn = match([], [[1, .5, .5, .2, .2, .9]])
        self.assertEqual((sum(tp.values()), fp[1], sum(fn.values())), (0, 1, 0))
        tp, fp, fn = match([[0, .5, .5, .2, .2]], [])
        self.assertEqual((sum(tp.values()), sum(fp.values()), fn[0]), (0, 0, 1))

    def test_nonoverlapping_boxes_do_not_match(self):
        tp, fp, fn = match([[0, .1, .1, .1, .1]], [[0, .9, .9, .1, .1, .9]])
        self.assertEqual((tp[0], fp[0], fn[0]), (0, 1, 1))

    def test_reject_invalid_and_nonfinite_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "label.txt"
            for content in ("0 nan .5 .2 .2", "2 .5 .5 .2 .2", "0 .5 .5 0 .2"):
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_rows(path)
            path.write_text("", encoding="utf-8")
            self.assertEqual(load_rows(path), [])


class PublicSubsetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        images = {}
        for index, split in enumerate(("train", "val", "test")):
            directory = self.source / split
            directory.mkdir(parents=True)
            name = f"public-{index}.jpg"
            (directory / name).write_bytes(b"fixture-image-" + str(index).encode())
            images[name] = dict(split=split, labels=[[0, .5, .5, .2, .2]])
        self.manifest = self.root / "labels.json"
        self.manifest.write_text(json.dumps(dict(images=images)), encoding="utf-8")
        self.output = self.root / "export"

    def test_export_and_existing_directory_protection(self):
        self.assertEqual(prepare(self.source, self.manifest, self.output), dict(train=1, val=1, test=1))
        self.assertEqual(len(list((self.output / "labels").glob("*/*.txt"))), 3)
        self.assertTrue((self.output / "data.yaml").is_file())
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.manifest, self.output)

    def test_missing_source_does_not_create_partial_dataset(self):
        (self.source / "test/public-2.jpg").unlink()
        with self.assertRaises(ValueError):
            prepare(self.source, self.manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_reject_path_traversal(self):
        self.manifest.write_text(json.dumps(dict(images={"../outside.jpg": dict(split="train", labels=[])})), encoding="utf-8")
        with self.assertRaises(ValueError):
            prepare(self.source, self.manifest, self.output)
        self.assertFalse(self.output.exists())

    def test_lfs_pointer_is_not_treated_as_an_image(self):
        (self.source / "test/public-2.jpg").write_bytes(b"version https://git-lfs.github.com/spec/v1\n")
        with self.assertRaises(ValueError):
            prepare(self.source, self.manifest, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
