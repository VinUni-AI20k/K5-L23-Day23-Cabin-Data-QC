# Báo cáo cá nhân · Day 23

- MSSV: 2A202603073
- Họ và tên: Nguyễn Trường Giang
- Tên nhóm: T012 (K5 · L2A)

## Phần việc và bằng chứng

Theo phân công trong `TEAM.md` (người kiểm chéo: Lê Tuấn Khôi), tôi phụ trách hoàn thiện toàn bộ phần kiểm tra **Hồ sơ (`hoso`)** gồm TODO-1, TODO-2, quy tắc điểm cộng Danh tính nâng cao, lập tài liệu prompt AI, xác nhận toàn bộ cờ `hoso` trên lô `CAB-B01`, và soát cấu trúc hồ sơ nộp của fork:

1. **Triển khai mã nguồn (`src/kiem_cabin.py`)**:
   - **TODO-1 (`todo1_hoso_phieu`)**: kiểm tra phiếu đồng ý cho riêng các dòng `source=real` (bỏ qua dữ liệu `synth` để không phát cờ nhầm); bắt đủ 4 mã quy tắc theo `docs/ma-quy-tac.md`: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi` và `phieu_khong_hop_le` (phiếu `da_rut`, thiếu bất kỳ ô nào trong 6 ô tick `muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi`, hoặc `nguoi_tick != nguoi_tham_gia`). Đã bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`.
   - **TODO-2 (`todo2_hoso_chia_tap_ma_tran`)**: kiểm tra `synth_trong_test` (ảnh synthetic lọt vào `test`), `ro_ri_nguoi` (một `person_id` xuất hiện ở cả `train` và `test`), và `o_thieu` trên ma trận phủ `(phu_kien × light)` đếm riêng theo clip thật (`source=real`) so với `muc_tieu.json["muc_tieu_moi_o"]`.
   - **Quy tắc mở rộng (+ điểm cộng) — Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`)**: thay thế `hoso_danh_tinh_co_ban` trong `main()` để bắt cả tên `Ho_Ten` (`danh_tinh_ten`), tên tiếng Việt chữ thường như `tran.thi.binh_...` (`danh_tinh_ten_nang_cao`), cặp tọa độ có hoặc không có chữ `GPS` (`danh_tinh_gps`, `danh_tinh_gps_nang_cao`), biển số xe (`danh_tinh_bien_so`), đồng thời **không báo nhầm** các ghi chú chỉ có chữ `GPS` nhưng không chứa tọa độ (`"GPS tắt"`, `"GPS tắt khi thu"`).
2. **Kiểm chứng tự động (`tests/test_hoso_qc.py` & lô luyện `CAB-L01`)**:
   - Viết 6 test case đơn vị và hồi quy (`python -m unittest discover -s tests -v`: 14/14 test đạt).
   - Chấm thử trên `luyen/CAB-L01`: phần `hoso` đạt **11/11 lỗi (recall 100%, precision 100%)**, **0 cờ nhầm** trên cả 21 dòng synthetic (`CAB-L01-039`) lẫn ca bẫy `"GPS tắt"` (`CAB-L01-032`). Tổng lô luyện tăng từ `precision 26.7%, recall 30.8% (0/40)` lên `precision 100.0%, recall 61.5% (25/40)` ngay cả trước khi ghép TODO-3..TODO-7.
3. **Quét và xác nhận thủ công toàn bộ cờ `hoso` trên `lo/CAB-B01`**:
   - Xuất báo cáo hiện tại ra `ket-qua/report_CAB-B01.csv` (29 cờ `hoso` trong tổng 34 cờ hiện có) và đối chiếu từng dòng với `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`, `muc_tieu.json`.
   - Ghi nhận **18 issue hồ sơ đã xác nhận (`I-001` đến `I-018`)** trong `ket-qua/issue_list.csv`:
     - 5 lỗi danh tính: `Nguyen_Van_An_ngap.mp4`, `tran.thi.binh_dms03.mp4`, `cab_2252.mp4`, `cab_2078.mp4`, `cab_2276.mp4` (đã xác nhận `cab_2019.mp4` với `"GPS tắt khi thu"` là hợp lệ, không cờ nhầm).
     - 6 nhóm lỗi phiếu (17 clip bị ảnh hưởng): 2 clip thiếu phiếu (`cab_2033.mp4`, `cab_2275.mp4`), 1 clip sai người (`cab_2094.mp4` — P002 gắn C001 của P001), 3 phiếu không hợp lệ (`C021` `da_rut` 5 clip, `C026` thiếu ô `rut_lai` 5 clip, `C045` `nguoi_tick=nhan_vien` 4 clip).
     - 4 lỗi chia tập: 3 ảnh synthetic trong tập `test` (`syn_0001.png`–`syn_0003.png`) và 1 người rò rỉ giữa `train`/`test` (`P002`: 1 clip ở `train`, 5 clip ở `test`).
     - 3 ô ma trận thiếu phủ mục tiêu 10 clip thật: `khau_trang|dem_ir` (7/10), `khau_trang|nang_gat` (0/10 — điểm mù hoàn toàn), `khau_trang|ham` (8/10).
4. **Prompt AI và soát hồ sơ nộp**:
   - Hoàn thiện `ket-qua/prompt_ai.md` đủ 4 phần theo `mau/prompt_ai.md`, kèm kết quả thực nghiệm 5 ca sai cố ý (5/5 cờ) và 5 ca đúng hợp lệ (0/5 cờ) cho cả `todo1_hoso_phieu` và `tuychon_danh_tinh_nang_cao`, nêu rõ các chỗ đã chỉnh sau khi AI sinh mã và giới hạn của regex.
   - Cập nhật thông tin nhóm trên `TEAM.md` và lập `local/tu_cham_2A202603073.csv` để nộp riêng Ô 5 trên LMS.
   - **Kiểm chéo TODO-3 cho Lê Tuấn Khôi (`2A202603024`)**: rà soát PR #2 (`0155536`) trên `CAB-L01` và `CAB-B01`, phát hiện và sửa 3 lỗi cờ nhầm (sự kiện đảo `start > end` ở `cab_9003`/`cab_1002` gây `frame_thieu_su_kien`, sự kiện chớp mắt quá ngắn ở `cab_9004`/`cab_1005` gây `su_kien_vs_frame`, và sự kiện chồng lấn trùng lặp ở `cab_1007` gây `su_kien_vs_frame`), đưa Precision trên `CAB-L01` từ `90,5%` về lại `100,0%` (Recall `73,1%`, `33/40` điểm hiện tại), đồng thời bổ sung test hồi quy trong `tests/test_todo3.py` và đồng bộ lại `ket-qua/report_CAB-B01.csv`.
   - Danh mục cần soát lại trước hạn nộp sau khi đồng đội ghép phần việc: ghép TODO-4..TODO-7 vào `src/kiem_cabin.py`, chạy lại `ket-qua/report_CAB-B01.csv`, bổ sung đủ cờ OMS mức `cao` và mẫu DMS vào `ket-qua/issue_list.csv` (từ `I-019` trở đi), chốt Ô 4 trong `report/team/group_report.md` và thu đủ 5 báo cáo cá nhân trong `report/team/`.

## Điều rút ra

1. **Cờ cần kiểm tay và hiểu ngữ cảnh bảng**: ở `lo/CAB-B01`, hai người `P035` và `P039` đều có phiếu hợp lệ (`C035`, `C039`) cho 5 clip khác của mình, nhưng riêng `cab_2033.mp4` (`ghi_chu="phiếu gửi sau"`) và `cab_2275.mp4` (`ghi_chu="đã đồng ý miệng"`) lại để trống `consent_id`. Nếu xử lý vội bằng cách tự điền `C035`/`C039` theo `person_id`, ta sẽ vi phạm nguyên tắc Ô 2 vì chưa xác minh phạm vi/thời điểm ký phiếu có bao phủ buổi thu đó không. Cách xử lý đúng là giữ nguyên cờ `thieu_phieu`, tạm giữ 2 clip và xác minh trực tiếp chứng từ với điều phối viên hiện trường.
2. **Lỗi dễ bỏ lọt nếu kiểm tra hời hợt**: phiếu `C045` (`P045`) tick đủ cả 6/6 ô và ở trạng thái `hieu_luc`, nhưng cột `nguoi_tick` là `nhan_vien` thay vì `nguoi_tham_gia`. Nếu chỉ kiểm 6 ô tick và `trang_thai` mà bỏ qua `nguoi_tick`, cả 4 clip của `P045` sẽ lọt qua khâu QC dù vi phạm tính tự nguyện. Ngoài ra, bộ lọc regex danh tính vẫn có thể bỏ lọt tên viết liền không ký tự phân tách, chữ ký/thông tin định danh trên bảng tên trong khung hình hoặc EXIF nhúng bên trong tệp video — do đó cần kết hợp kiểm mẫu thủ công và xóa EXIF đầu vào trong pipeline thu thập.
