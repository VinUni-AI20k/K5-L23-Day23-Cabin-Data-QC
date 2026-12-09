# Nhờ trợ lý AI viết quy tắc kiểm — Nhóm T012 (Day 23)

- Người phụ trách: **Nguyễn Trường Giang** (`2A202603073`)
- Người kiểm chéo: **Lê Tuấn Khôi** (`2A202603024`)
- Phạm vi áp dụng: Phần Hồ sơ (`hoso`) trong `src/kiem_cabin.py` — quy tắc chính **TODO-1 (`todo1_hoso_phieu`)** và quy tắc mở rộng điểm cộng **Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`)**.
- Quy tắc an toàn dữ liệu: chỉ cung cấp schema bảng, mã quy tắc và các dòng giả lập ẩn danh; **tuyệt đối không dán ảnh mặt, video hay thông tin cá nhân thật** vào trợ lý AI.

---

## Phần A · Quy tắc chính: Kiểm phiếu đồng ý (`todo1_hoso_phieu` — TODO-1, Ô 2)

### Prompt 4 phần đã gửi trợ lý AI

1. **Dữ liệu vào**:
   - Biến `L` đã nạp sẵn trong `src/kiem_cabin.py` gồm:
     - `L["manifest"]`: danh sách dict từ `hoso/manifest.csv`, các cột `file, person_id, scenario, camera, light, source, consent_id, ghi_chu` (`source` nhận giá trị `real` hoặc `synth`).
     - `L["phieu"]`: dict ánh xạ `consent_id -> row` từ `hoso/phieu_dong_y.csv`, các cột `consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai, ngay_rut` (6 ô tick có giá trị `"1"` là đã tick, `"0"` là chưa tick; `nguoi_tick` hợp lệ là `"nguoi_tham_gia"`; `trang_thai` hợp lệ là `"hieu_luc"`, rút đồng ý là `"da_rut"`).
2. **Quy tắc** (chép nguyên từ guideline Ô 2 Day 23 và `docs/ma-quy-tac.md`, không tự suy đoán):
   - Chỉ kiểm tra các dòng có `source == "real"`. Dữ liệu `source == "synth"` không có người thật nên **không cần phiếu đồng ý**, bỏ qua để không tạo cờ nhầm.
   - Nếu `consent_id` trống -> gọi `flag("hoso", file, "consent_id", "thieu_phieu", "cao", "Ô 2", chi_tiet)`.
   - Nếu `consent_id` không có trong `L["phieu"]` -> gọi `flag(..., "phieu_khong_ton_tai", "cao", "Ô 2", chi_tiet)`.
   - Nếu `phieu["person_id"] != row["person_id"]` -> gọi `flag(..., "phieu_sai_nguoi", "cao", "Ô 2", chi_tiet)`.
   - Phiếu hợp lệ phải đồng thời thỏa: `trang_thai == "hieu_luc"`, cả 6 ô (`muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi`) đều bằng `"1"`, và `nguoi_tick == "nguoi_tham_gia"`. Nếu vi phạm bất kỳ điều kiện nào -> gom lý do và gọi 1 lần `flag(..., "phieu_khong_hop_le", "cao", "Ô 2", chi_tiet)`.
3. **Kết quả ra**:
   - Ghi cờ vào danh sách `FLAGS` qua hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` có sẵn trong `src/kiem_cabin.py` để xuất ra `ket-qua/report_CAB-B01.csv`.
   - `doi_tuong` là tên `file` trong `manifest.csv`, `vi_tri` là `"consent_id"`.
4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (không cài thêm thư viện ngoài); không đọc ảnh/video; không sửa trực tiếp dữ liệu CSV gốc; xử lý an toàn khoảng trắng thừa bằng `.strip()` và `.get()`; bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()` sau khi hoàn thành TODO-1.

### Thử trước khi tin — Bộ kiểm thử 5 ca SAI cố ý và 5 ca ĐÚNG hợp lệ

Kiểm thử tự động được lưu và chạy lại được bằng lệnh:
```sh
python -m unittest tests.test_hoso_qc -v
```

#### 1. Bộ 5 ca SAI cố ý (`Todo1PhieuDongYTest.test_5_ca_sai_co_y_ra_du_5_co`)

| STT | Dữ liệu thử giả danh (manifest + phieu) | Kỳ vọng (`quy_tac`, `vi_tri`) | Kết quả script |
|---:|---|---|---|
| 1 | `demo_01.mp4`, `P100`, `source=real`, `consent_id=""` | `thieu_phieu`, `consent_id` | Ra 1 cờ `thieu_phieu` (ĐẠT) |
| 2 | `demo_02.mp4`, `P100`, `source=real`, `consent_id="C999"` (không tồn tại) | `phieu_khong_ton_tai`, `consent_id` | Ra 1 cờ `phieu_khong_ton_tai` (ĐẠT) |
| 3 | `demo_03.mp4`, `P105`, `source=real`, `consent_id="C101"` (`C101` của `P101`) | `phieu_sai_nguoi`, `consent_id` | Ra 1 cờ `phieu_sai_nguoi` (ĐẠT) |
| 4 | `demo_04.mp4`, `P102`, `source=real`, `consent_id="C102"` (`trang_thai=da_rut`) | `phieu_khong_hop_le`, `consent_id` | Ra 1 cờ `phieu_khong_hop_le` (ĐẠT) |
| 5 | `demo_05.mp4`, `P103`, `source=real`, `consent_id="C103"` (`lien_he=0`) | `phieu_khong_hop_le`, `consent_id` | Ra 1 cờ `phieu_khong_hop_le` (ĐẠT) |

- **Tổng kết bộ SAI**: **5/5 cờ** (kiểm thêm ca thứ 6 `demo_06.mp4` có `nguoi_tick=nhan_vien` cũng ra đúng 1 cờ `phieu_khong_hop_le`).

#### 2. Bộ 5 ca ĐÚNG hợp lệ (`Todo1PhieuDongYTest.test_5_ca_dung_hop_le_ra_0_co`)

| STT | Dữ liệu thử giả danh (manifest + phieu) | Lý do hợp lệ | Kết quả script |
|---:|---|---|---|
| 1 | `ok_01.mp4`, `P201`, `source=real`, `consent_id="C201"` (đủ 6 ô `1`, `nguoi_tham_gia`, `hieu_luc`) | Clip thật đủ phiếu hợp lệ | 0 cờ (ĐẠT) |
| 2 | `ok_02.mp4`, `P201`, `source=real`, `consent_id="C201"` | Nhiều clip cùng một người dùng chung phiếu hợp lệ | 0 cờ (ĐẠT) |
| 3 | `ok_03.mp4`, `P202`, `source=real`, `consent_id="C202"` | Clip thật của người khác có phiếu riêng hợp lệ | 0 cờ (ĐẠT) |
| 4 | `syn_ok_01.png`, `SYN-0001`, `source=synth`, `consent_id=""` | Synthetic không có người thật nên không cần phiếu | 0 cờ (ĐẠT) |
| 5 | `syn_ok_02.png`, `SYN-0002`, `source=synth`, `consent_id=""` | Synthetic thứ hai không có phiếu | 0 cờ (ĐẠT) |

- **Tổng kết bộ ĐÚNG**: **0/5 cờ** (không có cờ nhầm).

### Những chỗ nhóm phải rà soát và chỉnh sửa sau khi AI gợi ý code

1. **Bỏ lời gọi checker cũ trong `main()`**: bản mẫu vẫn gọi `hoso_thieu_phieu_co_ban(L)`, khiến toàn bộ dòng `synth` (21 dòng ở `CAB-L01`, 54 dòng ở `CAB-B01`) bị cờ nhầm `thieu_phieu` dù `todo1_hoso_phieu` đã lọc `source == "real"`. Nhóm đã gỡ `hoso_thieu_phieu_co_ban` khỏi vòng lặp trong `main()`.
2. **Gom nhiều lỗi trên cùng một phiếu thành 1 cờ `phieu_khong_hop_le`**: tránh phát nhiều cờ chồng nhau trên cùng một `file` khi phiếu vừa `da_rut` vừa thiếu ô tick, nhưng vẫn in đủ các lý do trong `chi_tiet` để người kiểm đọc nhanh.
3. **Chặn phát cờ dư khi đã `phieu_sai_nguoi`**: sau khi bắt `phieu_sai_nguoi`, dùng `continue` để không kiểm tiếp trạng thái của phiếu vốn thuộc về người khác.
4. **Kiểm chứng trên lô luyện `CAB-L01`**: đạt **100% recall** trên toàn bộ lỗi phiếu (`thieu_phieu` 1/1, `phieu_da_rut` 1/1, `phieu_thieu_muc` 1/1) và **0 cờ nhầm** trên 21 ảnh synthetic (`CAB-L01-039`).

---

## Phần B · Quy tắc mở rộng (+ điểm cộng): Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`)

### Prompt 4 phần tóm tắt

1. **Dữ liệu vào**: `L["manifest"]` với 2 cột văn bản `file` và `ghi_chu`.
2. **Quy tắc** (theo `docs/ma-quy-tac.md` và mô tả `tuychon_danh_tinh_nang_cao` trong `src/kiem_cabin.py`):
   - Bắt tên dạng `Ho_Ten` (`danh_tinh_ten`) và tên tiếng Việt chữ thường có họ phổ biến phân tách bằng `.` / `_` / `-` như `tran.thi.binh_...` (`danh_tinh_ten_nang_cao`).
   - Bắt cặp tọa độ kinh/vĩ độ hợp lệ (`lat` trong `[-90, 90]`, `lon` trong `[-180, 180]`, ít nhất 3 chữ số thập phân): nếu có chữ `GPS`/`gps` -> `danh_tinh_gps`, nếu không có chữ `GPS` -> `danh_tinh_gps_nang_cao`. **Không cờ** các ghi chú chỉ chứa chữ `GPS` nhưng không có tọa độ như `"GPS tắt"` hay `"GPS tắt khi thu"`.
   - Bắt biển số xe Việt Nam dạng `30A-512.34` -> `danh_tinh_bien_so`.
3. **Kết quả ra**: gọi `flag("hoso", file, cot, quy_tac, "cao", "Ô 2", chi_tiet)` với `vi_tri` chỉ đích danh cột `file` hoặc `ghi_chu`; thay thế lời gọi `hoso_danh_tinh_co_ban` trong `main()` để không còn báo nhầm bẫy `"GPS tắt"`.
4. **Ràng buộc**: chỉ dùng thư viện chuẩn `re`, `os`; tách phần đuôi tệp (`.mp4`, `.png`) trước khi khớp regex trên cột `file` để tránh khớp nhầm đuôi mở rộng.

### Kết quả thử 5 ca SAI và 5 ca ĐÚNG đối chứng (`DanhTinhNangCaoTest`)

- **5 ca SAI cố ý -> 5/5 cờ**:
  1. `Nguyen_Van_An_dms01.mp4` -> `danh_tinh_ten` (`file`)
  2. `tran.thi.binh_dms03.mp4` -> `danh_tinh_ten_nang_cao` (`file`)
  3. `cab_001.mp4`, `ghi_chu="GPS 21.0285,105.8542 bãi thử"` -> `danh_tinh_gps` (`ghi_chu`)
  4. `cab_002.mp4`, `ghi_chu="bãi thử 21.0131, 105.7768"` -> `danh_tinh_gps_nang_cao` (`ghi_chu`)
  5. `cab_003.mp4`, `ghi_chu="xe 30A-512.34, cửa trái"` -> `danh_tinh_bien_so` (`ghi_chu`)
- **5 ca ĐÚNG đối chứng -> 0/5 cờ**:
  1. `cab_2019.mp4`, `ghi_chu="GPS tắt khi thu"` -> 0 cờ (loại được bẫy `gps_bay`)
  2. `cab_2020.mp4`, `ghi_chu="GPS tắt"` -> 0 cờ (khớp `CAB-L01-032` không báo nhầm)
  3. `cab_2021.mp4`, `ghi_chu="phiếu gửi sau"` -> 0 cờ
  4. `syn_0001.png`, `ghi_chu="ho_tro_do_sang v1.2, 2.3"` -> 0 cờ (không nhầm `ho_tro`/`do_sang` với họ người hay số phiên bản `1.2, 2.3` với tọa độ GPS)
  5. `P014_dms02.mp4`, `ghi_chu="xe thử nghiệm số 02"` -> 0 cờ
- **Kết quả thực tế trên `CAB-B01`**: tìm ra đủ **5/5 lỗi danh tính** (`Nguyen_Van_An_ngap.mp4`, `tran.thi.binh_dms03.mp4`, `cab_2252.mp4`, `cab_2078.mp4`, `cab_2276.mp4`) và **0 cờ nhầm** trên `cab_2019.mp4` (`"GPS tắt khi thu"`).
- **Giới hạn đã biết**:
  - Regex dựa trên danh sách họ/tên đệm Việt Nam phổ biến và mẫu ngăn cách `.`/`_`/`-`, nên có thể bỏ lọt tên viết liền không dấu ngăn cách (ví dụ `tranbinh01.mp4`), tên nước ngoài chữ thường, hoặc họ hiếm không có trong danh sách.
  - Biển số xe viết thiếu dấu gạch ngang/chấm (ví dụ `30A51234`) hoặc tọa độ ghi theo độ-phút-giây (`21°01'N`) sẽ cần mở rộng biểu thức chính quy.
  - Script chỉ quét văn bản metadata (`manifest.csv`), không đọc EXIF bên trong tệp video/ảnh hay nội dung chữ xuất hiện trong khung hình.
