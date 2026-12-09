"""qc_hoso.py — Module QC Hồ sơ (Role A · Thành viên A).

Phụ trách:
  - TODO-1: todo1_hoso_phieu (thieu_phieu, phieu_khong_ton_tai, phieu_sai_nguoi, phieu_khong_hop_le)
  - TODO-2: todo2_hoso_chia_tap_ma_tran (synth_trong_test, ro_ri_nguoi, o_thieu)
  - (+):    tuychon_danh_tinh_nang_cao (danh_tinh_ten_nang_cao, danh_tinh_gps_nang_cao, danh_tinh_bien_so)

Lưu ý:
  - Khi xong TODO-1, nhớ bỏ `hoso_thieu_phieu_co_ban` khỏi danh sách chạy trong `src/kiem_cabin.py` (`main()`).
  - Xem bảng mã chuẩn tại `docs/ma-quy-tac.md`.
"""
import re
from collections import Counter, defaultdict


def todo1_hoso_phieu(L, flag):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - Chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - Phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    - Mã quy tắc: thieu_phieu, phieu_khong_ton_tai, phieu_sai_nguoi, phieu_khong_hop_le.
    - Gợi ý: báo theo từng file của manifest, doi_tuong = tên file, vi_tri = 'consent_id'.
    """
    pass


def todo2_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv:
       - synthetic không được nằm ở test -> synth_trong_test
       - một person_id không được có clip ở cả train và test -> ro_ri_nguoi (doi_tuong = person_id)
    b) Ma trận phủ:
       - Đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv qua person_id.
       - Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", f"{phu_kien}|{light}", "o_thieu", ...).
    """
    pass


def tuychon_danh_tinh_nang_cao(L, flag):
    """(+) Điểm cộng — Danh tính nâng cao:
    - Bắt 'tran.thi.binh_...' (họ phổ biến, chữ thường) -> danh_tinh_ten_nang_cao
    - Toạ độ không có chữ GPS -> danh_tinh_gps_nang_cao
    - Biển số kiểu 30A-512.34 -> danh_tinh_bien_so
    - Đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.
    """
    pass
