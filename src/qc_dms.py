"""qc_dms.py — Module QC DMS (Role B · Thành viên B · ưu tiên làm trên lớp 60 phút).

Phụ trách:
  - TODO-3: todo3_dms_su_kien_vs_frame (su_kien_vs_frame, frame_thieu_su_kien, gia_tri_khong_hop_le, chong_lan)
  - TODO-4: todo4_dms_ear (ear_vs_nhan)
  - (+):    tuychon_dms_mar_kich_ban (mar_vs_nhan, lech_kich_ban)

Xem bảng mã chuẩn tại `docs/ma-quy-tac.md` và hằng số trong `src/cabin_chuan.py`.
"""
import os
import statistics
from collections import Counter, defaultdict

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs

# Ánh xạ sự kiện <-> (cột frames.csv, giá trị tương ứng)
_EV_MAP = {
    "eyes_closed": ("eye", "closed"),
    "yawn": ("mouth", "yawn"),
    "phone": ("gaze", "phone"),
}


def todo3_dms_su_kien_vs_frame(L, flag):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) Trong một sự kiện eyes_closed không được có frame eye=open;
       sự kiện yawn/phone phải có ít nhất một nửa số frame mouth=yawn / gaze=phone -> su_kien_vs_frame.
    b) Đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> frame_thieu_su_kien.
    c) Nhãn frame ngoài GIA_TRI -> gia_tri_khong_hop_le.
    d) Hai sự kiện cùng loại chồng nhau -> chong_lan.
    """
    # a) & d) Duyệt từng clip trong events.csv
    for clip, evs in L["events"].items():
        frames = L["frames"].get(clip, [])
        by_f = {int(r["frame"]): r for r in frames}
        by_type = defaultdict(list)

        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                continue  # Đã được dms_bang_su_kien gắn cờ end_nho_hon_start
            by_type[ten].append((s, t, e["row"]))
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue  # Đã được dms_bang_su_kien gắn cờ su_kien_qua_ngan

            seg = [by_f[f] for f in range(s, t + 1) if f in by_f]
            if not seg:
                continue
            if ten == "eyes_closed":
                n_open = sum(1 for r in seg if r["eye"] == "open")
                if n_open > 0:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện eyes_closed (dòng {e['row']}) có {n_open}/{len(seg)} frame eye=open")
            elif ten in ("yawn", "phone"):
                col, val = _EV_MAP[ten]
                n_ok = sum(1 for r in seg if r[col] == val)
                if n_ok * 2 < len(seg):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện {ten} (dòng {e['row']}) chỉ có {n_ok}/{len(seg)} frame {col}={val}")

        # d) Hai sự kiện cùng loại chồng nhau
        for ten, group in by_type.items():
            group.sort()
            prev_s = prev_t = prev_row = None
            for s, t, row in group:
                if prev_t is not None and s <= prev_t:
                    ov_s, ov_t = s, min(prev_t, t)
                    flag("dms", clip, f"{ov_s}-{ov_t}", "chong_lan", "tb", "DMS",
                         f"sự kiện {ten} dòng {prev_row} ({prev_s}-{prev_t}) chồng dòng {row} ({s}-{t})")
                if prev_t is None or t > prev_t:
                    prev_s, prev_t, prev_row = s, t, row

    # b) & c) Duyệt từng clip trong frames.csv
    for clip, frames in L["frames"].items():
        evs = L["events"].get(clip, [])

        # b) Đoạn frame đạt ngưỡng nhưng thiếu sự kiện cùng loại phủ >= 50%
        for ten, (col, val) in _EV_MAP.items():
            min_len = SO_FRAME_TOI_THIEU[ten]
            # Dùng (min, max) để sự kiện bị đảo start/end vẫn được tính là đã có sự kiện
            ev_valid = [
                (min(int(e["start"]), int(e["end"])), max(int(e["start"]), int(e["end"])))
                for e in evs
                if e["event"] == ten
            ]
            for i1, i2 in runs([r[col] == val for r in frames]):
                do_dai = i2 - i1 + 1
                if do_dai < min_len:
                    continue
                f1, f2 = int(frames[i1]["frame"]), int(frames[i2]["frame"])
                co_phu = any(
                    max(0, min(f2, et) - max(f1, es) + 1) * 2 >= do_dai
                    for es, et in ev_valid
                )
                if not co_phu:
                    flag("dms", clip, f"{f1}-{f2}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {do_dai} frame nhưng thiếu sự kiện {ten}")

        # c) Nhãn frame ngoài GIA_TRI
        for col, hop_le in GIA_TRI.items():
            tap_hop_le = set(hop_le)
            for i1, i2 in runs([r[col] not in tap_hop_le for r in frames]):
                f1, f2 = int(frames[i1]["frame"]), int(frames[i2]["frame"])
                sai = sorted({frames[i][col] for i in range(i1, i2 + 1)})
                flag("dms", clip, f"{f1}-{f2}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {col} có giá trị ngoài chuẩn: {sai}")


def todo4_dms_ear(L, flag, diem_dung_duoc):
    """TODO-4 (DMS x Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP:
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai").
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng) -> ear_vs_nhan.
    """
    for clip, frames in L["frames"].items():
        # Tính sẵn EAR cho từng mắt trên tất cả các frame
        doan_theo_mat = []
        for mat in ("mattrai", "matphai"):
            ear_vals = []
            ear_open = []
            for r in frames:
                diem = diem_dung_duoc(L, clip, int(r["frame"]))
                val = ear_mat(diem, mat)
                ear_vals.append(val)
                if r["eye"] == "open" and val is not None:
                    ear_open.append(val)

            if not ear_open:
                continue
            med = statistics.median(ear_open)
            if med <= 0:
                continue
            nguong = 0.45 * med

            thap = [
                r["eye"] == "open" and val is not None and val < nguong
                for r, val in zip(frames, ear_vals)
            ]
            for i1, i2 in runs(thap):
                if i2 - i1 + 1 >= 5:
                    f1, f2 = int(frames[i1]["frame"]), int(frames[i2]["frame"])
                    doan_theo_mat.append((f1, f2, mat, med))

        # Gộp các đoạn chồng nhau giữa hai mắt để tránh sinh cờ trùng trên cùng lỗi
        doan_theo_mat.sort()
        gop = []
        for f1, f2, mat, med in doan_theo_mat:
            if gop and f1 <= gop[-1][1] + 1:
                gop[-1][1] = max(gop[-1][1], f2)
                gop[-1][2].append(f"{mat}(med={med:.3f})")
            else:
                gop.append([f1, f2, [f"{mat}(med={med:.3f})"]])

        for f1, f2, mats in gop:
            flag("dms", clip, f"{f1}-{f2}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR < 45% trung vị mở ({', '.join(mats)})")


def tuychon_dms_mar_kich_ban(L, flag, diem_dung_duoc):
    """(+) Điểm cộng — MAR và số sự kiện theo kịch bản:
    - MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn -> mar_vs_nhan.
    - Số sự kiện theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán
      -> lech_kich_ban (cờ cấp clip, vi_tri trống "").
    """
    # 1) MAR cao >= 10 frame nhưng mouth != yawn (ngưỡng 0.60 tách biệt ngáp với nói chuyện)
    NGUONG_MAR = 0.60
    for clip, frames in L["frames"].items():
        mar_cao = []
        for r in frames:
            diem = diem_dung_duoc(L, clip, int(r["frame"]))
            m = mar(diem)
            mar_cao.append(r["mouth"] != "yawn" and m is not None and m >= NGUONG_MAR)
        for i1, i2 in runs(mar_cao):
            if i2 - i1 + 1 >= 10:
                f1, f2 = int(frames[i1]["frame"]), int(frames[i2]["frame"])
                flag("dms", clip, f"{f1}-{f2}", "mar_vs_nhan", "tb", "DMS (+)",
                     f"MAR >= {NGUONG_MAR} liên tục {i2 - i1 + 1} frame nhưng mouth != yawn")

    # 2) So sánh số sự kiện thực tế với kich_ban.csv cho các clip DMS có dữ liệu frame
    clip_scenario = {
        os.path.splitext(r["file"])[0]: r["scenario"]
        for r in L["manifest"]
    }
    for clip in L["frames"]:
        sc = clip_scenario.get(clip)
        if not sc or sc not in L["kich_ban"]:
            continue
        raw = (L["kich_ban"][sc].get("su_kien_ky_vong") or "").strip()
        ky_vong = {}
        if raw and raw != "-":
            for muc in raw.split(";"):
                if "=" in muc:
                    k, v = muc.split("=", 1)
                    ky_vong[k.strip()] = int(v.strip())

        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []))
        tat_ca = sorted(set(ky_vong) | set(thuc_te))
        lech = [
            f"{k}: kỳ vọng {ky_vong.get(k, 0)}, thực tế {thuc_te.get(k, 0)}"
            for k in tat_ca
            if ky_vong.get(k, 0) != thuc_te.get(k, 0)
        ]
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS (+)",
                 f"kịch bản {sc} lệch sự kiện — {'; '.join(lech)}")
