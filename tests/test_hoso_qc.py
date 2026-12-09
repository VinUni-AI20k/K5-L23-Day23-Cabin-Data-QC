"""Unit tests cho phần Hồ sơ (TODO-1, TODO-2 và Danh tính nâng cao) — Nguyễn Trường Giang (2A202603073)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cham_report as grade
import kiem_cabin as qc


def _phieu_hop_le(cid, pid, **override):
    row = {
        "consent_id": cid,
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
    row.update(override)
    return row


class Todo1PhieuDongYTest(unittest.TestCase):
    """Kiểm thử 5 ca sai cố ý và 5 ca đúng hợp lệ cho TODO-1 (dẫn chứng trong ket-qua/prompt_ai.md)."""

    def _run_todo1(self, manifest, phieu):
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu({"manifest": manifest, "phieu": phieu})
            return list(qc.FLAGS)

    def test_5_ca_sai_co_y_ra_du_5_co(self):
        phieu = {
            "C101": _phieu_hop_le("C101", "P101"),
            "C102": _phieu_hop_le("C102", "P102", trang_thai="da_rut", ngay_rut="2026-12-01"),
            "C103": _phieu_hop_le("C103", "P103", lien_he="0"),
            "C104": _phieu_hop_le("C104", "P104", nguoi_tick="nhan_vien"),
        }
        manifest = [
            # 1. Clip thật thiếu consent_id
            {"file": "demo_01.mp4", "person_id": "P100", "source": "real", "consent_id": ""},
            # 2. Clip thật trỏ tới mã phiếu không tồn tại
            {"file": "demo_02.mp4", "person_id": "P100", "source": "real", "consent_id": "C999"},
            # 3. Clip thật dùng nhầm phiếu của người khác
            {"file": "demo_03.mp4", "person_id": "P105", "source": "real", "consent_id": "C101"},
            # 4. Clip thật dùng phiếu đã rút đồng ý
            {"file": "demo_04.mp4", "person_id": "P102", "source": "real", "consent_id": "C102"},
            # 5. Clip thật dùng phiếu thiếu ô tick (lien_he=0)
            {"file": "demo_05.mp4", "person_id": "P103", "source": "real", "consent_id": "C103"},
        ]
        flags = self._run_todo1(manifest, phieu)
        self.assertEqual(len(flags), 5)
        self.assertEqual(
            [(f["doi_tuong"], f["quy_tac"], f["vi_tri"]) for f in flags],
            [
                ("demo_01.mp4", "thieu_phieu", "consent_id"),
                ("demo_02.mp4", "phieu_khong_ton_tai", "consent_id"),
                ("demo_03.mp4", "phieu_sai_nguoi", "consent_id"),
                ("demo_04.mp4", "phieu_khong_hop_le", "consent_id"),
                ("demo_05.mp4", "phieu_khong_hop_le", "consent_id"),
            ],
        )

        # Kiểm thêm ca nhân viên tick sẵn (nguoi_tick=nhan_vien)
        flags_tick = self._run_todo1(
            [{"file": "demo_06.mp4", "person_id": "P104", "source": "real", "consent_id": "C104"}],
            phieu,
        )
        self.assertEqual(len(flags_tick), 1)
        self.assertEqual(flags_tick[0]["quy_tac"], "phieu_khong_hop_le")
        self.assertIn("nhan_vien", flags_tick[0]["chi_tiet"])

    def test_5_ca_dung_hop_le_ra_0_co(self):
        phieu = {
            "C201": _phieu_hop_le("C201", "P201"),
            "C202": _phieu_hop_le("C202", "P202"),
        }
        manifest = [
            # 1. Clip thật có phiếu hợp lệ đầy đủ 6 ô tick, tự nguyện, hiệu lực
            {"file": "ok_01.mp4", "person_id": "P201", "source": "real", "consent_id": "C201"},
            # 2. Clip thật thứ hai của cùng người dùng chung phiếu hợp lệ
            {"file": "ok_02.mp4", "person_id": "P201", "source": "real", "consent_id": "C201"},
            # 3. Clip thật của người khác có phiếu riêng hợp lệ
            {"file": "ok_03.mp4", "person_id": "P202", "source": "real", "consent_id": "C202"},
            # 4. Ảnh synthetic không có consent_id (hợp lệ theo Ô 2)
            {"file": "syn_ok_01.png", "person_id": "SYN-0001", "source": "synth", "consent_id": ""},
            # 5. Ảnh synthetic khác không có consent_id
            {"file": "syn_ok_02.png", "person_id": "SYN-0002", "source": "synth", "consent_id": ""},
        ]
        flags = self._run_todo1(manifest, phieu)
        self.assertEqual(flags, [])


class Todo2ChiaTapMaTranTest(unittest.TestCase):
    def _run_todo2(self, L):
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(L)
            return list(qc.FLAGS)

    def test_chia_tap_va_ma_tran_phu(self):
        L = {
            "manifest": [
                {"file": "a1.mp4", "person_id": "P01", "source": "real", "light": "ngay"},
                {"file": "a2.mp4", "person_id": "P01", "source": "real", "light": "ngay"},
                {"file": "b1.mp4", "person_id": "P02", "source": "real", "light": "ham"},
                {"file": "s1.png", "person_id": "SYN-1", "source": "synth", "light": "ham"},
                {"file": "s2.png", "person_id": "SYN-2", "source": "synth", "light": "ham"},
            ],
            "nguoi": {
                "P01": {"person_id": "P01", "phu_kien": "kinh", "nguon": "real"},
                "P02": {"person_id": "P02", "phu_kien": "kinh", "nguon": "real"},
                "SYN-1": {"person_id": "SYN-1", "phu_kien": "kinh", "nguon": "synth"},
                "SYN-2": {"person_id": "SYN-2", "phu_kien": "kinh", "nguon": "synth"},
            },
            "chia_tap": {
                "a1.mp4": "train",
                "a2.mp4": "test",  # P01 rò rỉ train & test
                "b1.mp4": "train",
                "s1.png": "test",  # synthetic nằm ở test
                "s2.png": "train",  # synthetic ở train là hợp lệ
            },
            "muc_tieu": {
                "muc_tieu_moi_o": 2,
                "hang": ["kinh"],
                "cot": ["ngay", "ham"],
            },
        }
        flags = self._run_todo2(L)
        got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in flags}
        # Ô kinh|ham chỉ có 1 clip thật (s1, s2 là synth không được tính vào ma trận clip thật)
        self.assertEqual(
            got,
            {
                ("s1.png", "split", "synth_trong_test"),
                ("P01", "split", "ro_ri_nguoi"),
                ("ma_tran", "kinh|ham", "o_thieu"),
            },
        )

    def test_bien_kiem_cheo_train_val_va_source_khong_xac_dinh(self):
        """Kiểm thử hai ca biên từ kiểm chéo của Lê Tuấn Khôi (kiem_cheo_hoso_Khoi.md)."""
        L = {
            "manifest": [
                {"file": "tv1.mp4", "person_id": "P10", "source": "real", "light": "ngay"},
                {"file": "tv2.mp4", "person_id": "P10", "source": "real", "light": "ngay"},
                {"file": "u1.mp4", "person_id": "P11", "source": "", "light": "ngay"},
                {"file": "u2.mp4", "person_id": "P12", "source": "unknown", "light": "ngay"},
                {"file": "s_test.png", "person_id": "SYN-9", "source": "synth", "light": "ngay"},
            ],
            "nguoi": {
                "P10": {"person_id": "P10", "phu_kien": "khong", "nguon": "real"},
                "P11": {"person_id": "P11", "phu_kien": "khong", "nguon": "real"},
                "P12": {"person_id": "P12", "phu_kien": "khong", "nguon": "real"},
                "SYN-9": {"person_id": "SYN-9", "phu_kien": "khong", "nguon": "synth"},
            },
            "chia_tap": {
                "tv1.mp4": "train",
                "tv2.mp4": "val",     # cùng người ở train và val -> vẫn rò rỉ (person-disjoint)
                "u1.mp4": "test",     # source trống -> KHÔNG được gán nhầm synth_trong_test
                "u2.mp4": "test",     # source lạ -> KHÔNG được gán nhầm synth_trong_test
                "s_test.png": "test", # source=synth -> bắt synth_trong_test
            },
            "muc_tieu": {"muc_tieu_moi_o": 2, "hang": ["khong"], "cot": ["ngay"]},
        }
        flags = self._run_todo2(L)
        got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in flags}
        self.assertEqual(
            got,
            {
                ("P10", "split", "ro_ri_nguoi"),
                ("s_test.png", "split", "synth_trong_test"),
            },
        )


class DanhTinhNangCaoTest(unittest.TestCase):
    """Kiểm thử 5 ca sai cố ý và 5 ca đúng hợp lệ cho quy tắc Danh tính nâng cao."""

    def _run_danh_tinh(self, rows):
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_danh_tinh_nang_cao({"manifest": rows})
            return list(qc.FLAGS)

    def test_5_ca_sai_danh_tinh(self):
        rows = [
            {"file": "Nguyen_Van_An_dms01.mp4", "ghi_chu": ""},
            {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
            {"file": "cab_001.mp4", "ghi_chu": "GPS 21.0285,105.8542 bãi thử"},
            {"file": "cab_002.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
            {"file": "cab_003.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
        ]
        flags = self._run_danh_tinh(rows)
        self.assertEqual(len(flags), 5)
        self.assertEqual(
            [(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in flags],
            [
                ("Nguyen_Van_An_dms01.mp4", "file", "danh_tinh_ten"),
                ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
                ("cab_001.mp4", "ghi_chu", "danh_tinh_gps"),
                ("cab_002.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
                ("cab_003.mp4", "ghi_chu", "danh_tinh_bien_so"),
            ],
        )

    def test_5_ca_dung_khong_lo_danh_tinh(self):
        rows = [
            {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
            {"file": "cab_2020.mp4", "ghi_chu": "GPS tắt"},
            {"file": "cab_2021.mp4", "ghi_chu": "phiếu gửi sau"},
            {"file": "syn_0001.png", "ghi_chu": "ho_tro_do_sang v1.2, 2.3"},
            {"file": "P014_dms02.mp4", "ghi_chu": "xe thử nghiệm số 02"},
        ]
        flags = self._run_danh_tinh(rows)
        self.assertEqual(flags, [])


class CabL01HosoRegressionTest(unittest.TestCase):
    def test_cab_l01_hoso_perfect_precision_and_recall(self):
        L = qc.nap_lo(str(ROOT / "luyen" / "CAB-L01"))
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(L)
            qc.todo2_hoso_chia_tap_ma_tran(L)
            qc.tuychon_danh_tinh_nang_cao(L)
            hoso_flags = list(qc.FLAGS)

        truth = [
            r for r in grade.doc_bang(ROOT / "luyen" / "dap_an_CAB-L01.csv", grade.COT_DAP_AN)
            if r["phan"] == "hoso"
        ]
        loi, bay, bat, tong_loi, dung, nham, nham_bay, nham_khac, trung = grade.cham(hoso_flags, truth)
        self.assertEqual(dung[grade.BAT_BUOC], tong_loi[grade.BAT_BUOC])
        self.assertEqual(nham[grade.BAT_BUOC], 0)
        self.assertEqual(nham[grade.DIEM_CONG], 0)
        self.assertEqual(dict(nham_bay), {})
        self.assertEqual(sum(nham_khac.values()), 0)


if __name__ == "__main__":
    unittest.main()
