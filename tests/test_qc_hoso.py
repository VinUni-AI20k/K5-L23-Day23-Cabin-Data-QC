"""Unit tests cho mảng Hồ sơ (src/qc_hoso.py — TV1)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def _phieu(pid, **overrides):
    row = {
        "consent_id": "C001",
        "person_id": pid,
        "phien_ban": "v2",
        "muc_dich": "1",
        "du_lieu": "1",
        "thoi_han": "1",
        "rut_lai": "1",
        "lien_he": "1",
        "don_vi": "1",
        "nguoi_tick": "nguoi_tham_gia",
        "trang_thai": "hieu_luc",
        "ngay_rut": "",
    }
    row.update(overrides)
    return row


class HosoQCTest(unittest.TestCase):
    def test_todo1_phieu_all_error_types_and_valid_cases(self):
        lot = {
            "manifest": [
                # 5 ca sai
                {"file": "a.mp4", "person_id": "P001", "source": "real", "consent_id": ""},
                {"file": "b.mp4", "person_id": "P002", "source": "real", "consent_id": "C999"},
                {"file": "c.mp4", "person_id": "P003", "source": "real", "consent_id": "C001"},
                {"file": "d.mp4", "person_id": "P004", "source": "real", "consent_id": "C004"},
                {"file": "e.mp4", "person_id": "P005", "source": "real", "consent_id": "C005"},
                {"file": "f.mp4", "person_id": "P006", "source": "real", "consent_id": "C006"},
                # 2 ca hợp lệ (real đủ điều kiện + synth không cần phiếu)
                {"file": "ok_real.mp4", "person_id": "P001", "source": "real", "consent_id": "C001"},
                {"file": "syn_0001.png", "person_id": "SYN-0001", "source": "synth", "consent_id": ""},
            ],
            "phieu": {
                "C001": _phieu("P001", consent_id="C001"),
                "C004": _phieu("P004", consent_id="C004", trang_thai="da_rut"),
                "C005": _phieu("P005", consent_id="C005", lien_he="0"),
                "C006": _phieu("P006", consent_id="C006", nguoi_tick="nhan_vien"),
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(
            got,
            {
                ("a.mp4", "consent_id", "thieu_phieu"),
                ("b.mp4", "consent_id", "phieu_khong_ton_tai"),
                ("c.mp4", "consent_id", "phieu_sai_nguoi"),
                ("d.mp4", "consent_id", "phieu_khong_hop_le"),
                ("e.mp4", "consent_id", "phieu_khong_hop_le"),
                ("f.mp4", "consent_id", "phieu_khong_hop_le"),
            },
        )

    def test_todo2_split_leakage_and_coverage_matrix_including_zero_cell(self):
        lot = {
            "manifest": [
                {"file": "syn_1.png", "person_id": "SYN-1", "source": "synth", "light": "ngay"},
                {"file": "syn_2.png", "person_id": "SYN-2", "source": "synth", "light": "ham"},
                {"file": "c1.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "c2.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "c3.mp4", "person_id": "P002", "source": "real", "light": "ham"},
            ],
            "chia_tap": {
                "syn_1.png": "test",
                "syn_2.png": "train",
                "c1.mp4": "train",
                "c2.mp4": "test",
                "c3.mp4": "train",
            },
            "nguoi": {
                "P001": {"phu_kien": "kinh"},
                "P002": {"phu_kien": "kinh"},
            },
            "muc_tieu": {
                "muc_tieu_moi_o": 2,
                "hang": ["kinh", "khong"],
                "cot": ["ngay", "ham"],
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(
            got,
            {
                ("syn_1.png", "split", "synth_trong_test"),
                ("P001", "split", "ro_ri_nguoi"),
                ("ma_tran", "kinh|ham", "o_thieu"),
                ("ma_tran", "khong|ngay", "o_thieu"),
                ("ma_tran", "khong|ham", "o_thieu"),
            },
        )

    def test_danh_tinh_co_ban_va_nang_cao_and_gps_trap(self):
        lot = {
            "manifest": [
                # Các ca sai
                {"file": "Nguyen_Van_An_ngap.mp4", "ghi_chu": ""},
                {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
                {"file": "cab_2252.mp4", "ghi_chu": "GPS 21.0285,105.8542 bãi thử"},
                {"file": "cab_2078.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
                {"file": "cab_2276.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
                # Các ca hợp lệ / bẫy
                {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
                {"file": "cab_2020.mp4", "ghi_chu": "GPS tắt"},
                {"file": "cab_2033.mp4", "ghi_chu": "phiếu gửi sau"},
                {"file": "cab_2275.mp4", "ghi_chu": "đã đồng ý miệng"},
                {"file": "syn_0001.png", "ghi_chu": ""},
            ]
        }
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(lot)
            qc.tuychon_danh_tinh_nang_cao(lot)
            got = [(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS]
        self.assertEqual(
            sorted(got),
            sorted([
                ("Nguyen_Van_An_ngap.mp4", "file", "danh_tinh_ten"),
                ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
                ("cab_2252.mp4", "ghi_chu", "danh_tinh_gps"),
                ("cab_2078.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
                ("cab_2276.mp4", "ghi_chu", "danh_tinh_bien_so"),
            ]),
        )

    def test_prompt_ai_5_sai_5_dung(self):
        """Chứng minh bộ thử 5 ca SAI (5 cờ) và 5 ca ĐÚNG (0 cờ) trong ket-qua/prompt_ai.md."""
        phieu = {
            "C901": _phieu("P901", consent_id="C901"),
            "C904": _phieu("P904", consent_id="C904", trang_thai="da_rut"),
            "C905": _phieu("P905", consent_id="C905", nguoi_tick="nhan_vien", lien_he="0"),
            "C906": _phieu("P906", consent_id="C906"),
        }
        bo_sai = {
            "manifest": [
                {"file": "clip_sai_01.mp4", "person_id": "P901", "source": "real", "consent_id": "", "ghi_chu": "đã đồng ý miệng"},
                {"file": "clip_sai_02.mp4", "person_id": "P902", "source": "real", "consent_id": "C999", "ghi_chu": ""},
                {"file": "clip_sai_03.mp4", "person_id": "P903", "source": "real", "consent_id": "C901", "ghi_chu": ""},
                {"file": "clip_sai_04.mp4", "person_id": "P904", "source": "real", "consent_id": "C904", "ghi_chu": ""},
                {"file": "clip_sai_05.mp4", "person_id": "P905", "source": "real", "consent_id": "C905", "ghi_chu": ""},
            ],
            "phieu": phieu,
        }
        bo_dung = {
            "manifest": [
                {"file": "clip_dung_01.mp4", "person_id": "P901", "source": "real", "consent_id": "C901", "ghi_chu": ""},
                {"file": "clip_dung_02.mp4", "person_id": "P901", "source": "real", "consent_id": "C901", "ghi_chu": ""},
                {"file": "clip_dung_03.mp4", "person_id": "P906", "source": "real", "consent_id": "C906", "ghi_chu": "GPS tắt khi thu"},
                {"file": "syn_dung_04.png", "person_id": "SYN-901", "source": "synth", "consent_id": "", "ghi_chu": ""},
                {"file": "syn_dung_05.png", "person_id": "SYN-902", "source": "synth", "consent_id": "", "ghi_chu": ""},
            ],
            "phieu": phieu,
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(bo_sai)
            got_sai = [(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS]
        self.assertEqual(len(got_sai), 5)
        self.assertEqual(
            got_sai,
            [
                ("clip_sai_01.mp4", "consent_id", "thieu_phieu"),
                ("clip_sai_02.mp4", "consent_id", "phieu_khong_ton_tai"),
                ("clip_sai_03.mp4", "consent_id", "phieu_sai_nguoi"),
                ("clip_sai_04.mp4", "consent_id", "phieu_khong_hop_le"),
                ("clip_sai_05.mp4", "consent_id", "phieu_khong_hop_le"),
            ],
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(bo_dung)
            self.assertEqual(qc.FLAGS, [])


if __name__ == "__main__":
    unittest.main()

