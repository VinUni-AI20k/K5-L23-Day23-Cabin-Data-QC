# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202603270`
- **Họ và tên:** Hoàng Thuận Thiên
- **Tên nhóm:** SongDai (K5-L2 · Role B — DMS)

## Phần việc và bằng chứng

1. **Cài đặt module QC DMS ([src/qc_dms.py](../../src/qc_dms.py)):**
   - **TODO-3 (`todo3_dms_su_kien_vs_frame`):** Đối chiếu hai chiều giữa `dms/events.csv` và `dms/frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), kiểm tra giá trị ngoài tập `GIA_TRI` (`gia_tri_khong_hop_le`) và sự kiện cùng loại chồng lấn (`chong_lan`).
   - **TODO-4 (`todo4_dms_ear`):** Kiểm chéo `EAR` với nhãn `eye` theo **ngưỡng trung vị riêng của từng clip và từng mắt** (`ear_vs_nhan`), tránh cờ nhầm người đeo kính.
   - **Quy tắc điểm cộng (`tuychon_dms_mar_kich_ban`):** Kiểm tra `MAR >= 0.60` liên tục ≥ 10 frame mà `mouth != yawn` (`mar_vs_nhan`) và đối chiếu số sự kiện theo `hoso/kich_ban.csv` (`lech_kich_ban`).
   - **Kết quả kiểm thử trên `luyen/CAB-L01`:** Bắt trúng 100% lỗi DMS bắt buộc (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`, `end_nho_hon_start`, `su_kien_qua_ngan`), 0 cờ nhầm trên các ca hợp lệ (`ear_thap_do_kinh`, `khau_trang_outside`).
2. **QC tay và xác nhận 9 cờ DMS trên lô `lo/CAB-B01`:**
   - Sử dụng `src/xem.py` xuất 12 ảnh bằng chứng (frame vẽ landmark + biểu đồ EAR) lưu tại `ket-qua/issue/` và mở đối chiếu trực tiếp video `.mp4` cùng bảng `events.csv` / `frames.csv`.
   - Ghi đầy đủ 9 dòng đã xác nhận (`I-001` đến `I-009`) vào [ket-qua/issue_list.csv](../../ket-qua/issue_list.csv), bao gồm đủ các nhóm quy tắc: `su_kien_vs_frame`, `end_nho_hon_start`, `ear_vs_nhan`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `su_kien_qua_ngan`, `chong_lan`, và `mar_vs_nhan`.
3. **Soạn và kiểm thử quy tắc nhờ AI ([ket-qua/prompt_ai.md](../../ket-qua/prompt_ai.md)):**
   - Viết prompt đủ 4 phần theo guideline cho quy tắc `ear_vs_nhan`, chạy kiểm chứng trên bộ 5 ca sai cố ý (ra đủ 5/5 cờ) và 5 ca đúng đối chứng (ra 0/5 cờ), ghi lại các điểm đã tự chỉnh sửa từ code AI.

## Điều rút ra

- **Cờ đúng nhưng phải mở ảnh mới biết chỗ sửa (`I-003` — `cab_1003`, frame `154-171`):** Script `ear_vs_nhan` gắn cờ đoạn `154-171` vì `eye=open` nhưng EAR mắt trái tụt dưới 45% trung vị mở (`0.210`). Nếu chỉ nhìn bảng số mà sửa hàng loạt `eye=open` → `eye=closed` sẽ làm **hỏng nhãn đúng**. Khi mở ảnh `ket-qua/issue/xem_cab_1003_f162.png` và biểu đồ EAR `xem_cab_1003_ear.png`, thấy rõ người lái đeo kính bị **lóa trắng trên mắt trái**, mắt thật vẫn mở rõ ràng nhưng các điểm landmark `mattrai` (14–21) bị đặt xẹp xuống làm tụt EAR. Do đó hướng xử lý đúng là giữ nguyên `eye=open` và yêu cầu chỉnh lại landmark `mattrai`.
- **Lỗi dễ bỏ lọt ở quy tắc nâng cao:** Với `mar_vs_nhan`, nếu đặt ngưỡng MAR quá thấp (ví dụ `0.30`), người đang nói chuyện (`mouth=talk`, như ở `cab_1005`) sẽ bị cờ nhầm hàng loạt; ngược lại đặt ngưỡng `0.60` tách sạch nói chuyện khỏi ngáp thật (như ca bỏ sót ngáp `I-009` ở `cab_1008`, frame `126-173`), nhưng vẫn cần kiểm tay mẫu ngoài cờ để không lọt các cơn ngáp mở miệng nhỏ.
