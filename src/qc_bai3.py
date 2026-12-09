"""qc_bai3.py — Module QC Bài 3 Facial Landmark 50 (Role C · Thành viên C).

Phụ trách:
  - TODO-5: todo5_bai3_cau_truc (trung_point_id, thieu_skeleton, occ_va_out, dao_trai_phai)
  - (+):    tuychon_bai3_vi_tri (diem_ngoai_hop, nhay_diem, thu_tu_doc)

Lưu ý:
  - Trái/phải tính THEO ẢNH (mattrai 14–21 nằm bên trái ảnh < matphai 22–29).
  - Gộp các frame liền nhau bằng `gop_frame()` để báo theo đoạn "start-end".
  - Xem bảng mã chuẩn tại `docs/ma-quy-tac.md`.
"""
from collections import Counter, defaultdict

from cabin_chuan import SKELETON


def todo5_bai3_cau_truc(L, flag, gop_frame):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group -> trung_point_id
    - Skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào) -> thieu_skeleton
    - Điểm vừa occluded=1 vừa outside=1 -> occ_va_out
    - Trái/phải THEO ẢNH: trung bình x của mattrai (14–21) < matphai (22–29);
      longmaytrai (0–4) < longmayphai (5–9) -> dao_trai_phai.
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    pass


def tuychon_bai3_vi_tri(L, flag, gop_frame):
    """(+) Điểm cộng — Vị trí Bài 3:
    - Điểm ngoài hộp mặt -> diem_ngoai_hop
    - Skeleton nhảy > 10% bề rộng mặt giữa hai frame -> nhay_diem
    - Thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ) -> thu_tu_doc.
    """
    pass
