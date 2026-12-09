# Báo cáo cá nhân · Day 23

- MSSV: 2A202603244
- Họ và tên: Hoàng Sỹ Khiêm
- Tên nhóm: SongDai (K5-L2)

## Phần việc và bằng chứng

- **Setup repo & kiến trúc 4 module**: Fork/đổi tên repo chuẩn `K5-L2-DAY23-SongDai-CabinDataQC`, khởi tạo `TEAM.md` và tách khung 4 mô-đun (`src/qc_hoso.py`, `src/qc_dms.py`, `src/qc_bai3.py`, `src/qc_oms.py`) nối vào `src/kiem_cabin.py` để 4 thành viên làm song song không xung đột Git.
- **Code phần Hồ sơ (`src/qc_hoso.py`)**:
  - `TODO-1` (`todo1_hoso_phieu`): kiểm phiếu đồng ý chỉ cho `source=real` (không cờ nhầm `synth`), kiểm đủ 6 ô tick, `nguoi_tick == nguoi_tham_gia`, `trang_thai != da_rut`, đúng `person_id`, và bỏ checker `hoso_thieu_phieu_co_ban` trong `main()`.
  - `TODO-2` (`todo2_hoso_chia_tap_ma_tran`): kiểm `synth_trong_test`, `ro_ri_nguoi` (cùng `person_id` ở cả train/test) và `o_thieu` theo `muc_tieu.json`.
  - Điểm cộng (`tuychon_danh_tinh_nang_cao`) & cải tiến `hoso_danh_tinh_co_ban`: bắt thêm tên viết thường (`danh_tinh_ten_nang_cao`), toạ độ không có chữ GPS (`danh_tinh_gps_nang_cao`), biển số xe (`danh_tinh_bien_so`), đồng thời loại bỏ cờ nhầm `GPS tắt`.
- **Tích hợp & kiểm thử**: Merge cả 3 nhánh của nhóm (`NguyenDucAnh`, `Tiny`, `HoangBaDat`), chạy `tests/test_qc.py` (8/8 PASS), chấm `luyen/CAB-L01` đạt **Precision 100%, Recall 100% (26/26 — 40/40 điểm bắt buộc)** và **5/5 điểm cộng**, sau đó sinh `ket-qua/report_CAB-B01.csv` (182 cờ).
- **QC tay phần Hồ sơ**: Xác nhận và ghi 10 issue đại diện (`I-A01` đến `I-A10`) trong `ket-qua/issue_list.csv` kèm tên bảng, khóa dòng và cột.

## Điều rút ra

- **Cờ cần kiểm tay & tránh cờ nhầm**: Ở bản gốc, hai quy tắc `hoso_thieu_phieu_co_ban` và `hoso_danh_tinh_co_ban` tạo ra 22 cờ nhầm trên lô luyện (21 dòng synthetic không cần phiếu và 1 dòng ghi chú `GPS tắt` không có toạ độ). Phải đọc kỹ bảng `manifest.csv` (chú ý cột `source` dùng giá trị `synth` chứ không phải `synthetic`) và kiểm chứng điều kiện toạ độ thực sự mới giữ được precision 100%.
- **Lỗi có thể bỏ lọt ở phần Hồ sơ**: Các quy tắc regex danh tính vẫn có thể bỏ lọt tên người viết không theo họ phổ biến, tên viết tắt/nickname hoặc thông tin nhạy cảm ghi bằng tiếng Việt tự do trong `ghi_chu`; vì vậy vẫn cần soát mẫu ngẫu nhiên cột `ghi_chu` và rà lại toàn bộ `phieu_dong_y.csv` trước khi chốt Release/Hold/Rework.
