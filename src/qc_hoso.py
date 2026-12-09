"""qc_hoso.py — Module QC Hồ sơ (Role A · Thành viên A).

Phụ trách:
  - Danh tính cơ bản (đã sửa để không cờ nhầm 'GPS tắt'): danh_tinh_ten, danh_tinh_gps
  - TODO-1: todo1_hoso_phieu (thieu_phieu, phieu_khong_ton_tai, phieu_sai_nguoi, phieu_khong_hop_le)
  - TODO-2: todo2_hoso_chia_tap_ma_tran (synth_trong_test, ro_ri_nguoi, o_thieu)
  - (+):    tuychon_danh_tinh_nang_cao (danh_tinh_ten_nang_cao, danh_tinh_gps_nang_cao, danh_tinh_bien_so)

Xem bảng mã chuẩn tại `docs/ma-quy-tac.md`.
"""
import re
from collections import Counter, defaultdict

COT_TICK_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

# Tên dạng Ho_Ten viết hoa chữ cái đầu (ví dụ: Le_Thi_Hoa_dms02.mp4)
RE_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
# GPS kèm toạ độ số thực sự (không bắt 'GPS tắt')
RE_GPS_CO_BAN = re.compile(r"(?i)\bgps\b[^0-9\-]{0,12}-?\d{1,2}\.\d{3,}\s*[,;\s]\s*-?\d{1,3}\.\d{3,}")
# Họ phổ biến tiếng Việt viết thường kèm tên đệm/tên (ví dụ: tran.thi.binh_...)
RE_TEN_NANG_CAO = re.compile(
    r"(?<![a-z0-9])(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)"
    r"[._-][a-z]{2,}(?:[._-][a-z]{2,})+",
    re.IGNORECASE,
)
# Toạ độ lat,lon không cần chữ GPS phía trước
RE_TOA_DO_AN = re.compile(r"(?<!\d)-?(?:[0-8]?\d\.\d{3,})\s*[,;]\s*-?(?:1[0-7]\d|[0-9]?\d)\.\d{3,}(?!\d)")
# Biển số xe Việt Nam (ví dụ: 30A-512.34, 51G-12345, 29A1-234.56)
RE_BIEN_SO = re.compile(r"\b\d{2}[A-Z][A-Z0-9]?-\d{3}\.?\d{2}\b")


def hoso_danh_tinh_co_ban(L, flag):
    """Bản cải tiến từ starter: bắt tên Ho_Ten và GPS có toạ độ thật (không cờ 'GPS tắt')."""
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            txt = r.get(cot, "")
            if not txt:
                continue
            if RE_TEN_CO_BAN.search(txt):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2", f"tên thật trong {cot}: {txt}")
            if RE_GPS_CO_BAN.search(txt):
                flag("hoso", r["file"], cot, "danh_tinh_gps", "cao", "Ô 2", f"toạ độ GPS trong {cot}: {txt}")


def todo1_hoso_phieu(L, flag):
    """TODO-1 (Ô 2). Kiểm phiếu đồng ý thật sự:
    - Chỉ clip source=real mới cần phiếu (synth/synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - Phiếu hợp lệ: đủ 6 ô tick, nguoi_tick == 'nguoi_tham_gia', trang_thai != 'da_rut'.
    """
    phieu_map = L["phieu"]
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue
        f_name = r["file"]
        cid = (r.get("consent_id") or "").strip()
        pid = (r.get("person_id") or "").strip()

        if not cid:
            flag("hoso", f_name, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật ({pid}) thiếu consent_id")
            continue

        p = phieu_map.get(cid)
        if p is None:
            flag("hoso", f_name, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id={cid} không có trong phieu_dong_y.csv")
            continue

        if (p.get("person_id") or "").strip() != pid:
            flag("hoso", f_name, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p.get('person_id')}, clip thuộc {pid}")
            continue

        ly_do = []
        if (p.get("trang_thai") or "").strip() == "da_rut":
            ly_do.append("trang_thai=da_rut")
        thieu_tick = [k for k in COT_TICK_PHIEU if (p.get(k) or "").strip() != "1"]
        if thieu_tick:
            ly_do.append("thieu_tick=" + ",".join(thieu_tick))
        nguoi_tick = (p.get("nguoi_tick") or "").strip()
        if nguoi_tick != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={nguoi_tick or 'trong'}")

        if ly_do:
            flag("hoso", f_name, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} không hợp lệ: " + "; ".join(ly_do))


def todo2_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv:
       - synthetic/synth không được nằm ở test -> synth_trong_test
       - một person_id không được có clip ở cả train và test -> ro_ri_nguoi (doi_tuong = person_id)
    b) Ma trận phủ:
       - Đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv qua person_id.
       - Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", ...).
    """
    chia_tap = L["chia_tap"]
    nguoi_map = L["nguoi"]

    splits_cua_nguoi = defaultdict(set)
    dem_ma_tran = Counter()

    for r in L["manifest"]:
        f_name = r["file"]
        src = (r.get("source") or "").strip()
        pid = (r.get("person_id") or "").strip()
        sp = chia_tap.get(f_name)

        if src != "real" and sp == "test":
            flag("hoso", f_name, "split", "synth_trong_test", "cao", "Ô 3",
                 f"dữ liệu {src} nằm trong tập test")

        if src == "real":
            if pid and sp:
                splits_cua_nguoi[pid].add(sp)
            pk = (nguoi_map.get(pid, {}).get("phu_kien") or "").strip()
            lt = (r.get("light") or "").strip()
            if pk and lt:
                dem_ma_tran[(pk, lt)] += 1

    for pid, sps in sorted(splits_cua_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở cả {', '.join(sorted(sps))}")

    mt = L["muc_tieu"]
    muc_tieu_o = int(mt["muc_tieu_moi_o"])
    for pk in mt["hang"]:
        for lt in mt["cot"]:
            n = dem_ma_tran[(pk, lt)]
            if n < muc_tieu_o:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lt}: {n} clip thật < mục tiêu {muc_tieu_o}")


def tuychon_danh_tinh_nang_cao(L, flag):
    """(+) Điểm cộng — Danh tính nâng cao:
    - Bắt họ tên viết thường như 'tran.thi.binh_...' -> danh_tinh_ten_nang_cao
    - Toạ độ không có chữ GPS -> danh_tinh_gps_nang_cao
    - Biển số kiểu 30A-512.34 -> danh_tinh_bien_so
    - Không cờ 'GPS tắt' khi không có toạ độ.
    """
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            txt = r.get(cot, "")
            if not txt:
                continue
            if RE_TEN_NANG_CAO.search(txt) and not RE_TEN_CO_BAN.search(txt):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"tên viết thường trong {cot}: {txt}")
            if RE_TOA_DO_AN.search(txt) and not RE_GPS_CO_BAN.search(txt):
                flag("hoso", r["file"], cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                     f"toạ độ không ghi chữ GPS trong {cot}: {txt}")
            m_bs = RE_BIEN_SO.search(txt)
            if m_bs:
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"biển số {m_bs.group(0)} trong {cot}")
