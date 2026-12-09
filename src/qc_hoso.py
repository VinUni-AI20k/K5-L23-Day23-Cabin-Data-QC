"""qc_hoso.py — Kiểm tra QC mảng Hồ sơ (TV1: Trương Thành Đức).

Bao gồm:
  - hoso_danh_tinh_co_ban      : tên dạng Ho_Ten và tọa độ kèm chữ GPS (tránh bẫy 'GPS tắt')
  - todo1_hoso_phieu           : kiểm phiếu đồng ý cho dữ liệu thật (source=real)
  - todo2_hoso_chia_tap_ma_tran: synthetic trong test, rò rỉ người, ô thiếu ma trận phủ
  - tuychon_danh_tinh_nang_cao : tên chữ thường (họ VN), tọa độ không có chữ GPS, biển số xe
"""
import re
from collections import Counter, defaultdict

# 6 ô tick bắt buộc trên phiếu đồng ý (Ô 2)
O_TICK_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

# --- Biểu thức chính quy cho kiểm tra danh tính ---
# Cơ bản: tên kiểu TitleCase nối bằng gạch dưới (vd: Le_Thi_Hoa, Nguyen_Van_An)
RE_TEN_CO_BAN = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+(?:_[A-Z][a-z]+)+(?![A-Za-z])")

# Cơ bản: từ khóa GPS đi kèm cặp tọa độ số thực (không cờ nhầm "GPS tắt", "GPS tắt khi thu")
RE_GPS_CO_BAN = re.compile(
    r"\bgps\b[^0-9\-]{0,12}(-?\d{1,2}\.\d+)\s*[,;\s]\s*(-?\d{1,3}\.\d+)",
    re.IGNORECASE,
)

# Nâng cao: họ Việt Nam phổ biến (không dấu) dạng chữ thường nối bằng . / _ / - (vd: tran.thi.binh_dms03.mp4)
_HO_VN = (
    "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
    "truong|dinh|doan|mai|trinh|dao|luong|cao|ta|ha|chu|phung|vuong|ton"
)
_TEN_DEM_VN = (
    "thi|van|minh|anh|quoc|duc|hoang|ngoc|thanh|thu|quang|gia|bao|khanh|"
    "xuan|hong|huu|kim|tuan|hai|nam|phuong|thao|linh|lan|hoa|binh|an|tung|"
    "viet|vinh|huy|hung|dung|khang|phuc|long|trung|son|dat|manh|trong|thai"
)
# Khớp:
#   - họ + [._-] + âm_tiết_1 + [._-] + âm_tiết_2 (vd: tran.thi.binh, nguyen_van_an, pham-minh-duc)
#   - hoặc trong ghi chú có dấu cách kèm tên đệm phổ biến (vd: tran thi binh, nguyen van an)
RE_TEN_NANG_CAO_FILE = re.compile(
    rf"(?<![a-z0-9])(?:{_HO_VN})(?:[._-][a-z]{{2,10}}){{2,3}}(?=[._-]|$)"
    rf"|(?<![a-z0-9])(?:{_HO_VN})[._-](?:{_TEN_DEM_VN})[._-][a-z]{{1,10}}(?=[._-]|$)"
)
RE_TEN_NANG_CAO_GHI_CHU = re.compile(
    rf"(?<![a-z0-9])(?:{_HO_VN})(?:[._-][a-z]{{2,10}}){{2,3}}(?![a-z0-9])"
    rf"|(?<![a-zA-Z0-9])(?:{_HO_VN})\s+(?:{_TEN_DEM_VN})\s+[a-z]{{2,10}}(?![a-zA-Z0-9])",
    re.IGNORECASE,
)

# Nâng cao: cặp tọa độ vĩ độ, kinh độ KHÔNG cần chữ GPS (ít nhất 3 chữ số thập phân)
RE_TOA_DO_THO = re.compile(
    r"(?<![\d.])(-?\d{1,2}\.\d{3,})\s*[,;]\s*(-?\d{1,3}\.\d{3,})(?![\d.])"
)

# Nâng cao: biển số xe Việt Nam (vd: 30A-512.34, 51G-12345, 29B1-987.65, 30A 512.34)
RE_BIEN_SO = re.compile(
    r"(?<![A-Za-z0-9])(?:\d{2}[A-Z]{1,2}\d?[-.\s]\d{3}\.\d{2}|\d{2}[A-Z]{1,2}\d?-\d{4,5})(?![A-Za-z0-9])"
)


def _la_toa_do_hop_le(lat_s, lon_s):
    try:
        lat, lon = float(lat_s), float(lon_s)
    except ValueError:
        return False
    return -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0


def hoso_danh_tinh_co_ban(L, flag):
    """Ô 2 · Danh tính cơ bản: bắt tên dạng Ho_Ten và chuỗi GPS có kèm tọa độ số."""
    for r in L["manifest"]:
        ten_file = r["file"].strip()
        ghi_chu = r.get("ghi_chu", "").strip()

        for cot, text in (("file", ten_file), ("ghi_chu", ghi_chu)):
            if not text:
                continue
            m_ten = RE_TEN_CO_BAN.search(text)
            if m_ten:
                flag("hoso", ten_file, cot, "danh_tinh_ten", "cao", "Ô 2",
                     f"lộ tên dạng Ho_Ten trong {cot}: '{m_ten.group(0)}'")
            m_gps = RE_GPS_CO_BAN.search(text)
            if m_gps and _la_toa_do_hop_le(m_gps.group(1), m_gps.group(2)):
                flag("hoso", ten_file, cot, "danh_tinh_gps", "cao", "Ô 2",
                     f"lộ tọa độ GPS trong {cot}: '{m_gps.group(0)}'")


def todo1_hoso_phieu(L, flag):
    """TODO-1 (Ô 2): Kiểm phiếu đồng ý cho dữ liệu thật (source=real).

    - Dữ liệu synthetic (source != real) không có người thật nên không cần phiếu.
    - consent_id không được trống, phải tồn tại trong phieu_dong_y.csv và khớp person_id.
    - Phiếu hợp lệ: đủ 6 ô tick = 1, nguoi_tick == nguoi_tham_gia, trang_thai == hieu_luc (khác da_rut).
    """
    phieu_map = L["phieu"]
    for r in L["manifest"]:
        if r.get("source", "").strip() != "real":
            continue
        ten_file = r["file"].strip()
        pid = r["person_id"].strip()
        cid = r.get("consent_id", "").strip()

        if not cid:
            flag("hoso", ten_file, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật ({pid}) thiếu mã phiếu consent_id")
            continue

        p = phieu_map.get(cid)
        if p is None:
            flag("hoso", ten_file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"mã phiếu {cid} không tồn tại trong phieu_dong_y.csv")
            continue

        phieu_pid = p.get("person_id", "").strip()
        if phieu_pid != pid:
            flag("hoso", ten_file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {phieu_pid}, không khớp {pid}")
            continue

        ly_do = []
        trang_thai = p.get("trang_thai", "").strip()
        if trang_thai == "da_rut":
            ly_do.append("phiếu đã rút đồng ý (da_rut)")
        elif trang_thai != "hieu_luc":
            ly_do.append(f"trạng thái không hợp lệ ({trang_thai})")

        nguoi_tick = p.get("nguoi_tick", "").strip()
        if nguoi_tick != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={nguoi_tick} (không tự nguyện)")

        thieu_o = [o for o in O_TICK_PHIEU if p.get(o, "").strip() != "1"]
        if thieu_o:
            ly_do.append("thiếu ô tick: " + ",".join(thieu_o))

        if ly_do:
            flag("hoso", ten_file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({pid}): " + "; ".join(ly_do))


def todo2_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1, Ô 3): Kiểm chia tập và ma trận phủ dữ liệu thật.

    a) chia_tap.csv: synthetic không được nằm ở tập test; cùng person_id không được ở nhiều tập.
    b) Ma trận phủ: đếm clip THẬT (source=real) theo (phu_kien từ nguoi_tham_gia.csv, light);
       báo mọi ô < muc_tieu.json["muc_tieu_moi_o"] (kể cả ô có 0 clip).
    """
    chia_tap = L["chia_tap"]
    nguoi = L["nguoi"]
    muc_tieu = L["muc_tieu"]

    tap_theo_nguoi = defaultdict(set)
    dem_ma_tran = Counter()

    for r in L["manifest"]:
        ten_file = r["file"].strip()
        pid = r["person_id"].strip()
        src = r.get("source", "").strip()
        split = chia_tap.get(ten_file, "").strip()

        if src != "real":
            if split == "test":
                flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                     f"dữ liệu {src} nằm ở tập test")
            continue

        if pid and split:
            tap_theo_nguoi[pid].add(split)

        thong_tin = nguoi.get(pid)
        if thong_tin:
            pk = thong_tin.get("phu_kien", "").strip()
            lt = r.get("light", "").strip()
            if pk and lt:
                dem_ma_tran[(pk, lt)] += 1

    for pid, splits in sorted(tap_theo_nguoi.items()):
        if len(splits) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở cả {', '.join(sorted(splits))}")

    nguong = int(muc_tieu["muc_tieu_moi_o"])
    for pk in muc_tieu["hang"]:
        for lt in muc_tieu["cot"]:
            so_clip = dem_ma_tran[(pk, lt)]
            if so_clip < nguong:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lt}: {so_clip} clip thật < mục tiêu {nguong}")


def tuychon_danh_tinh_nang_cao(L, flag):
    """(+) Danh tính nâng cao (Ô 2): tên chữ thường (họ VN), tọa độ không kèm chữ GPS, biển số xe.

    Không cờ nhầm 'GPS tắt' và tránh cờ trùng các ca đã được hoso_danh_tinh_co_ban bắt.
    """
    for r in L["manifest"]:
        ten_file = r["file"].strip()
        ghi_chu = r.get("ghi_chu", "").strip()

        # 1. Kiểm trên tên file (bỏ đuôi mở rộng khi tìm họ tên)
        if ten_file:
            stem = ten_file.rsplit(".", 1)[0]
            if not RE_TEN_CO_BAN.search(ten_file):
                m_ten = RE_TEN_NANG_CAO_FILE.search(stem)
                if m_ten:
                    flag("hoso", ten_file, "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                         f"lộ tên chữ thường trong file: '{m_ten.group(0)}'")
            m_bs = RE_BIEN_SO.search(ten_file)
            if m_bs:
                flag("hoso", ten_file, "file", "danh_tinh_bien_so", "cao", "Ô 2",
                     f"lộ biển số xe trong file: '{m_bs.group(0)}'")

        # 2. Kiểm trên ghi chú
        if ghi_chu:
            if not RE_TEN_CO_BAN.search(ghi_chu):
                m_ten = RE_TEN_NANG_CAO_GHI_CHU.search(ghi_chu)
                if m_ten:
                    flag("hoso", ten_file, "ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                         f"lộ tên trong ghi_chu: '{m_ten.group(0)}'")
            if not RE_GPS_CO_BAN.search(ghi_chu):
                for m_td in RE_TOA_DO_THO.finditer(ghi_chu):
                    if _la_toa_do_hop_le(m_td.group(1), m_td.group(2)):
                        flag("hoso", ten_file, "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                             f"lộ tọa độ không kèm chữ GPS trong ghi_chu: '{m_td.group(0)}'")
                        break
            m_bs = RE_BIEN_SO.search(ghi_chu)
            if m_bs:
                flag("hoso", ten_file, "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2",
                     f"lộ biển số xe trong ghi_chu: '{m_bs.group(0)}'")

