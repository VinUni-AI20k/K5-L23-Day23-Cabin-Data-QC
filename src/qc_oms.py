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
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def _is_visible(pt):
    """Điểm pose đang nhìn thấy (có tọa độ, không occluded, không outside)."""
    return bool(pt) and pt.get("x", "") != "" and pt.get("occluded") == "0" and pt.get("outside") == "0"


def _has_xy(pt):
    """Điểm pose có tọa độ trong ảnh (không outside)."""
    return bool(pt) and pt.get("x", "") != "" and pt.get("outside") == "0"


def _tam_trong_box(bbox_con, bbox_cha):
    """Kiểm tra tâm của bbox_con [x, y, w, h] có nằm trong bbox_cha [x, y, w, h] không."""
    cx = bbox_con[0] + bbox_con[2] / 2
    cy = bbox_con[1] + bbox_con[3] / 2
    x, y, w, h = bbox_cha
    return x <= cx <= x + w and y <= cy <= y + h


def _ve_mask(ann, w, h):
    """Rasterize tất cả polygon trong segmentation của annotation thành mảng bool (h, w)."""
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    for poly in ann.get("segmentation") or []:
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
            dr.polygon(pts, fill=1)
    return np.array(im, dtype=bool)


def todo6_bai2_mat_na(L, flag):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat):
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal -> thieu_mat_na
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mat_na_phu_tay
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn -> mat_na_trung
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (int(im["width"]), int(im["height"])) for im in L["coco"]["images"]}

    for img_id, anns in L["anh"].items():
        w, h = kich_thuoc.get(img_id, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        seatbelts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in seatbelts if b.get("attributes", {}).get("part") == "diagonal"]
        ghe_co_diag = {b.get("attributes", {}).get("seat") for b in diags if b.get("attributes", {}).get("seat")}

        # 1) Thiếu mặt nạ dây chéo
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened":
                continue
            pts = L["pose"].get(p["id"], {})
            # Nếu cả 2 vai đều bị che/ngoài ảnh thì thuộc lỗi belt_khong_can_cu (không cờ nhầm thieu_mat_na)
            if pts and not _is_visible(pts.get(6)) and not _is_visible(pts.get(7)):
                continue
            seat = at.get("seat")
            co_theo_ghe = bool(seat) and seat in ghe_co_diag
            co_theo_box = any(_tam_trong_box(b["bbox"], p["bbox"]) for b in diags)
            if not co_theo_ghe and not co_theo_box:
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"person ghế {seat or '?'} belt=fastened nhưng thiếu mặt nạ diagonal")

        # Vẽ mask nhị phân cho từng mặt nạ seatbelt trong ảnh
        masks = [(b, _ve_mask(b, w, h)) for b in seatbelts]

        # 2) Mặt nạ dây chéo phủ lên cổ tay Visible (pose 10, 11)
        for b, m in masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pts = L["pose"].get(p["id"], {})
                bi_phu = []
                for k in (10, 11):
                    pt = pts.get(k)
                    if not _is_visible(pt):
                        continue
                    ix, iy = int(round(float(pt["x"]))), int(round(float(pt["y"])))
                    if 0 <= ix < w and 0 <= iy < h and m[iy, ix]:
                        bi_phu.append(str(k))
                if bi_phu:
                    flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"cổ tay pose {','.join(bi_phu)} Visible nằm trong mặt nạ dây chéo #{b['id']}")

        # 3) Hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(masks)):
            b1, m1 = masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(masks)):
                b2, m2 = masks[j]
                a2 = int(m2.sum())
                mn = min(a1, a2)
                if mn == 0:
                    continue
                inter = int(np.logical_and(m1, m2).sum())
                ratio = inter / mn
                if ratio > 0.30:
                    flag("oms", img_id, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ #{b1['id']} & #{b2['id']} trùng {ratio:.1%} diện tích mặt nạ nhỏ hơn")


def todo7_bai4_pose(L, flag):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ):
    - person không có skeleton nào -> thieu_pose
    - điểm vừa occluded=1 vừa outside=1 -> pose_occ_out
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5) -> pose_thieu_scope
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12) -> pose_dao_lr. KHÔNG kiểm cổ tay.
    """
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pts = L["pose"].get(pid, {})

            # 1) Thiếu hoàn toàn skeleton pose
            if not pts:
                flag("oms", img_id, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     f"person #{pid} không có skeleton trong pose_points.csv")
                continue

            # 2) Điểm vừa occluded=1 vừa outside=1
            occ_out = [
                pt_id for pt_id, r in sorted(pts.items())
                if r.get("occluded") == "1" and r.get("outside") == "1"
            ]
            if occ_out:
                flag("oms", img_id, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm vừa occluded vừa outside: {occ_out}")

            # 3) Dưới 6 điểm Visible (khi còn mốc đầu 1–5) nhưng thiếu UNCERTAIN_SCOPE
            so_vis = sum(1 for r in pts.values() if _is_visible(r))
            co_moc_dau = any(_has_xy(pts.get(k)) for k in MOC_DAU)
            scopes = {(r.get("scope") or "").strip() for r in pts.values() if (r.get("scope") or "").strip()}
            if so_vis < NGUONG_POSE_VISIBLE and co_moc_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img_id, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {so_vis}/17 điểm Visible nhưng thiếu UNCERTAIN_SCOPE")

            # 4) Đảo trái/phải theo ảnh (chỉ kiểm vai 7/6 và hông 13/12; KHÔNG kiểm cổ tay)
            bi_dao = []
            for l_id, r_id, ten_cap in ((7, 6, "vai"), (13, 12, "hông")):
                pl, pr = pts.get(l_id), pts.get(r_id)
                if _has_xy(pl) and _has_xy(pr) and float(pl["x"]) > float(pr["x"]):
                    bi_dao.append(f"{ten_cap} x({l_id})>x({r_id})")
            if bi_dao:
                flag("oms", img_id, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh: " + ", ".join(bi_dao))


def tuychon_oms_nang_cao(L, flag):
    """(+) Điểm cộng — OMS nâng cao:
    - seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json) -> seat_theo_hong
    - belt=fastened mà hai vai không Visible -> belt_khong_can_cu
    - person nằm trong box child_seat nhưng khác seat -> ghe_tre_lech
    - child_seat không có trẻ -> ghe_tre_khong_tre (mức thấp, phải mở ảnh).
    """
    ten = L["ten_lop"]
    vung_ghe = L["vung_ghe"]

    for img_id, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        child_seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        for p in persons:
            pid = p["id"]
            at = p.get("attributes", {})
            seat = at.get("seat")
            pts = L["pose"].get(pid, {})

            # 1) seat theo trung điểm hông (pose 12–13) đối chiếu so_do_ghe.json
            p12, p13 = pts.get(12), pts.get(13)
            if _has_xy(p12) and _has_xy(p13):
                mx = (float(p12["x"]) + float(p13["x"])) / 2
                my = (float(p12["y"]) + float(p13["y"])) / 2
                ghe_hong = None
                for ten_ghe, (x1, y1, x2, y2) in vung_ghe.items():
                    if x1 <= mx <= x2 and y1 <= my <= y2:
                        ghe_hong = ten_ghe
                        break
                if ghe_hong and seat and seat != ghe_hong:
                    flag("oms", img_id, f"ann={pid}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"trung điểm hông ({mx:.0f},{my:.0f}) ở {ghe_hong}, khác nhãn seat={seat}")

            # 2) belt=fastened mà cả hai vai (6, 7) không Visible
            if at.get("belt") == "fastened" and pts:
                if not _is_visible(pts.get(6)) and not _is_visible(pts.get(7)):
                    flag("oms", img_id, f"ann={pid}", "belt_khong_can_cu", "tb", "Bài 1",
                         "belt=fastened nhưng cả hai vai (pose 6, 7) không Visible")

        # 3) person nằm trong box child_seat nhưng khác seat
        for cs in child_seats:
            cs_seat = cs.get("attributes", {}).get("seat")
            for p in persons:
                p_seat = p.get("attributes", {}).get("seat")
                if _tam_trong_box(p["bbox"], cs["bbox"]) and cs_seat and p_seat and p_seat != cs_seat:
                    flag("oms", img_id, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person #{p['id']} (seat={p_seat}) nằm trong child_seat #{cs['id']} (seat={cs_seat})")

        # 4) child_seat không có trẻ (mức thấp — cần mở ảnh xác nhận)
        for cs in child_seats:
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre = any(
                p.get("attributes", {}).get("age") == "child"
                and (
                    (cs_seat and p.get("attributes", {}).get("seat") == cs_seat)
                    or _tam_trong_box(p["bbox"], cs["bbox"])
                )
                for p in persons
            )
            if not co_tre:
                flag("oms", img_id, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs['id']} ({cs_seat or '?'}) không có nhãn person child — cần mở ảnh kiểm tra")