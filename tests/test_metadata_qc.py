"""Đối chứng TODO-1/2: dữ liệu tự tạo, không phụ thuộc đáp án CAB-B01."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


class MetadataTest(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()
        self.row = dict(file="a.mp4", person_id="P1", source="real", consent_id="C1", light="ngay")
        self.form = dict(person_id="P1", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc",
                         **{k: "1" for k in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")})
        self.data = dict(manifest=[self.row], phieu={"C1": self.form}, chia_tap={"a.mp4": "train"},
                         nguoi={"P1": {"phu_kien": "kinh"}},
                         muc_tieu={"hang": ["kinh"], "cot": ["ngay"], "muc_tieu_moi_o": 1})

    def test_five_invalid_consent_cases(self):
        cases = [("missing", "thieu_phieu"), ("unknown", "phieu_khong_ton_tai"),
                 ("person", "phieu_sai_nguoi"), ("withdrawn", "phieu_khong_hop_le"),
                 ("tick", "phieu_khong_hop_le")]
        for case, rule in cases:
            with self.subTest(case=case):
                data = copy.deepcopy(self.data)
                if case == "missing": data["manifest"][0]["consent_id"] = ""
                if case == "unknown": data["phieu"].clear()
                if case == "person": data["phieu"]["C1"]["person_id"] = "P2"
                if case == "withdrawn": data["phieu"]["C1"]["trang_thai"] = "da_rut"
                if case == "tick": data["phieu"]["C1"]["lien_he"] = "0"
                qc.FLAGS.clear()
                qc.todo1_hoso_phieu(data)
                self.assertEqual([r["quy_tac"] for r in qc.FLAGS], [rule])

    def test_five_valid_consent_cases(self):
        for case in ("real", "synthetic_missing", "synthetic_unknown", "synthetic_withdrawn", "real_other_id"):
            with self.subTest(case=case):
                data = copy.deepcopy(self.data)
                row = data["manifest"][0]
                if case.startswith("synthetic"):
                    row["source"] = "synthetic"
                    if case.endswith("missing"): row["consent_id"] = ""
                    if case.endswith("unknown"): data["phieu"].clear()
                    if case.endswith("withdrawn"): data["phieu"]["C1"]["trang_thai"] = "da_rut"
                if case == "real_other_id":
                    row["consent_id"] = "C2"
                    data["phieu"]["C2"] = data["phieu"].pop("C1")
                qc.FLAGS.clear()
                qc.todo1_hoso_phieu(data)
                self.assertEqual(qc.FLAGS, [])

    def test_every_tick_and_voluntary_actor(self):
        for column in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi", "nguoi_tick"):
            data = copy.deepcopy(self.data)
            data["phieu"]["C1"][column] = ""
            qc.FLAGS.clear()
            qc.todo1_hoso_phieu(data)
            self.assertEqual([r["quy_tac"] for r in qc.FLAGS], ["phieu_khong_hop_le"])

    def test_split_leak_once_per_person_and_synthetic_excluded_from_coverage(self):
        self.data["manifest"] += [{**self.row, "file": "b.mp4", "source": "synthetic"},
                                  {**self.row, "file": "c.mp4"}]
        self.data["chia_tap"].update({"b.mp4": "test", "c.mp4": "test"})
        self.data["muc_tieu"]["muc_tieu_moi_o"] = 3
        qc.todo2_hoso_chia_tap_ma_tran(self.data)
        self.assertEqual([r["quy_tac"] for r in qc.FLAGS], ["synth_trong_test", "ro_ri_nguoi", "o_thieu"])
        self.assertEqual(qc.FLAGS[1]["doi_tuong"], "P1")
        self.assertEqual(qc.FLAGS[2]["vi_tri"], "kinh|ngay")
        self.assertIn("2 clip real", qc.FLAGS[2]["chi_tiet"])

    def test_coverage_at_target_and_train_validation_allowed(self):
        self.data["manifest"].append({**self.row, "file": "b.mp4"})
        self.data["chia_tap"]["b.mp4"] = "val"
        self.data["muc_tieu"]["muc_tieu_moi_o"] = 2
        qc.todo2_hoso_chia_tap_ma_tran(self.data)
        self.assertEqual(qc.FLAGS, [])

    def test_source_synth_used_in_released_batch(self):
        self.row.update(source="synth", consent_id="")
        self.data["chia_tap"]["a.mp4"] = "test"
        qc.todo1_hoso_phieu(self.data)
        self.assertEqual(qc.FLAGS, [])
        qc.todo2_hoso_chia_tap_ma_tran(self.data)
        self.assertEqual([r["quy_tac"] for r in qc.FLAGS], ["synth_trong_test", "o_thieu"])


if __name__ == "__main__":
    unittest.main()
