"""Boundary and regression checks for DMS event/frame QC."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def frames(count, **labels):
    return [{"frame": str(i), "eye": labels.get("eye", "open"),
             "mouth": labels.get("mouth", "closed"), "head": "front",
             "gaze": labels.get("gaze", "road")} for i in range(count)]


def event(kind, start, end, row=1):
    return {"event": kind, "start": str(start), "end": str(end), "row": str(row)}


class EventFrameTest(unittest.TestCase):
    def check_flags(self, rows, events):
        lot = {"frames": {"clip": rows}, "events": {"clip": events}}
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame(lot)
            return list(qc.FLAGS)

    def test_event_consistency_and_half_threshold(self):
        rows = frames(30, mouth="yawn")
        for r in rows[:15]:
            r["mouth"] = "closed"
        self.assertFalse(any(f["quy_tac"] == "su_kien_vs_frame" for f in
                             self.check_flags(rows, [event("yawn", 0, 29)])))
        rows[15]["mouth"] = "closed"
        self.assertTrue(any(f["quy_tac"] == "su_kien_vs_frame" for f in
                            self.check_flags(rows, [event("yawn", 0, 29)])))
        phone = frames(30, gaze="phone")
        for r in phone[:16]:
            r["gaze"] = "road"
        self.assertTrue(any(f["quy_tac"] == "su_kien_vs_frame" for f in
                            self.check_flags(phone, [event("phone", 0, 29)])))
        opened = self.check_flags(frames(3), [event("eyes_closed", 0, 2)])
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in opened],
                         [("su_kien_vs_frame", "0-2")])

    def test_missing_events_and_half_coverage(self):
        for kind, labels, count in [("eyes_closed", {"eye": "closed"}, 16),
                                    ("yawn", {"mouth": "yawn"}, 30),
                                    ("phone", {"gaze": "phone"}, 30)]:
            with self.subTest(kind=kind):
                rows = frames(count, **labels)
                self.assertTrue(any(f["quy_tac"] == "frame_thieu_su_kien" for f in self.check_flags(rows, [])))
                self.assertFalse(any(f["quy_tac"] == "frame_thieu_su_kien" for f in
                                     self.check_flags(rows, [event(kind, 0, count // 2 - 1)])))
                self.assertTrue(any(f["quy_tac"] == "frame_thieu_su_kien" for f in
                                    self.check_flags(rows, [event(kind, 0, count // 2 - 2)])))
                self.assertFalse(any(f["quy_tac"] == "frame_thieu_su_kien" for f in
                                     self.check_flags(rows[:-1], [])))

    def test_invalid_value_overlap_and_invalid_intervals(self):
        rows = frames(4)
        rows[1]["gaze"] = "invalid"
        flags = self.check_flags(rows, [event("phone", 0, 1), event("phone", 1, 3, 2),
                                        event("phone", 3, 2, 3)])
        self.assertTrue(any(f["quy_tac"] == "gia_tri_khong_hop_le" and f["vi_tri"] == "1-1" for f in flags))
        self.assertEqual([f["vi_tri"] for f in flags if f["quy_tac"] == "chong_lan"], ["1-1"])

    def test_missing_frame_does_not_join_runs_or_infer_event_proportion(self):
        rows = frames(31, mouth="yawn")
        del rows[15]
        flags = self.check_flags(rows, [event("phone", 0, 30)])
        self.assertFalse(any(f["quy_tac"] in {"frame_thieu_su_kien", "su_kien_vs_frame"} for f in flags))


if __name__ == "__main__":
    unittest.main()
