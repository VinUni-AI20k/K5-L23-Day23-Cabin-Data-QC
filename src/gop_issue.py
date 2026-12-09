"""Gộp CSV đã kiểm; soát tối thiểu 20 cờ và đủ OMS cao của report hiện tại.

python src/gop_issue.py ket-qua/issue_quang.csv ket-qua/issue_huong.csv --report ket-qua/report_CAB-B01.csv --out ket-qua/issue_list.csv
Không tạo quyết định kiểm tay từ cờ máy. Thoát 1 nếu hồ sơ còn thiếu.
Ngoài đủ 20 issue và OMS cao, phải có mẫu mỗi phần có cờ trong report.
"""
import argparse
import csv
from pathlib import Path

COT = "ma_issue,phan,doi_tuong,vi_tri,anh_cat_hoac_toa_do,bai_phien_ban_dieu_khoan,quyet_dinh,viec_can_lam,nguoi_xu_ly,quy_tac_script,ghi_chu".split(",")


def doc(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def khoa(r):
    vi_tri = r["vi_tri"].strip()
    if vi_tri.startswith("ann="):
        vi_tri = "ann=" + ";".join(sorted(set(vi_tri[4:].split(";")), key=int))
    return (r["phan"], r["doi_tuong"], vi_tri, r.get("quy_tac_script", r.get("quy_tac", "")))


def gop(bangs, report):
    merged = {}
    report_keys = {khoa(r) for r in report}
    for bang in bangs:
        for r in bang:
            if any(not r.get(c, "").strip() for c in COT if c not in ("ma_issue", "ghi_chu")):
                raise ValueError("Issue thiếu trường bắt buộc: " + str(r))
            if r["quyet_dinh"] not in ("loi_that", "hop_le", "co_nham"):
                raise ValueError("Quyết định chưa xác nhận: " + r["quyet_dinh"])
            k = khoa(r)
            if k not in report_keys:
                raise ValueError("Issue không có trong report hiện tại: " + str(k))
            if k in merged and any(merged[k][c] != r[c] for c in COT if c != "ma_issue"):
                raise ValueError("Hai bản kiểm khác nhau cho cùng cờ; cần đối chiếu: " + str(k))
            merged[k] = r
    out = [{**r, "ma_issue": f"I-{i:03d}"} for i, r in enumerate(merged.values(), 1)]
    missing = [r for r in report if r["phan"] == "oms" and r["muc"] == "cao" and khoa(r) not in merged]
    return out, missing


def phan_chua_kiem(rows, report):
    return sorted({r["phan"] for r in report} - {r["phan"] for r in rows})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--report", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    report = doc(a.report)
    rows, missing = gop([doc(p) for p in a.inputs], report)
    thieu_phan = phan_chua_kiem(rows, report)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COT)
        w.writeheader()
        w.writerows(rows)
    print(f"Đã gộp {len(rows)} issue riêng biệt -> {a.out}")
    if len(rows) < 20:
        print(f"Còn thiếu {20 - len(rows)} issue để đủ 20")
    for r in missing:
        print("CHƯA KIỂM OMS CAO:", r["doi_tuong"], r["vi_tri"], r["quy_tac"])
    for phan in thieu_phan:
        print("CHƯA CÓ MẪU XÁC NHẬN:", phan)
    raise SystemExit(1 if missing or thieu_phan or len(rows) < 20 else 0)


if __name__ == "__main__":
    main()
