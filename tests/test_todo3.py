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
        opened_rows = frames(16, eye="closed")
        for r in opened_rows[10:13]:
            r["eye"] = "open"
        opened = self.check_flags(opened_rows, [event("eyes_closed", 0, 15)])
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in opened],
                         [("su_kien_vs_frame", "10-12")])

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

    def test_inverted_event_does_not_flag_missing_event(self):
        rows = frames(40, gaze="phone")
        flags = self.check_flags(rows, [event("phone", 39, 0)])
        self.assertFalse(any(f["quy_tac"] == "frame_thieu_su_kien" for f in flags))

    def test_short_blink_event_does_not_double_flag_su_kien_vs_frame(self):
        rows = frames(10, eye="open")
        for i in range(2, 7):
            rows[i]["eye"] = "closed"
        flags = self.check_flags(rows, [event("eyes_closed", 2, 7)])
        self.assertFalse(any(f["quy_tac"] == "su_kien_vs_frame" for f in flags))

    def test_overlapping_duplicate_event_does_not_double_flag_su_kien_vs_frame(self):
        rows = frames(50, eye="open")
        for i in range(10, 30):
            rows[i]["eye"] = "closed"
        flags = self.check_flags(rows, [event("eyes_closed", 10, 29, 1),
                                        event("eyes_closed", 15, 35, 2)])
        self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in flags],
                         [("chong_lan", "15-29")])

    def test_cab_l01_todo3_zero_false_positives(self):
        import cham_report as grade

        root = Path(__file__).resolve().parents[1]
        lot = qc.nap_lo(str(root / "luyen" / "CAB-L01"))
        with patch.object(qc, "FLAGS", []):
            qc.dms_bang_su_kien(lot)
            qc.todo3_dms_su_kien_vs_frame(lot)
            dms_flags = list(qc.FLAGS)
        truth = [r for r in grade.doc_bang(root / "luyen" / "dap_an_CAB-L01.csv", grade.COT_DAP_AN)
                 if r["phan"] == "dms"]
        _, _, _, _, dung, nham, nham_bay, nham_khac, _ = grade.cham(dms_flags, truth)
        self.assertEqual(dung[grade.BAT_BUOC], 5)
        self.assertEqual(nham[grade.BAT_BUOC], 0)
        self.assertEqual(dict(nham_bay), {})
        self.assertEqual(sum(nham_khac.values()), 0)


if __name__ == "__main__":
    unittest.main()
