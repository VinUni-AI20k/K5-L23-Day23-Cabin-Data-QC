"""qc_dms_bai3.py — TV3: DMS x Bài 3 (EAR, Facial Landmark 50, vị trí điểm).

Không import kiem_cabin (tránh FLAGS bị nhân đôi khi chạy `python src/kiem_cabin.py`);
`flag` và `gop_frame` được truyền vào qua tham số. Cách gọi trong kiem_cabin.main():

    import qc_dms_bai3
    ...
    lambda L: qc_dms_bai3.todo4_dms_ear(L, flag, gop_frame)
"""
import statistics
from collections import Counter, defaultdict

from cabin_chuan import ear_mat, SKELETON


def _diem(L, clip, f):
    """point_id -> (x, y) cho điểm có toạ độ và không outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, f)] if p["x"] != "" and p["outside"] == "0"}


def _mean_x(d, ids):
    xs = [d[i][0] for i in ids if i in d]
    return sum(xs) / len(xs) if xs else None


def _mean_y(d, ids):
    ys = [d[i][1] for i in ids if i in d]
    return sum(ys) / len(ys) if ys else None


def _dao(d):
    a, b = _mean_x(d, SKELETON["mattrai"]), _mean_x(d, SKELETON["matphai"])
    return a is not None and b is not None and a >= b


def _bao_doan(flag, gop_frame, clip, frames, quy_tac, muc, bai, chi_tiet, min_len=1):
    for s, t in gop_frame(frames):
        if t - s + 1 >= min_len:
            flag("dms", clip, f"{s}-{t}", quy_tac, muc, bai, chi_tiet)


# ---------------------------------------------------------------------
# TODO-4: EAR đối chiếu nhãn eye, ngưỡng theo từng clip / từng mắt
# ---------------------------------------------------------------------
def todo4_dms_ear(L, flag, gop_frame):
    for clip, rows in L["frames"].items():
        mo = {int(r["frame"]) for r in rows if r["eye"] == "open"}
        ear = {"mattrai": {}, "matphai": {}}
        for r in rows:
            f = int(r["frame"])
            d = _diem(L, clip, f)
            for m in ear:
                v = ear_mat(d, m)
                if v is not None:
                    ear[m][f] = v
        for m, e in ear.items():
            vals = [e[f] for f in mo if f in e]
            if not vals:
                continue
            muc_mo = statistics.median(vals)
            thap = [f for f in mo if f in e and e[f] < 0.45 * muc_mo]
            _bao_doan(flag, gop_frame, clip, thap, "ear_vs_nhan", "cao", "Bài 3",
                      f"{m}: EAR < 45% mức mở {muc_mo:.3f} nhưng eye=open", min_len=5)


# ---------------------------------------------------------------------
# TODO-5: cấu trúc Facial Landmark 50
# ---------------------------------------------------------------------
def todo5_bai3_cau_truc(L, flag, gop_frame):
    trung = defaultdict(list)
    thieu = defaultdict(lambda: defaultdict(list))   # (clip, skeleton) -> frames
    occ_out = defaultdict(list)
    dao = defaultdict(list)
    for (clip, f), ps in L["diem"].items():
        cnt = Counter((p["group"], p["point_id"]) for p in ps)
        if any(n > 1 for n in cnt.values()):
            trung[clip].append(f)
        co = {int(p["point_id"]) for p in ps}
        for sk, ids in SKELETON.items():
            if not (set(ids) & co):
                thieu[clip][sk].append(f)
        if any(p["occluded"] == "1" and p["outside"] == "1" for p in ps):
            occ_out[clip].append(f)
        d = _diem(L, clip, f)
        a, b = _mean_x(d, SKELETON["mattrai"]), _mean_x(d, SKELETON["matphai"])
        c, e = _mean_x(d, SKELETON["longmaytrai"]), _mean_x(d, SKELETON["longmayphai"])
        if (a is not None and b is not None and a >= b) or \
           (c is not None and e is not None and c >= e):
            dao[clip].append(f)
    for clip, fs in trung.items():
        _bao_doan(flag, gop_frame, clip, fs, "trung_point_id", "cao", "Bài 3", "point_id lặp trong group")
    for clip, sks in thieu.items():
        for sk, fs in sks.items():
            _bao_doan(flag, gop_frame, clip, fs, "thieu_skeleton", "cao", "Bài 3", f"thiếu hẳn skeleton {sk}")
    for clip, fs in occ_out.items():
        _bao_doan(flag, gop_frame, clip, fs, "occ_va_out", "cao", "Bài 3", "occluded=1 và outside=1")
    for clip, fs in dao.items():
        _bao_doan(flag, gop_frame, clip, fs, "dao_trai_phai", "cao", "Bài 3", "trái/phải đảo theo ảnh")


# ---------------------------------------------------------------------
# (+) tuychon_bai3_vi_tri
# ---------------------------------------------------------------------
def tuychon_bai3_vi_tri(L, flag, gop_frame):
    ngoai = defaultdict(list)
    nhay = defaultdict(list)
    doc = defaultdict(list)
    for clip, rows in L["frames"].items():
        prev = None
        for r in rows:
            f = int(r["frame"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            d = _diem(L, clip, f)
            if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x, y in d.values()):
                ngoai[clip].append(f)
            tam = {}
            for sk, ids in SKELETON.items():
                pts = [d[i] for i in ids if i in d]
                if pts:
                    tam[sk] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            if prev and f - prev[0] == 1:
                rong = x2 - x1
                if any(((tam[s][0] - prev[1][s][0]) ** 2 + (tam[s][1] - prev[1][s][1]) ** 2) ** 0.5 > 0.10 * rong
                       for s in tam if s in prev[1]):
                    nhay[clip].append(f)
                    # đoạn bị đảo trái/phải đã có cờ dao_trai_phai -> bỏ ranh giới đoạn
                    if _dao(d) or _dao(prev[2]):
                        nhay[clip].pop()
            prev = (f, tam, d)
            if r["head"] != "up":
                ym = _mean_y(d, SKELETON["mattrai"] + SKELETON["matphai"])
                yn = _mean_y(d, SKELETON["songmui"])
                yo = _mean_y(d, SKELETON["moingoai"])
                if None not in (ym, yn, yo) and not (ym < yn < yo):
                    doc[clip].append(f)
    for clip, fs in ngoai.items():
        _bao_doan(flag, gop_frame, clip, fs, "diem_ngoai_hop", "cao", "Bài 3", "điểm không outside nằm ngoài hộp mặt")
    for clip, fs in nhay.items():
        # nhảy ra rồi nhảy về (spike 1 frame): chỉ báo frame nhảy ra
        fs = [f for f in fs if f - 1 not in fs]
        _bao_doan(flag, gop_frame, clip, fs, "nhay_diem", "cao", "Bài 3", "tâm skeleton nhảy > 10% bề rộng mặt")
    for clip, fs in doc.items():
        _bao_doan(flag, gop_frame, clip, fs, "thu_tu_doc", "thap", "Bài 3", "thứ tự dọc mắt<mũi<miệng bị đảo")
