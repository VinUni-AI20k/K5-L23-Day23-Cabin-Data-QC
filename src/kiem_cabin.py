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
    cot_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "Clip real chưa có mã phiếu")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"Không tìm thấy phiếu {cid}")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid}: person_id={p['person_id']}, manifest={r['person_id']}")
        ly_do = [f"{k} chưa tick" for k in cot_tick if p.get(k) != "1"]
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick', '')}")
        if p.get("trang_thai") == "da_rut":
            ly_do.append("phiếu đã rút")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_theo_nguoi = defaultdict(set)
    do_phu = Counter()
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"])
        if split:
            tap_theo_nguoi[r["person_id"]].add(split)
        if r["source"] in ("synth", "synthetic") and split == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "Synthetic nằm trong tập test")
        if r["source"] == "real":
            nguoi = L["nguoi"].get(r["person_id"], {})
            do_phu[(nguoi.get("phu_kien"), r["light"])] += 1
    for pid, taps in sorted(tap_theo_nguoi.items()):
        if {"train", "test"} <= taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", "Cùng person_id xuất hiện ở train và test")
    mt = L["muc_tieu"]
    for phu_kien in mt["hang"]:
        for light in mt["cot"]:
            n = do_phu[(phu_kien, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{phu_kien}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{n} clip real / mục tiêu {mt['muc_tieu_moi_o']}")

def _doan_frame_lien_tiep(fs, dieu_kien, min_len):
    """Tìm các đoạn frame liên tiếp (số frame tăng 1) thỏa dieu_kien với độ dài >= min_len."""
    if not fs:
        return []
    out, khoi = [], [fs[0]]
    for r in fs[1:]:
        if int(r["frame"]) == int(khoi[-1]["frame"]) + 1:
            khoi.append(r)
        else:
            for s_i, e_i in runs([dieu_kien(x) for x in khoi]):
                if e_i - s_i + 1 >= min_len:
                    out.append((int(khoi[s_i]["frame"]), int(khoi[e_i]["frame"])))
            khoi = [r]
    for s_i, e_i in runs([dieu_kien(x) for x in khoi]):
        if e_i - s_i + 1 >= min_len:
            out.append((int(khoi[s_i]["frame"]), int(khoi[e_i]["frame"])))
    return out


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
    anh_xa_cot = (("eyes_closed", "eye", "closed"), ("yawn", "mouth", "yawn"), ("phone", "gaze", "phone"))
    cot_su_kien = {"yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        fs = sorted(L["frames"].get(clip, []), key=lambda r: int(r["frame"]))
        by_frame = {int(r["frame"]): r for r in fs}

        # 1) Nhãn từng frame nằm ngoài tập GIA_TRI
        sai_gt = {}
        for r in fs:
            loi_cot = [f"{cot}={r.get(cot)!r}" for cot, hop_le in GIA_TRI.items() if r.get(cot) not in hop_le]
            if loi_cot:
                sai_gt[int(r["frame"])] = loi_cot
        for a, b in gop_frame(sai_gt):
            mo_ta = list(dict.fromkeys(m for f in range(a, b + 1) for m in sai_gt.get(f, ())))
            flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                 "nhãn ngoài GIA_TRI: " + ", ".join(mo_ta[:4]))

        # 2) Lọc sự kiện và kiểm chồng lấn cùng loại; giữ khoảng chuẩn hoá để xét độ phủ
        su_kien_hop_le = defaultdict(list)
        khoang_phu = defaultdict(list)
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            khoang_phu[ten].append((min(s, t), max(s, t)))
            if t < s:
                continue
            row_id = e.get("row", "?")
            su_kien_hop_le[ten].append((s, t, row_id))
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue

            # 3a) Chiều events.csv -> frames.csv (chỉ kiểm sự kiện đạt độ dài tối thiểu)
            doan = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if ten == "eyes_closed":
                so_open = sum(1 for r in doan if r.get("eye") == "open")
                if not doan or so_open > 0:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row_id}: eyes_closed có {so_open}/{len(doan)} frame eye=open")
            elif ten in cot_su_kien:
                cot, val = cot_su_kien[ten]
                so_dung = sum(1 for r in doan if r.get(cot) == val)
                if not doan or so_dung * 2 < len(doan):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row_id}: {ten} chỉ có {so_dung}/{len(doan)} frame {cot}={val}")

        for ten, evs in sorted(su_kien_hop_le.items()):
            cur_end, cur_row = None, None
            for s, t, row_id in sorted(evs):
                if cur_end is not None and s <= cur_end:
                    flag("dms", clip, f"{s}-{min(t, cur_end)}", "chong_lan", "cao", "DMS",
                         f"2 sự kiện {ten} chồng nhau (dòng {cur_row} và {row_id})")
                if cur_end is None or t > cur_end:
                    cur_end, cur_row = t, row_id

        # 3b) Chiều frames.csv -> events.csv
        for ten, cot, val in anh_xa_cot:
            nguong = SO_FRAME_TOI_THIEU[ten]
            evs = khoang_phu.get(ten, ())
            for seg_s, seg_e in _doan_frame_lien_tiep(fs, lambda r, c=cot, v=val: r.get(c) == v, nguong):
                dai = seg_e - seg_s + 1
                duoc_phu = any(max(0, min(ev_e, seg_e) - max(ev_s, seg_s) + 1) * 2 >= dai for ev_s, ev_e in evs)
                if not duoc_phu:
                    flag("dms", clip, f"{seg_s}-{seg_e}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={val} liên tục {dai} frame không có sự kiện {ten} phủ >= 1/2")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip in sorted(L["frames"]):
        fs = sorted(L["frames"][clip], key=lambda r: int(r["frame"]))
        diem_frames = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"])) for r in fs}
        doan_nghi_van = []
        for mat in ("mattrai", "matphai"):
            ears = {int(r["frame"]): ear_mat(diem_frames[int(r["frame"])], mat) for r in fs}
            open_ears = [ears[int(r["frame"])] for r in fs
                         if r.get("eye") == "open" and ears[int(r["frame"])] is not None]
            if not open_ears:
                continue
            muc_mo = statistics.median(open_ears)
            if muc_mo <= 0:
                continue
            nguong = 0.45 * muc_mo
            runs_mat = _doan_frame_lien_tiep(
                fs,
                lambda r, e=ears, thr=nguong: r.get("eye") == "open"
                and e[int(r["frame"])] is not None
                and e[int(r["frame"])] < thr,
                5,
            )
            for s, t in runs_mat:
                ear_min = min(ears[f] for f in range(s, t + 1) if ears.get(f) is not None)
                doan_nghi_van.append((s, t, f"{mat}: EAR min={ear_min:.3f} < 45%×{muc_mo:.3f} ({nguong:.3f})"))

        if not doan_nghi_van:
            continue
        # Gộp hai mắt nếu đoạn cờ chồng nhau trên cùng clip để tránh sinh cờ trùng
        doan_nghi_van.sort(key=lambda x: (x[0], x[1]))
        gop = [[doan_nghi_van[0][0], doan_nghi_van[0][1], [doan_nghi_van[0][2]]]]
        for s, t, msg in doan_nghi_van[1:]:
            if s <= gop[-1][1]:
                gop[-1][1] = max(gop[-1][1], t)
                gop[-1][2].append(msg)
            else:
                gop.append([s, t, [msg]])
        for s, t, msgs in gop:
            flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "cao", "DMS × Bài 3", "; ".join(msgs))


def todo5_bai3_cau_truc(L):
    """TODO-5: Kiem tra cau truc Facial Landmark 50."""

    loi = defaultdict(list)

    for (clip, frame), points in L["diem"].items():

        ids = Counter(int(p["point_id"]) for p in points)

        # Rule 1: Trung Point ID
        if any(n > 1 for n in ids.values()):
            loi[(clip, "trung_point_id")].append(frame)

        # Rule 2: Thieu hoan toan mot skeleton
        for ten, point_ids in SKELETON.items():
            if not any(pid in ids for pid in point_ids):
                loi[(clip, "thieu_skeleton")].append(frame)
                break

        # Rule 3: Vua Occluded vua Outside
        if any(
            p["occluded"] == "1" and p["outside"] == "1"
            for p in points
        ):
            loi[(clip, "occ_va_out")].append(frame)

        # Rule 4: Dao trai/phai theo anh
        diem = diem_dung_duoc(L, clip, frame)

        def trung_binh_x(ten):
            xs = [
                diem[pid][0]
                for pid in SKELETON[ten]
                if pid in diem
            ]
            return statistics.mean(xs) if xs else None

        cap_trai_phai = [
            ("mattrai", "matphai"),
            ("longmaytrai", "longmayphai"),
        ]

        for trai, phai in cap_trai_phai:
            x_trai = trung_binh_x(trai)
            x_phai = trung_binh_x(phai)

            if x_trai is None or x_phai is None:
                continue

            if x_trai >= x_phai:
                loi[(clip, "dao_trai_phai")].append(frame)
                break

    # Gop frame lien tiep va xuat report
    mo_ta = {
        "trung_point_id": "Point ID bi trung",
        "thieu_skeleton": "Thieu hoan toan skeleton",
        "occ_va_out": "Diem vua Occluded vua Outside",
        "dao_trai_phai": "Nghi van dao trai/phai theo anh",
    }

    for (clip, quy_tac), frames in sorted(loi.items()):
        for start, end in gop_frame(frames):
            flag(
                "dms",
                clip,
                f"{start}-{end}",
                quy_tac,
                "cao",
                "Bài 3",
                mo_ta[quy_tac],
            )

    pass

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    pass

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid = a["id"]
            pts = L["pose"].get(aid)
            if not pts:
                flag("oms", img, f"ann={aid}", "thieu_pose", "cao", "Bài 4",
                     "person không có skeleton pose")
                continue

            occ_out = [p for p, r in sorted(pts.items())
                       if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img, f"ann={aid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm vừa occluded vừa outside: {occ_out}")

            vis = [p for p, r in pts.items()
                   if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"]
            scopes = {r.get("scope", "").strip() for r in pts.values() if r.get("scope", "").strip()}
            if any(p in vis for p in MOC_DAU) and len(vis) < NGUONG_POSE_VISIBLE and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={aid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(vis)} điểm Visible, thiếu UNCERTAIN_SCOPE")

            dao = []
            for r_id, l_id, ten_cap in ((6, 7, "vai"), (12, 13, "hong")):
                if r_id in pts and l_id in pts:
                    pr, pl = pts[r_id], pts[l_id]
                    if pr["x"] != "" and pl["x"] != "" and pr["outside"] == "0" and pl["outside"] == "0":
                        if float(pl["x"]) >= float(pr["x"]):
                            dao.append(f"{ten_cap}(x{l_id}={pl['x']}>=x{r_id}={pr['x']})")
            if dao:
                flag("oms", img, f"ann={aid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh: " + ", ".join(dao))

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
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass


def tuychon_bai3_vi_tri(L):
    """QC nang cao Facial Landmark: bbox, jump, vertical order."""

    loi = defaultdict(list)

    # Index bounding box theo clip va frame
    bbox = {}

    for clip, rows in L["frames"].items():
        for r in rows:
            try:
                x1 = float(r["face_x1"])
                y1 = float(r["face_y1"])
                x2 = float(r["face_x2"])
                y2 = float(r["face_y2"])

                if not all(math.isfinite(v) for v in (x1, y1, x2, y2)):
                    continue

                if x2 > x1 and y2 > y1:
                    bbox[(clip, int(r["frame"]))] = (
                        x1, y1, x2, y2
                    )
            except (ValueError, TypeError, KeyError):
                continue

    truoc = {}


    def cap_bi_dao(diem, trai, phai):
        xs_trai = [
            diem[pid][0]
            for pid in SKELETON[trai]
            if pid in diem
        ]

        xs_phai = [
            diem[pid][0]
            for pid in SKELETON[phai]
            if pid in diem
        ]

        if not xs_trai or not xs_phai:
            return False

        return statistics.mean(xs_trai) >= statistics.mean(xs_phai)


    cap_lr = {
        "mattrai": ("mattrai", "matphai"),
        "matphai": ("mattrai", "matphai"),
        "longmaytrai": ("longmaytrai", "longmayphai"),
        "longmayphai": ("longmaytrai", "longmayphai"),
    }

    for clip, frame in sorted(list(L["diem"].keys())):

        key = (clip, frame)

        if key not in bbox:
            continue

        x1, y1, x2, y2 = bbox[key]
        width = x2 - x1

        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        diem = diem_dung_duoc(L, clip, frame)

        diem = {
            pid: (x, y)
            for pid, (x, y) in diem.items()
            if math.isfinite(x) and math.isfinite(y)
        }

        # RULE 1: Diem nam ngoai bounding box
        if any(
            not (x1 <= x <= x2 and y1 <= y <= y2)
            for x, y in diem.values()
        ):
            loi[(clip, "diem_ngoai_hop")].append(frame)

        # Chi dung diem visible, khong trung ID
        rows = L["diem"][key]
        ids = Counter(int(p["point_id"]) for p in rows)

        visible = {
            int(p["point_id"])
            for p in rows
            if p["occluded"] == "0"
            and p["outside"] == "0"
            and ids[int(p["point_id"])] == 1
        }

        relative = {
            pid: (x - cx, y - cy)
            for pid, (x, y) in diem.items()
            if pid in visible
        }

        # RULE 2: Skeleton nhay > 10% be rong mat
        if clip in truoc:
            f_prev, prev = truoc[clip]

            if frame == f_prev + 1:

                for ten, point_ids in SKELETON.items():

                    # Skip LR-corrupted skeleton comparisons
                    if ten in cap_lr:
                        trai, phai = cap_lr[ten]

                        if (
                            cap_bi_dao(prev, trai, phai)
                            or cap_bi_dao(relative, trai, phai)
                        ):
                            continue

                    common = [
                        pid for pid in point_ids
                        if pid in prev and pid in relative
                    ]

                    # Can toi thieu nua so diem cua skeleton
                    if len(common) * 2 < len(point_ids):
                        continue

                    dx = statistics.mean(
                        relative[pid][0] - prev[pid][0]
                        for pid in common
                    )

                    dy = statistics.mean(
                        relative[pid][1] - prev[pid][1]
                        for pid in common
                    )

                    distance = math.hypot(dx, dy)

                    if distance > 0.10 * width:
                        loi[(clip, "nhay_diem")].append(frame)
                        break

        truoc[clip] = (frame, relative)

        # RULE 3: Thu tu doc mat - mui - mieng
        def mean_y(point_ids):
            ys = [
                diem[pid][1]
                for pid in point_ids
                if pid in diem and pid in visible
            ]
            return statistics.mean(ys) if ys else None

        y_eye = mean_y(
            SKELETON["mattrai"] + SKELETON["matphai"]
        )

        y_nose = mean_y(SKELETON["songmui"])
        y_mouth = mean_y(SKELETON["moingoai"])

        if None not in (y_eye, y_nose, y_mouth):

            if not (y_eye < y_nose < y_mouth):
                loi[(clip, "thu_tu_doc")].append(frame)

    # Gop frame va xuat report
    config = {
        "diem_ngoai_hop": (
            "tb", "Landmark nam ngoai hop mat"
        ),
        "nhay_diem": (
            "tb", "Skeleton nhay qua 10% be rong mat"
        ),
        "thu_tu_doc": (
            "thap", "Nghi van sai thu tu mat-mui-mieng"
        ),
    }

    for (clip, quy_tac), frames in sorted(loi.items()):

        muc, chi_tiet = config[quy_tac]

        for start, end in gop_frame(frames):
            flag(
                "dms",
                clip,
                f"{start}-{end}",
                quy_tac,
                muc,
                "Bài 3",
                chi_tiet,
            )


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
