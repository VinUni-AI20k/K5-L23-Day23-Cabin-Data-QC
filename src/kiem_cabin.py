"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
O_TICK_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        if r.get("source", "").strip() != "real":
            continue
        ten_file = r["file"]
        pid = r.get("person_id", "").strip()
        cid = r.get("consent_id", "").strip()
        if not cid:
            flag("hoso", ten_file, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật ({pid}) thiếu consent_id")
            continue
        phieu = L["phieu"].get(cid)
        if phieu is None:
            flag("hoso", ten_file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id {cid} không có trong phieu_dong_y.csv")
            continue
        if phieu.get("person_id", "").strip() != pid:
            flag("hoso", ten_file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {phieu.get('person_id')} nhưng clip của {pid}")
            continue
        ly_do = []
        if phieu.get("trang_thai", "").strip() != "hieu_luc":
            ly_do.append(f"trang_thai={phieu.get('trang_thai')}")
        thieu_o = [k for k in O_TICK_PHIEU if phieu.get(k, "").strip() != "1"]
        if thieu_o:
            ly_do.append("thiếu ô tick: " + ",".join(thieu_o))
        if phieu.get("nguoi_tick", "").strip() != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={phieu.get('nguoi_tick')}")
        if ly_do:
            flag("hoso", ten_file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({pid}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_cua_nguoi = defaultdict(set)
    dem_ma_tran = Counter()
    for r in L["manifest"]:
        ten_file = r["file"]
        pid = r.get("person_id", "").strip()
        source = r.get("source", "").strip()
        split = L["chia_tap"].get(ten_file, "").strip()
        if split:
            if source == "synth" and split == "test":
                flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                     f"dữ liệu synthetic ({pid}) nằm trong tập test")
            if pid:
                tap_cua_nguoi[pid].add(split)
        if source == "real":
            nguoi = L["nguoi"].get(pid)
            if nguoi:
                dem_ma_tran[(nguoi.get("phu_kien", "").strip(), r.get("light", "").strip())] += 1

    # Theo docs/ma-quy-tac.md ("một người nhiều tập") và nguyên tắc person-disjoint,
    # một person_id không được xuất hiện ở quá 1 tập (train/val/test).
    for pid in sorted(tap_cua_nguoi):
        splits = tap_cua_nguoi[pid]
        if len(splits) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở nhiều tập: {', '.join(sorted(splits))}")

    mt = L["muc_tieu"]
    muc_tieu_o = int(mt["muc_tieu_moi_o"])
    for hang in mt["hang"]:
        for cot in mt["cot"]:
            so_clip = dem_ma_tran[(hang, cot)]
            if so_clip < muc_tieu_o:
                flag("hoso", "ma_tran", f"{hang}|{cot}", "o_thieu", "tb", "Ô 1",
                     f"ô {hang} × {cot}: {so_clip}/{muc_tieu_o} clip thật (thiếu {muc_tieu_o - so_clip})")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    nhan_su_kien = {
        "eyes_closed": ("eye", "closed", 16),
        "yawn": ("mouth", "yawn", 30),
        "phone": ("gaze", "phone", 30),
    }
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        frames = {int(r["frame"]): r for r in L["frames"].get(clip, [])}
        events = L["events"].get(clip, [])
        hop_le = defaultdict(list)
        khoang_phu = defaultdict(list)
        for e in events:
            start, end, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in nhan_su_kien:
                continue
            # Sự kiện đảo start/end đã được dms_bang_su_kien báo end_nho_hon_start;
            # vẫn chuẩn hoá khoảng để không báo nhầm frame_thieu_su_kien.
            khoang_phu[ten].append((min(start, end), max(start, end)))
            if start <= end:
                hop_le[ten].append((start, end, e))

        for cot, gia_tri in GIA_TRI.items():
            sai = [n for n, r in frames.items() if r[cot] not in gia_tri]
            for start, end in gop_frame(sai):
                flag("dms", clip, f"{start}-{end}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot}: giá trị ngoài tập cho phép")

        for ten, (cot, gia_tri, toi_thieu) in nhan_su_kien.items():
            ds = sorted(hop_le[ten], key=lambda x: (x[0], x[1]))
            bi_chong = set()
            for i, (start, end, e) in enumerate(ds):
                for j, (start2, end2, e2) in enumerate(ds[i + 1:], start=i + 1):
                    if start2 > end:
                        break
                    flag("dms", clip, f"{start2}-{min(end, end2)}", "chong_lan", "cao", "DMS",
                         f"{ten}: dòng {e['row']} và {e2['row']} chồng lấn")
                    if end - start + 1 >= toi_thieu:
                        bi_chong.add(j)

            for i, (start, end, e) in enumerate(ds):
                # Bỏ qua sự kiện quá ngắn (đã báo su_kien_qua_ngan) và sự kiện chồng lấn trùng lặp
                # (đã báo chong_lan) để tránh phát cờ nhầm su_kien_vs_frame.
                if end - start + 1 < toi_thieu or i in bi_chong:
                    continue
                trong_doan = [frames[n] for n in sorted(frames) if start <= n <= end]
                if ten == "eyes_closed":
                    mo = [int(r["frame"]) for r in trong_doan if r["eye"] == "open"]
                    for a, b in gop_frame(mo):
                        flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                             f"dòng {e['row']}: {ten} chứa frame eye=open")
                elif len(trong_doan) == end - start + 1:
                    so_khop = sum(r[cot] == gia_tri for r in trong_doan)
                    if so_khop * 2 < len(trong_doan):
                        flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "cao", "DMS",
                             f"dòng {e['row']}: {ten}, {cot}={gia_tri} chỉ {so_khop}/{len(trong_doan)} frame")

            # Số frame thực phải liên tiếp; không nối hai frame qua một frame thiếu.
            so_frame = sorted(n for n, r in frames.items() if r[cot] == gia_tri)
            for start, end in gop_frame(so_frame):
                dai = end - start + 1
                if dai < toi_thieu:
                    continue
                phu = any(max(0, min(end, e_end) - max(start, e_start) + 1) * 2 >= dai
                          for e_start, e_end in khoang_phu[ten])
                if not phu:
                    flag("dms", clip, f"{start}-{end}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gia_tri}: {dai} frame, không có {ten} phủ ít nhất một nửa")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    pass

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    pass

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    kich_thuoc = {anh["id"]: (anh["width"], anh["height"]) for anh in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        nguoi = []
        mat_na = []
        day_cheo_theo_ghe = defaultdict(list)
        width, height = kich_thuoc[img]
        for ann in anns:
            lop = L["ten_lop"][ann["category_id"]]
            at = ann.get("attributes", {})
            if lop == "person":
                nguoi.append(ann)
            if lop != "seatbelt":
                continue

            # Một annotation có thể gồm nhiều polygon rời; lấy hợp các pixel.
            raster = Image.new("1", (width, height))
            draw = ImageDraw.Draw(raster)
            for polygon in ann.get("segmentation", []):
                if len(polygon) >= 6 and len(polygon) % 2 == 0:
                    draw.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
            pixels = np.asarray(raster)
            dien_tich = np.count_nonzero(pixels)
            if not dien_tich:
                continue
            mat_na.append((ann["id"], pixels, dien_tich))
            if at.get("part") == "diagonal" and at.get("seat"):
                day_cheo_theo_ghe[at["seat"]].append((ann["id"], pixels))

        for ann in nguoi:
            at = ann.get("attributes", {})
            ghe = at.get("seat")
            if not ghe:
                continue
            day_cheo = day_cheo_theo_ghe.get(ghe, [])
            pid = ann["id"]
            if at.get("belt") == "fastened" and not day_cheo:
                flag("oms", img, f"ann={pid}", "thieu_mat_na", "cao", "Bài 2",
                     f"{ghe}: belt=fastened nhưng không có mặt nạ diagonal")

            pose = L["pose"].get(pid, {})
            co_tay = []
            for diem in (10, 11):
                p = pose.get(diem)
                if not p or p["occluded"] != "0" or p["outside"] != "0" or not p["x"] or not p["y"]:
                    continue
                x, y = float(p["x"]), float(p["y"])
                if 0 <= x < width and 0 <= y < height:
                    co_tay.append((diem, int(x), int(y)))
            for mid, pixels in day_cheo:
                diem_bi_phu = [str(diem) for diem, x, y in co_tay if pixels[y, x]]
                if diem_bi_phu:
                    flag("oms", img, f"ann={mid};{pid}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"{ghe}: mặt nạ diagonal phủ cổ tay Visible {', '.join(diem_bi_phu)}")

        for (id_a, pixels_a, area_a), (id_b, pixels_b, area_b) in combinations(mat_na, 2):
            ty_le = np.count_nonzero(pixels_a & pixels_b) / min(area_a, area_b)
            if ty_le > 0.30:
                flag("oms", img, f"ann={id_a};{id_b}", "mat_na_trung", "cao", "Bài 2",
                     f"Chồng {ty_le:.1%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    pass

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
_HO_VN = ("nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
          "dinh|truong|cao|mai|trinh|dao|ta|luong|lam|ha|chu|kieu|phung|ton|doan")
_DEM_VN = ("van|thi|minh|duc|quoc|hoang|gia|ngoc|thanh|thu|anh|tuan|hai|huy|kim|bao|"
           "phuong|thao|khanh|xuan|tien|trung|hong|my|nhu|quang|manh|viet|truong|dinh|cong|thuy")
_RE_TEN_CO_BAN = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+_[A-Z][a-z]+")
_RE_TEN_NANG_CAO = re.compile(
    rf"(?<![A-Za-z])(?:{_HO_VN})(?:\.[a-z]{{2,}}(?:\.[a-z]{{2,}})*|[._-](?:{_DEM_VN})[._-][a-z]{{2,}})(?![a-z])"
)
_RE_TOA_DO = re.compile(r"(?<![\d.])(-?\d{1,2}\.\d{3,})\s*,\s*(-?\d{1,3}\.\d{3,})(?![\d.])")
_RE_BIEN_SO = re.compile(r"(?<![A-Za-z0-9])\d{2}[A-Z]\d?-\d{3,5}(?:\.\d{2})?(?![A-Za-z0-9])")

def _co_toa_do_hop_le(text):
    for m in _RE_TOA_DO.finditer(text):
        lat, lon = float(m.group(1)), float(m.group(2))
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            return m.group(0)
    return None

def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    for r in L["manifest"]:
        ten_file = r["file"]
        for cot in ("file", "ghi_chu"):
            raw = r.get(cot, "")
            if not raw:
                continue
            val = os.path.splitext(raw)[0] if cot == "file" else raw
            m_ten = _RE_TEN_CO_BAN.search(val)
            if m_ten:
                flag("hoso", ten_file, cot, "danh_tinh_ten", "cao", "Ô 2",
                     f"nghi tên thật trong {cot}: {m_ten.group(0)}")
            else:
                m_ten_nc = _RE_TEN_NANG_CAO.search(val)
                if m_ten_nc:
                    flag("hoso", ten_file, cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                         f"nghi tên thật (chữ thường) trong {cot}: {m_ten_nc.group(0)}")
            toa_do = _co_toa_do_hop_le(val)
            if toa_do:
                qt = "danh_tinh_gps" if "gps" in val.lower() else "danh_tinh_gps_nang_cao"
                flag("hoso", ten_file, cot, qt, "cao", "Ô 2",
                     f"toạ độ vị trí trong {cot}: {toa_do}")
            m_bs = _RE_BIEN_SO.search(val)
            if m_bs:
                flag("hoso", ten_file, cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"nghi biển số xe trong {cot}: {m_bs.group(0)}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
