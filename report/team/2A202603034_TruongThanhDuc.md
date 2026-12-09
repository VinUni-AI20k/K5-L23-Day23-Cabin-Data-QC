# Báo cáo cá nhân · Day 23

- MSSV: `2A202603034`
- Họ và tên: Trương Thành Đức
- Tên nhóm: Nhóm 11 · K5-L2 (TV1)

## Phần việc và bằng chứng

1. **Thiết kế và hoàn thiện kiểm tra QC mảng Hồ sơ (`src/qc_hoso.py`, tích hợp vào `src/kiem_cabin.py`)**:
   - **`TODO-1` (`todo1_hoso_phieu`)** và bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`: kiểm phiếu đồng ý chỉ cho dữ liệu thật (`source == "real"`), phát hiện đủ `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi` và `phieu_khong_hop_le` (`da_rut`, `nguoi_tick != nguoi_tham_gia`, thiếu 1 trong 6 ô tick).
   - **`TODO-2` (`todo2_hoso_chia_tap_ma_tran`)**: phát hiện dữ liệu `synth` lọt vào tập `test` (`synth_trong_test`), người tham gia xuất hiện ở nhiều tập (`ro_ri_nguoi`), và ô thiếu dữ liệu thật trong ma trận phủ `phu_kien × light` (`o_thieu`, duyệt đủ `hang × cot` để bắt cả ô có `0` clip).
   - **Danh tính cơ bản & Điểm cộng nâng cao (`hoso_danh_tinh_co_ban`, `tuychon_danh_tinh_nang_cao`)**: sửa bẫy `"GPS tắt"` ở phần cơ bản và bổ sung phát hiện tên chữ thường theo họ Việt Nam (`danh_tinh_ten_nang_cao`), tọa độ không kèm chữ GPS (`danh_tinh_gps_nang_cao`) và biển số xe (`danh_tinh_bien_so`).
2. **Kiểm thử tự động (`tests/test_qc_hoso.py`) và đối chiếu trên 2 lô dữ liệu**:
   - Đạt **11/11 lỗi mảng `hoso` (100% recall, 100% precision, 0 cờ nhầm)** trên `luyen/CAB-L01` qua `src/cham_report.py`.
   - Phát hiện **29 cờ Hồ sơ** trên `lo/CAB-B01` (vượt qua bẫy `cab_2019.mp4` `"GPS tắt khi thu"` và 54 ảnh `synth` không cần phiếu), đã đối chiếu trực tiếp từng bảng trong `lo/CAB-B01/hoso/` và ghi 10 issue đại diện (`I-001` đến `I-010`) vào `ket-qua/issue_list.csv`.
3. **Hoàn thiện quy tắc nhờ AI (`ket-qua/prompt_ai.md`) và hồ sơ phân công (`TEAM.md`, `PHAN_VIEC.md`)**:
   - Viết đủ prompt 4 phần bám guideline (chỉ dùng dữ liệu giả danh hóa), chạy chứng minh bộ thử **5 ca SAI → 5/5 cờ** và **5 ca ĐÚNG → 0/5 cờ** (`test_prompt_ai_5_sai_5_dung`), đồng thời phân tích 3 lỗi phải sửa từ code AI.

## Điều rút ra

1. **Một cờ cần kiểm tay và đối chiếu bảng gốc (`I-005` / `I-007` và ca đối chứng `cab_2019.mp4`)**:
   - Trong `lo/CAB-B01/hoso/manifest.csv`, dòng `cab_2019.mp4` có ghi chú `"GPS tắt khi thu"` — nếu dùng regex ngây thơ tìm chữ `"GPS"` sẽ báo nhầm, dù thực tế không hề có tọa độ số; khi kiểm tay và nâng điều kiện đòi cặp tọa độ số hợp lệ thì loại bỏ hoàn toàn cờ nhầm này.
   - Ngược lại, `cab_2033.mp4` (`"phiếu gửi sau"`) và `cab_2275.mp4` (`"đã đồng ý miệng"`) tuy có ghi chú đồng ý nhưng cột `consent_id` trống — theo guideline Ô 2 không được công nhận đồng ý miệng/hứa gửi sau, nên quyết định là `loi_that` và **tạm giữ clip** cho tới khi có phiếu hợp lệ. Với `C021` (`P021`, `trang_thai=da_rut`), phải đối chiếu sang `manifest.csv` để xóa trọn bộ cả 5 clip liên quan và báo team model.
2. **Lỗi script có thể bỏ lọt và hướng xử lý**:
   - Quy tắc danh tính bằng regex vẫn có thể bỏ lọt tên thật dạng 1 âm tiết, họ hiếm ngoài danh sách 30 họ VN phổ biến hoặc viết liền không dấu ngăn cách (`tranthibinh.mp4`). Ngoài ra, ma trận phủ `o_thieu` hiện đếm tất cả dòng `source == "real"` trong manifest; sau khi loại bỏ các clip không hợp lệ về đồng ý (`C021` `da_rut`, `C026`, `C045`, `cab_2033`, `cab_2275`), số clip thật sử dụng được ở một số ô có thể còn thấp hơn nữa — do đó cần chạy lại kiểm tra ma trận phủ một lần nữa sau bước làm sạch dữ liệu trước khi chốt `Release`.

