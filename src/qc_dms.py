"""qc_dms.py — Module QC DMS (Role B · Thành viên B · ưu tiên làm trên lớp 60 phút).

Phụ trách:
  - TODO-3: todo3_dms_su_kien_vs_frame (su_kien_vs_frame, frame_thieu_su_kien, gia_tri_khong_hop_le, chong_lan)
  - TODO-4: todo4_dms_ear (ear_vs_nhan)
  - (+):    tuychon_dms_mar_kich_ban (mar_vs_nhan, lech_kich_ban)

Xem bảng mã chuẩn tại `docs/ma-quy-tac.md` và hằng số trong `src/cabin_chuan.py`.
"""
import statistics
from collections import defaultdict

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs


def todo3_dms_su_kien_vs_frame(L, flag):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) Trong một sự kiện eyes_closed không được có frame eye=open;
       sự kiện yawn/phone phải có ít nhất một nửa số frame mouth=yawn / gaze=phone -> su_kien_vs_frame.
    b) Đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> frame_thieu_su_kien.
    c) Nhãn frame ngoài GIA_TRI -> gia_tri_khong_hop_le.
    d) Hai sự kiện cùng loại chồng nhau -> chong_lan.
    """
    pass


def todo4_dms_ear(L, flag, diem_dung_duoc):
    """TODO-4 (DMS x Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP:
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai").
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng) -> ear_vs_nhan.
    """
    pass


def tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc):
    """(+) Điểm cộng — MAR và số sự kiện theo kịch bản:
    - MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn -> mar_vs_nhan.
    - Số sự kiện theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán
      -> lech_kich_ban (cờ cấp clip, vi_tri trống "").
    """
    pass
