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
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue
        f, cid, pid = r["file"], r.get("consent_id", ""), r.get("person_id", "")
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")
            continue
        phieu = L["phieu"].get(cid)
        if not phieu:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"phiếu {cid} không tồn tại")
            continue
        if phieu.get("person_id") != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {phieu.get('person_id')}, manifest ghi {pid}")
            continue
        ly_do = []
        thieu_muc = [k for k in o_tick if phieu.get(k) != "1"]
        if thieu_muc:
            ly_do.append("thiếu tick " + ",".join(thieu_muc))
        if phieu.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={phieu.get('nguoi_tick')}")
        if phieu.get("trang_thai") == "da_rut":
            ly_do.append("trang_thai=da_rut")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi = defaultdict(set)
    dem = Counter()
    for r in L["manifest"]:
        f = r["file"]
        sp = L["chia_tap"].get(f, "")
        src = r.get("source", "")
        if src != "real" and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 1", f"source={src} nằm ở test")
        pid = r.get("person_id", "")
        if src == "real" and pid:
            if sp in ("train", "test"):
                tap_nguoi[pid].add(sp)
            pk = L["nguoi"].get(pid, {}).get("phu_kien", "")
            lg = r.get("light", "")
            if pk and lg:
                dem[(pk, lg)] += 1
    for pid, sps in sorted(tap_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 1", f"{pid} có clip ở cả train và test")
    mt = L["muc_tieu"]
    nguong = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lg in mt["cot"]:
            if dem[(pk, lg)] < nguong:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 3",
                     f"ô {pk}×{lg}: {dem[(pk, lg)]} clip thật < mục tiêu {nguong}")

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
    quy_uoc = (
        ("eyes_closed", "eye", "closed"),
        ("yawn", "mouth", "yawn"),
        ("phone", "gaze", "phone"),
    )
    for clip, rows in L["frames"].items():
        by_f = {int(r["frame"]): r for r in rows}
        evs = []
        for e in L["events"].get(clip, []):
            s, t = int(e["start"]), int(e["end"])
            if t >= s:
                evs.append((e["event"], s, t, e["row"]))

        # a) Sự kiện -> nhãn frame
        for ten, s, t, dong in evs:
            fs = [by_f[f] for f in range(s, t + 1) if f in by_f]
            if not fs:
                continue
            if ten == "eyes_closed":
                n_open = sum(1 for r in fs if r["eye"] == "open")
                if n_open:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {dong}: eyes_closed có {n_open}/{len(fs)} frame eye=open")
            elif ten == "yawn":
                n_ok = sum(1 for r in fs if r["mouth"] == "yawn")
                if 2 * n_ok < len(fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {dong}: yawn chỉ có {n_ok}/{len(fs)} frame mouth=yawn")
            elif ten == "phone":
                n_ok = sum(1 for r in fs if r["gaze"] == "phone")
                if 2 * n_ok < len(fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {dong}: phone chỉ có {n_ok}/{len(fs)} frame gaze=phone")

        # b) Đoạn frame liên tục -> thiếu sự kiện
        for ten, cot, gia_tri in quy_uoc:
            nguong = SO_FRAME_TOI_THIEU[ten]
            ev_cung_loai = [(s, t) for loai, s, t, _ in evs if loai == ten]
            for i0, i1 in runs([r[cot] == gia_tri for r in rows]):
                if i1 - i0 + 1 < nguong:
                    continue
                sf, tf = int(rows[i0]["frame"]), int(rows[i1]["frame"])
                phu = max((max(0, min(tf, et) - max(sf, es) + 1) for es, et in ev_cung_loai), default=0)
                if 2 * phu < (tf - sf + 1):
                    flag("dms", clip, f"{sf}-{tf}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gia_tri} liên tục {i1 - i0 + 1} frame, sự kiện {ten} chỉ phủ {phu}")

        # Nhãn frame ngoài GIA_TRI
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in rows if r[cot] not in hop_le]
            for a, b in gop_frame(sai):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {cot} ngoài {hop_le}")

        # Hai sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        for ten, s, t, dong in evs:
            theo_loai[ten].append((s, t, dong))
        for ten, ds in theo_loai.items():
            ds.sort()
            prev_s, prev_t, prev_d = ds[0]
            for s, t, dong in ds[1:]:
                if s <= prev_t:
                    flag("dms", clip, f"{s}-{min(prev_t, t)}", "chong_lan", "cao", "DMS",
                         f"{ten} chồng lấn: dòng {prev_d} ({prev_s}-{prev_t}) và {dong} ({s}-{t})")
                if t > prev_t:
                    prev_s, prev_t, prev_d = s, t, dong

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        ears_theo_mat = {"mattrai": [], "matphai": []}
        for r in rows:
            diem = diem_dung_duoc(L, clip, int(r["frame"]))
            for mat in ("mattrai", "matphai"):
                ears_theo_mat[mat].append(ear_mat(diem, mat))

        for mat, ears in ears_theo_mat.items():
            open_ears = [e for r, e in zip(rows, ears) if r["eye"] == "open" and e is not None]
            if not open_ears:
                continue
            nguong = 0.45 * statistics.median(open_ears)
            thap = [r["eye"] == "open" and e is not None and e < nguong for r, e in zip(rows, ears)]
            for i0, i1 in runs(thap):
                if i1 - i0 + 1 < 5:
                    continue
                sf, tf = int(rows[i0]["frame"]), int(rows[i1]["frame"])
                flag("dms", clip, f"{sf}-{tf}", "ear_vs_nhan", "cao", "DMS×Bài 3",
                     f"{mat}: EAR < 45% mức mở ({nguong:.3f}), {i1 - i0 + 1} frame")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    pass

def _mask_polygon(segmentation, width, height):
    """Tô các polygon COCO thành mảng bool (height, width)."""
    im = Image.new("L", (width, height), 0)
    dr = ImageDraw.Draw(im)
    for poly in segmentation or ():
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
            dr.polygon(pts, fill=1)
    return np.asarray(im, dtype=bool)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"].get("images", [])}
    for img, anns in L["anh"].items():
        w, h = kich_thuoc.get(img, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diag_seats = {b.get("attributes", {}).get("seat") for b in belts
                      if b.get("attributes", {}).get("part") == "diagonal"}
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and seat and seat not in diag_seats:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {seat} belt=fastened nhưng thiếu mặt nạ diagonal")
        masks = []
        for b in belts:
            mask = _mask_polygon(b.get("segmentation"), w, h)
            masks.append((b, mask, int(mask.sum())))
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pose_p = L["pose"].get(p["id"], {})
                cham = []
                for pt_id in (10, 11):
                    r = pose_p.get(pt_id)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    ix, iy = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= ix < w and 0 <= iy < h and mask[iy, ix]:
                        cham.append(pt_id)
                if cham:
                    flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ #{b['id']} phủ cổ tay {cham} của person #{p['id']}")
        for i in range(len(masks)):
            b1, m1, a1 = masks[i]
            for j in range(i + 1, len(masks)):
                b2, m2, a2 = masks[j]
                min_a = min(a1, a2)
                if min_a <= 0:
                    continue
                inter = int(np.logical_and(m1, m2).sum())
                if inter / min_a > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ #{b1['id']} và #{b2['id']} trùng {inter / min_a:.0%} mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pose_p = L["pose"].get(p["id"])
            if not pose_p:
                flag("oms", img, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4",
                     f"person #{p['id']} không có skeleton pose")
                continue
            occ_out = sorted(pt for pt, r in pose_p.items()
                             if r["occluded"] == "1" and r["outside"] == "1")
            if occ_out:
                flag("oms", img, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa occluded=1 vừa outside=1")
            vis = sum(1 for r in pose_p.values()
                      if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0")
            co_moc_dau = any(pt in pose_p and pose_p[pt]["x"] != "" and pose_p[pt]["outside"] == "0"
                             for pt in MOC_DAU)
            co_scope = any(r.get("scope") == "UNCERTAIN_SCOPE" for r in pose_p.values())
            if co_moc_dau and vis < NGUONG_POSE_VISIBLE and not co_scope:
                flag("oms", img, f"ann={p['id']}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {vis}/17 điểm Visible (còn mốc đầu) nhưng thiếu UNCERTAIN_SCOPE")
            dao = []
            for ten_cap, r_id, l_id in (("vai", 6, 7), ("hông", 12, 13)):
                rr, rl = pose_p.get(r_id), pose_p.get(l_id)
                if (rr and rl and rr["x"] != "" and rl["x"] != ""
                        and rr["outside"] == "0" and rl["outside"] == "0"):
                    if float(rl["x"]) >= float(rr["x"]):
                        dao.append(ten_cap)
            if dao:
                flag("oms", img, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4",
                     f"đảo L/R theo ảnh tại {', '.join(dao)} (x(L) >= x(R))")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    scen_cua_clip = {
        os.path.splitext(r["file"])[0]: r["scenario"]
        for r in L["manifest"]
        if r["file"].endswith(".mp4")
    }
    for clip, rows in L["frames"].items():
        cao = []
        for r in rows:
            m = mar(diem_dung_duoc(L, clip, int(r["frame"])))
            cao.append(r["mouth"] != "yawn" and m is not None and m > 0.55)
        for i0, i1 in runs(cao):
            if i1 - i0 + 1 < 10:
                continue
            sf, tf = int(rows[i0]["frame"]), int(rows[i1]["frame"])
            flag("dms", clip, f"{sf}-{tf}", "mar_vs_nhan", "tb", "DMS×Bài 3",
                 f"MAR > 0.55 liên tục {i1 - i0 + 1} frame nhưng mouth != yawn")

        scen = scen_cua_clip.get(clip)
        if not scen or scen not in L["kich_ban"]:
            continue
        raw_kv = (L["kich_ban"][scen].get("su_kien_ky_vong") or "").strip()
        ky_vong = Counter()
        if raw_kv and raw_kv != "-":
            for part in raw_kv.split(";"):
                if "=" in part:
                    k, v = part.split("=", 1)
                    ky_vong[k.strip()] = int(v.strip())
        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []))
        if thuc_te != ky_vong:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS×Kịch bản",
                 f"{scen}: kỳ vọng {dict(ky_vong)}, thực tế {dict(thuc_te)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung_ghe = L["vung_ghe"]
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        child_seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pose_p = L["pose"].get(p["id"], {})
            r12, r13 = pose_p.get(12), pose_p.get(13)
            if (r12 and r13 and r12["x"] != "" and r13["x"] != ""
                    and r12["outside"] == "0" and r13["outside"] == "0"):
                mx = (float(r12["x"]) + float(r13["x"])) / 2.0
                my = (float(r12["y"]) + float(r13["y"])) / 2.0
                ghe_khop = [g for g, (x1, y1, x2, y2) in vung_ghe.items()
                            if x1 <= mx <= x2 and y1 <= my <= y2]
                if len(ghe_khop) == 1 and seat and ghe_khop[0] != seat:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"trung điểm hông ({mx:.0f},{my:.0f}) ở {ghe_khop[0]}, nhưng seat={seat}")
            if at.get("belt") == "fastened" and pose_p:
                vai_vis = any((pt in pose_p and pose_p[pt]["x"] != ""
                               and pose_p[pt]["occluded"] == "0" and pose_p[pt]["outside"] == "0")
                              for pt in (6, 7))
                if not vai_vis:
                    flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                         f"person #{p['id']} belt=fastened nhưng cả hai vai (6, 7) không Visible")
            px, py, pw, ph = p["bbox"]
            pcx, pcy = px + pw / 2.0, py + ph / 2.0
            for cs in child_seats:
                cx, cy, cw, ch = cs["bbox"]
                c_seat = cs.get("attributes", {}).get("seat")
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch and seat and c_seat and seat != c_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person #{p['id']} ({seat}) nằm trong child_seat #{cs['id']} ({c_seat})")
        for cs in child_seats:
            c_seat = cs.get("attributes", {}).get("seat")
            co_tre = any(p.get("attributes", {}).get("age") == "child"
                         and p.get("attributes", {}).get("seat") == c_seat
                         for p in persons)
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs['id']} ({c_seat}) không có person child (ghế trống hay thiếu nhãn?)")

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
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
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
