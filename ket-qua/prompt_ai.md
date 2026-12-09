# Quy tắc nhờ trợ lý AI viết — Kiểm tra phiếu đồng ý (`TODO-1`, Ô 2)

Người thực hiện: **Trương Thành Đức (`2A202603034`, TV1 · Nhóm 11 · K5-L2)**  
Mô-đun áp dụng: `src/qc_hoso.py` (`todo1_hoso_phieu`, gọi từ `src/kiem_cabin.py`).

> **Tuân thủ quy định bảo mật dữ liệu:** Chỉ cung cấp schema, tên cột và các dòng dữ liệu đã giả danh hóa; **không** dán ảnh mặt, video hay thông tin cá nhân thực vào trợ lý AI.

---

## 1. Prompt đủ 4 phần gửi trợ lý AI

### (1) Dữ liệu vào
- `hoso/manifest.csv`: các cột `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`. Giá trị cột `source` gồm `real` (người thật) và `synth` (dữ liệu mô phỏng). Ví dụ dữ liệu giả danh hóa:
  ```csv
  file,person_id,scenario,camera,light,source,consent_id,ghi_chu
  clip_001.mp4,P901,DMS-01,guong,ngay,real,C901,
  syn_001.png,SYN-901,OMS-05,tran,nang_xien,synth,,
  ```
- `hoso/phieu_dong_y.csv`: các cột `consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai, ngay_rut`. Ví dụ giả danh hóa:
  ```csv
  consent_id,person_id,phien_ban,muc_dich,du_lieu,thoi_han,rut_lai,lien_he,don_vi,nguoi_tick,trang_thai,ngay_rut
  C901,P901,v2,1,1,1,1,1,1,nguoi_tham_gia,hieu_luc,
  ```
- Dữ liệu đã được `nap_lo()` nạp sẵn vào dict `L`: `L["manifest"]` là list dict, `L["phieu"]` là dict ánh xạ `consent_id -> row`.

### (2) Quy tắc (chép từ guideline Day 23 · Ô 2 & `docs/ma-quy-tac.md`)
- Chỉ kiểm tra các dòng có `source == "real"`. Dữ liệu synthetic (`source != "real"`) không có người thật nên `consent_id` trống là **hợp lệ**, không được gắn cờ.
- Với mỗi dòng `source == "real"`, kiểm tra theo thứ tự ưu tiên (mỗi dòng báo tối đa 1 cờ theo nguyên nhân gốc):
  1. `consent_id` trống → mã `thieu_phieu`.
  2. `consent_id` không tồn tại trong `L["phieu"]` → mã `phieu_khong_ton_tai`.
  3. `person_id` trong phiếu khác `person_id` của dòng `manifest` → mã `phieu_sai_nguoi`.
  4. Phiếu không hợp lệ nếu vi phạm bất kỳ điều kiện nào sau đây → mã `phieu_khong_hop_le` (gom các lý do vào cùng 1 cờ):
     - `trang_thai == "da_rut"` (hoặc khác `"hieu_luc"`),
     - `nguoi_tick != "nguoi_tham_gia"` (nhân viên tick sẵn, không tự nguyện),
     - thiếu bất kỳ ô tick nào (`!= "1"`) trong 6 ô: `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`.

### (3) Kết quả ra
- Gọi hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để ghi vào `ket-qua/report_CAB-B01.csv`:
  - `phan = "hoso"`
  - `doi_tuong = r["file"]`
  - `vi_tri = "consent_id"`
  - `quy_tac` ∈ `{"thieu_phieu", "phieu_khong_ton_tai", "phieu_sai_nguoi", "phieu_khong_hop_le"}`
  - `muc = "cao"`, `bai = "Ô 2"`, `chi_tiet` ghi rõ mã phiếu, mã người và lý do lỗi.

### (4) Ràng buộc
- Chỉ dùng thư viện chuẩn Python; viết thành hàm `todo1_hoso_phieu(L, flag)` trong `src/qc_hoso.py` (không tạo circular import với `src/kiem_cabin.py`).
- Không đọc ảnh/video, không sửa dữ liệu đầu vào.
- Sau khi tích hợp vào `src/kiem_cabin.py`, bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`.

---

## 2. Bộ kiểm thử trước khi tin (5 ca SAI cố ý & 5 ca ĐÚNG)

Tất cả 10 ca thử (giả danh hóa) được chạy tự động bằng unit test trong `tests/test_qc_hoso.py` (`test_prompt_ai_5_sai_5_dung`) với lệnh:
```sh
python -m unittest tests.test_qc_hoso.HosoQCTest.test_prompt_ai_5_sai_5_dung -v
```

### Bộ A — 5 ca SAI cố ý (kỳ vọng: **5 cờ**)

| STT | Tệp (`file`) | `person_id` | `source` | `consent_id` & trạng thái phiếu | Kỳ vọng `quy_tac` | Kết quả thực tế |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `clip_sai_01.mp4` | `P901` | `real` | `""` (trống, ghi chú `"đã đồng ý miệng"`) | `thieu_phieu` | **1 cờ** (`thieu_phieu`) |
| 2 | `clip_sai_02.mp4` | `P902` | `real` | `C999` (không tồn tại trong `phieu_dong_y.csv`) | `phieu_khong_ton_tai` | **1 cờ** (`phieu_khong_ton_tai`) |
| 3 | `clip_sai_03.mp4` | `P903` | `real` | `C901` (phiếu thuộc `P901`, sai người) | `phieu_sai_nguoi` | **1 cờ** (`phieu_sai_nguoi`) |
| 4 | `clip_sai_04.mp4` | `P904` | `real` | `C904` (`trang_thai="da_rut"`) | `phieu_khong_hop_le` | **1 cờ** (`phieu_khong_hop_le`) |
| 5 | `clip_sai_05.mp4` | `P905` | `real` | `C905` (`nguoi_tick="nhan_vien"`, `lien_he="0"`) | `phieu_khong_hop_le` | **1 cờ** (`phieu_khong_hop_le`) |

**Tổng bộ SAI:** **5 / 5 cờ** (đạt 100%, đúng mã quy tắc và đúng cột `vi_tri="consent_id"`).

### Bộ B — 5 ca ĐÚNG (kỳ vọng: **0 cờ**)

| STT | Tệp (`file`) | `person_id` | `source` | `consent_id` & trạng thái phiếu | Kỳ vọng | Kết quả thực tế |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `clip_dung_01.mp4` | `P901` | `real` | `C901` (đủ 6 ô tick `1`, `nguoi_tham_gia`, `hieu_luc`) | 0 cờ | **0 cờ** |
| 2 | `clip_dung_02.mp4` | `P901` | `real` | `C901` (nhiều clip thật dùng chung 1 phiếu hợp lệ) | 0 cờ | **0 cờ** |
| 3 | `clip_dung_03.mp4` | `P906` | `real` | `C906` (hợp lệ, có `ghi_chu="GPS tắt khi thu"`) | 0 cờ | **0 cờ** |
| 4 | `syn_dung_04.png` | `SYN-901` | `synth` | `""` (synthetic không cần phiếu) | 0 cờ | **0 cờ** |
| 5 | `syn_dung_05.png` | `SYN-902` | `synth` | `""` (synthetic không cần phiếu) | 0 cờ | **0 cờ** |

**Tổng bộ ĐÚNG:** **0 / 5 cờ** (0 cờ nhầm).

---

## 3. Những chỗ phải kiểm tra và sửa lại từ code AI viết

1. **Giá trị cột `source` bị AI đoán sai thành `"synthetic"`**: khi đọc thực tế `luyen/CAB-L01/hoso/manifest.csv` và `lo/CAB-B01/hoso/manifest.csv`, cột `source` ghi `"synth"` chứ không phải `"synthetic"`. Nhóm đã chuẩn hóa điều kiện thành `r.get("source", "").strip() != "real"` để tránh bỏ sót hoặc cờ nhầm dữ liệu mô phỏng.
2. **Tránh bắn nhiều cờ trùng cho cùng một dòng manifest**: phiên bản AI viết ban đầu dùng nhiều khối `if` độc lập nên một phiếu vừa `nguoi_tick="nhan_vien"` vừa thiếu ô `lien_he` bị bắn 2 cờ `phieu_khong_hop_le` trên cùng một tệp. Nhóm sửa lại dùng `continue` sau các lỗi ưu tiên cao hơn (`thieu_phieu` → `phieu_khong_ton_tai` → `phieu_sai_nguoi`) và gom toàn bộ lý do không hợp lệ vào danh sách `ly_do` để phát đúng **1 cờ** chứa đủ thông tin.
3. **Bỏ lời gọi checker thiếu phiếu cũ trong `src/kiem_cabin.py`**: AI chỉ viết hàm `todo1_hoso_phieu` mà không xóa `hoso_thieu_phieu_co_ban` khỏi vòng lặp trong `main()`, khiến toàn bộ 21 dòng synthetic của `CAB-L01` (và 54 dòng của `CAB-B01`) vẫn bị cờ nhầm. Nhóm đã gỡ `hoso_thieu_phieu_co_ban` khỏi `main()` và kiểm chứng lại trên `luyen/CAB-L01`: đạt **11/11 lỗi mảng `hoso` (100% recall, 100% precision, 0 cờ nhầm)**.

---

## 4. Ghi chú kiểm chứng & đối chứng cho nhóm Điểm cộng — Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`)

- **Kết quả tìm lỗi trên `lo/CAB-B01`**:
  - Danh tính cơ bản (đã sửa bẫy `"GPS tắt"`): `Nguyen_Van_An_ngap.mp4` (`danh_tinh_ten`), `cab_2252.mp4` (`danh_tinh_gps`: `"GPS 21.0285,105.8542 bãi thử"`).
  - Danh tính nâng cao: `tran.thi.binh_dms03.mp4` (`danh_tinh_ten_nang_cao`), `cab_2078.mp4` (`danh_tinh_gps_nang_cao`: `"bãi thử 21.0131, 105.7768"`), `cab_2276.mp4` (`danh_tinh_bien_so`: `"xe 30A-512.34, cửa trái"`).
- **Mẫu hợp lệ đối chứng (0 cờ nhầm)**: `cab_2019.mp4` (`"GPS tắt khi thu"` — có chữ `GPS` nhưng không có tọa độ), `cab_2033.mp4` (`"phiếu gửi sau"`), `cab_2275.mp4` (`"đã đồng ý miệng"`), `cab_1001.mp4`, `syn_0001.png`.
- **Giới hạn đã biết**: quy tắc regex không bắt được tên chỉ gồm 1 âm tiết (`anh_01.mp4`), họ hiếm ngoài danh sách 30 họ VN phổ biến, tên viết liền không ký tự phân tách (`tranthibinh.mp4`), hoặc tọa độ làm tròn còn 1–2 chữ số thập phân; cần kết hợp kiểm tay mẫu ngoài cờ khi nghiệm thu lô.

