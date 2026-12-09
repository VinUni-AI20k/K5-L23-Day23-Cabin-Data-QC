"""Unit tests đối chứng cho TODO-3 (sự kiện DMS ↔ frame) và TODO-4 (EAR theo từng clip)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def _lam_frame(frame, eye="open", mouth="closed", head="front", gaze="road"):
    return {
        "clip": "c1",
        "frame": str(frame),
        "eye": eye,
        "mouth": mouth,
        "head": head,
        "gaze": gaze,
    }


def _diem_mat(frame, ear_trai=0.30, ear_phai=0.30, outside="0"):
    """Tạo tối thiểu 6 điểm cho mỗi mắt để ear_mat() trả đúng EAR mong muốn."""
    # Khoé ngang dài 10.0 -> dung = 2 * 10 * ear -> mỗi cặp đứng dài 10 * ear
    pts = []
    for base, ear in ((14, ear_trai), (22, ear_phai)):
        dy = 10.0 * ear
        # khoe: base (0,0) và base+4 (10,0); cặp đứng: (base+1, base+7) và (base+3, base+5)
        coords = {
            base: (0.0, 0.0),
            base + 4: (10.0, 0.0),
            base + 1: (3.0, -dy / 2),
            base + 7: (3.0, dy / 2),
            base + 3: (7.0, -dy / 2),
            base + 5: (7.0, dy / 2),
        }
        for pid, (x, y) in coords.items():
            pts.append({
                "clip": "c1",
                "frame": str(frame),
                "point_id": str(pid),
                "x": str(x),
                "y": str(y),
                "outside": outside,
            })
    return pts


def _du_lieu_dms(frames, events=None, diem=None):
    return {
        "frames": {"c1": frames},
        "events": {"c1": events or []},
        "diem": diem or {},
    }


class Todo3DmsSuKienTest(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()

    def test_valid_events_and_boundary_runs_raise_no_flags(self):
        # 16 frame closed đúng ngưỡng + 15 frame closed (dưới 16) + 30 frame yawn đúng 50% (15/30)
        frames = [_lam_frame(i) for i in range(120)]
        for i in range(0, 16):
            frames[i]["eye"] = "closed"
        for i in range(20, 35):  # 15 frame < 16 -> không cần sự kiện
            frames[i]["eye"] = "closed"
        for i in range(40, 55):  # 15/30 frame yawn trong đoạn 40..69 -> đạt đúng 50%
            frames[i]["mouth"] = "yawn"
        for i in range(70, 99):  # 29 frame phone < 30 -> không cần sự kiện
            frames[i]["gaze"] = "phone"
        events = [
            {"row": "2", "clip": "c1", "event": "eyes_closed", "start": "0", "end": "15"},
            {"row": "3", "clip": "c1", "event": "yawn", "start": "40", "end": "69"},
            {"row": "4", "clip": "c1", "event": "phone", "start": "70", "end": "98"},
        ]
        qc.todo3_dms_su_kien_vs_frame(_du_lieu_dms(frames, events))
        self.assertEqual(qc.FLAGS, [])

    def test_short_event_and_swapped_endpoints_not_double_flagged(self):
        # Sự kiện 6 frame (cơ bản bắt qua_ngan) và sự kiện đảo start/end (cơ bản bắt end<start)
        frames = [_lam_frame(i) for i in range(60)]
        frames[2]["eye"] = "closed"
        frames[5]["eye"] = "open"  # nằm ở cuối đoạn chớp mắt 6 frame
        for i in range(20, 50):
            frames[i]["gaze"] = "phone"
        events = [
            {"row": "2", "clip": "c1", "event": "eyes_closed", "start": "0", "end": "5"},
            {"row": "3", "clip": "c1", "event": "phone", "start": "49", "end": "20"},
        ]
        qc.todo3_dms_su_kien_vs_frame(_du_lieu_dms(frames, events))
        self.assertEqual(qc.FLAGS, [])

    def test_invalid_event_vs_frame_and_missing_event_and_overlap_and_invalid_value(self):
        frames = [_lam_frame(i) for i in range(130)]
        # eyes_closed chứa eye=open tại frame 10
        for i in range(0, 18):
            frames[i]["eye"] = "closed"
        frames[10]["eye"] = "open"
        # yawn event 20..49 chỉ có 14/30 frame yawn (< 50%)
        for i in range(20, 34):
            frames[i]["mouth"] = "yawn"
        # đoạn closed 60..75 (16 frame) không có sự kiện
        for i in range(60, 76):
            frames[i]["eye"] = "closed"
        # giá trị ngoài GIA_TRI tại frame 80..82
        for i in range(80, 83):
            frames[i]["gaze"] = ""
        # chồng lấn 2 sự kiện phone: 90..119 và 100..129
        for i in range(90, 130):
            frames[i]["gaze"] = "phone"
        events = [
            {"row": "2", "clip": "c1", "event": "eyes_closed", "start": "0", "end": "17"},
            {"row": "3", "clip": "c1", "event": "yawn", "start": "20", "end": "49"},
            {"row": "4", "clip": "c1", "event": "phone", "start": "90", "end": "119"},
            {"row": "5", "clip": "c1", "event": "phone", "start": "100", "end": "129"},
        ]
        qc.todo3_dms_su_kien_vs_frame(_du_lieu_dms(frames, events))
        got = {(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("su_kien_vs_frame", "0-17"),
            ("su_kien_vs_frame", "20-49"),
            ("frame_thieu_su_kien", "60-75"),
            ("gia_tri_khong_hop_le", "80-82"),
            ("chong_lan", "100-119"),
        })

    def test_frame_gap_breaks_contiguous_run(self):
        # 10 frame [0..9] và 10 frame [20..29] đều closed nhưng bị khuyết frame ở giữa -> không gộp thành 20
        frames = [_lam_frame(i, eye="closed") for i in list(range(10)) + list(range(20, 30))]
        qc.todo3_dms_su_kien_vs_frame(_du_lieu_dms(frames))
        self.assertEqual(qc.FLAGS, [])


class Todo4DmsEarTest(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()

    def test_glasses_low_ear_and_short_drop_do_not_flag(self):
        # Người đeo kính: trung vị mở = 0.20; tụt nhẹ xuống 0.14 (> 0.09) hoặc tụt sâu chỉ 4 frame (< 5) -> 0 cờ
        frames = [_lam_frame(i, eye="open") for i in range(30)]
        diem = {}
        for i in range(30):
            ear = 0.20
            if 5 <= i < 12:
                ear = 0.14
            elif 20 <= i < 24:  # chỉ 4 frame < 0.09
                ear = 0.03
            diem[("c1", i)] = _diem_mat(i, ear_trai=ear, ear_phai=ear)
        qc.todo4_dms_ear(_du_lieu_dms(frames, diem=diem))
        self.assertEqual(qc.FLAGS, [])

    def test_both_eyes_drop_merges_and_single_eye_drop_still_flags(self):
        frames = [_lam_frame(i, eye="open") for i in range(50)]
        diem = {}
        for i in range(50):
            ear_l, ear_r = 0.30, 0.30
            if 10 <= i <= 15:  # cả 2 mắt tụt 6 frame -> gộp thành 1 cờ 10-15
                ear_l, ear_r = 0.04, 0.05
            elif 30 <= i <= 34:  # chỉ mắt trái tụt 5 frame -> vẫn bắt cờ 30-34
                ear_l = 0.05
            diem[("c1", i)] = _diem_mat(i, ear_trai=ear_l, ear_phai=ear_r)
        qc.todo4_dms_ear(_du_lieu_dms(frames, diem=diem))
        self.assertEqual(
            [(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS],
            [("ear_vs_nhan", "10-15"), ("ear_vs_nhan", "30-34")],
        )


if __name__ == "__main__":
    unittest.main()
