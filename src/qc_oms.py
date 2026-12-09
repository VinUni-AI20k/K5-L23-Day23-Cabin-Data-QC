"""qc_oms.py — Module QC OMS Bài 2 & Bài 4 (Role D · Thành viên D).

Phụ trách:
  - TODO-6: todo6_bai2_mat_na (thieu_mat_na, mat_na_phu_tay, mat_na_trung)
  - TODO-7: todo7_bai4_pose (thieu_pose, pose_occ_out, pose_thieu_scope, pose_dao_lr)
  - (+):    tuychon_oms_nang_cao (belt_khong_can_cu, ghe_tre_lech, ghe_tre_khong_tre, seat_theo_hong)

Lưu ý:
  - Camera trần thấy cả 5 ghế; S1 và S3 nằm bên phải ảnh -> luôn lấy vùng ghế từ L["vung_ghe"] (so_do_ghe.json).
  - Bài 4 pose: L = trái ảnh = số lẻ; x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay (khoanh tay là hợp lệ).
  - Xem bảng mã chuẩn tại `docs/ma-quy-tac.md`.
"""
from collections import defaultdict

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def todo6_bai2_mat_na(L, flag):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat):
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal -> thieu_mat_na
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mat_na_phu_tay
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn -> mat_na_trung
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    pass


def todo7_bai4_pose(L, flag):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ):
    - person không có skeleton nào -> thieu_pose
    - điểm vừa occluded=1 vừa outside=1 -> pose_occ_out
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5) -> pose_thieu_scope
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12) -> pose_dao_lr. KHÔNG kiểm cổ tay.
    """
    pass


def tuychon_oms_nang_cao(L, flag):
    """(+) Điểm cộng — OMS nâng cao:
    - seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json) -> seat_theo_hong
    - belt=fastened mà hai vai không Visible -> belt_khong_can_cu
    - person nằm trong box child_seat nhưng khác seat -> ghe_tre_lech
    - child_seat không có trẻ -> ghe_tre_khong_tre (mức thấp, phải mở ảnh).
    """
    pass
