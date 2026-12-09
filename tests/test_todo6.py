"""Synthetic cases for the three required seatbelt-mask rules."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def mask(annotation_id, part="diagonal", seat="S1", x=0, width=10):
    right = x + width - 1
    return {
        "id": annotation_id,
        "category_id": 2,
        "attributes": {"part": part, "seat": seat},
        "segmentation": [[x, 0, right, 0, right, 9, x, 9]],
    }


class SeatbeltMaskTest(unittest.TestCase):
    def flags(self, annotations, pose=None, other_image=()):
        lot = {
            "coco": {"images": [
                {"id": 1, "width": 40, "height": 20},
                {"id": 2, "width": 40, "height": 20},
            ]},
            "ten_lop": {1: "person", 2: "seatbelt"},
            "anh": {1: annotations, 2: other_image},
            "pose": pose or {},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot)
            return [(f["doi_tuong"], f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS]

    def test_missing_diagonal_requires_same_seat_and_image(self):
        for label, belt, masks, other, expect_flag in (
            ("no mask", "fastened", [], [], True),
            ("lap only", "fastened", [mask(2, part="lap")], [], True),
            ("other seat", "fastened", [mask(2, seat="S2")], [], True),
            ("other image", "fastened", [], [mask(2)], True),
            ("matching diagonal", "fastened", [mask(2)], [], False),
            ("unknown belt", "unknown", [], [], False),
            ("not fastened", "not_fastened", [], [], False),
        ):
            with self.subTest(label=label):
                person = {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": belt}}
                expected = [("1", "thieu_mat_na", "ann=1")] if expect_flag else []
                self.assertEqual(self.flags([person, *masks], other_image=other), expected)

    def test_only_visible_wrists_inside_matching_diagonal_are_flagged(self):
        person = {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "unknown"}}
        for label, point, x, occ, outside, part, seat, expect_flag in (
            ("visible point 10", 10, "3", "0", "0", "diagonal", "S1", True),
            ("visible point 11", 11, "3", "0", "0", "diagonal", "S1", True),
            ("occluded", 10, "3", "1", "0", "diagonal", "S1", False),
            ("outside", 10, "3", "0", "1", "diagonal", "S1", False),
            ("next to mask", 10, "10", "0", "0", "diagonal", "S1", False),
            ("lap only", 10, "3", "0", "0", "lap", "S1", False),
            ("other seat", 10, "3", "0", "0", "diagonal", "S2", False),
        ):
            with self.subTest(label=label):
                pose = {1: {point: {"x": x, "y": "4", "occluded": occ, "outside": outside}}}
                expected = [("1", "mat_na_phu_tay", "ann=2;1")] if expect_flag else []
                self.assertEqual(self.flags([person, mask(2, part, seat)], pose), expected)

    def test_overlap_uses_smaller_area_and_strictly_greater_than_30_percent(self):
        # First mask: 100 pixels. Second: 200 pixels. Intersection: 10 pixels per shared column.
        for x, expect_flag in ((10, False), (8, False), (7, False), (6, True)):
            with self.subTest(shared_columns=10 - x):
                expected = [("1", "mat_na_trung", "ann=1;2")] if expect_flag else []
                self.assertEqual(self.flags([mask(1), mask(2, x=x, width=20)]), expected)


if __name__ == "__main__":
    unittest.main()
