# Báo cáo cá nhân · Day 23

- MSSV: 2A202603100
- Họ và tên: Hoàng Bá Đạt
- Tên nhóm: SongDai (K5-L2 · Vai trò D — OMS)

## Phần việc và bằng chứng

1. **Hoàn thiện mô-đun QC OMS trong `src/qc_oms.py`:**
   - **TODO-6 (`todo6_bai2_mat_na` · Bài 2 mặt nạ dây an toàn):** cài đặt 3 quy tắc `thieu_mat_na`, `mat_na_phu_tay` (rasterize đầy đủ mọi polygon trong `segmentation` bằng Pillow + NumPy để kiểm tra cổ tay `pose 10, 11` Visible), và `mat_na_trung` (phần giao `> 30%` diện tích mặt nạ nhỏ hơn).
   - **TODO-7 (`todo7_bai4_pose` · Bài 4 pose 17 điểm):** cài đặt 4 quy tắc `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (`< 6` điểm Visible khi còn mốc đầu `1–5` nhưng thiếu `UNCERTAIN_SCOPE`), và `pose_dao_lr` (tính L = số lẻ = bên trái ảnh cho vai `7/6` và hông `13/12`, không kiểm cổ tay để tôn trọng ngoại lệ khoanh tay).
   - **Điểm cộng (`tuychon_oms_nang_cao` · OMS nâng cao):** cài đặt 4 quy tắc `seat_theo_hong` (đối chiếu trung điểm hông `12–13` với `so_do_ghe.json`), `belt_khong_can_cu` (`belt=fastened` khi cả hai vai `6, 7` đều không Visible), `ghe_tre_lech`, và `ghe_tre_khong_tre` (mức `thap` cần mở ảnh xác nhận).
2. **Kiểm thử trên lô luyện `luyen/CAB-L01` và unit test:**
   - Đối chiếu bằng `src/cham_report.py`: đạt **7/7 (100%)** lỗi OMS bắt buộc với **0 cờ nhầm bắt buộc** (không cờ nhầm các ca hợp lệ như khoanh tay ảnh 11, người lớn bế trẻ ảnh 4, trẻ trong ghế trẻ em ảnh 7) và **3/3 (100%)** lỗi OMS nâng cao (`belt_doan`, `seat_theo_dau`, `thieu_tre`).
   - Chạy `python -m unittest discover -s tests`: đạt **8/8 OK**.
3. **Kiểm tra bằng mắt trên lô chấm `lo/CAB-B01` (`ket-qua/issue_list.csv`, `ket-qua/issue/`):**
   - Quét toàn bộ 40 ảnh OMS trong `lo/CAB-B01` bằng `src/kiem_cabin.py`, xuất ảnh qua `src/xem.py` và xác nhận **đủ 20/20 cờ OMS** (gồm **100% 9/9 cờ mức `cao`**, 6 cờ mức `tb`, 5 cờ mức `thap`) tương ứng các dòng **`I-D01` đến `I-D20`** đính kèm 18 ảnh `ket-qua/issue/oms_*.png`:
     - **16 `loi_that`** (14 lỗi gốc, do ảnh 3 và ảnh 15 cùng lỗi sai `seat` được 2 quy tắc phát hiện): `I-D01`–`I-D16`.
     - **4 `hop_le`** (mẫu đối chứng ghế trẻ em trống): `I-D17` (`oms_10`), `I-D18` (`oms_18`), `I-D19` (`oms_37`), `I-D20` (`oms_39`).
4. **Phối hợp nhóm (`TEAM.md`):** cập nhật thông tin Thành viên D, chuyển tổng hợp số liệu OMS cho Thành viên C điền Ô 4 (`report/team/group_report.md`), và phụ trách kiểm chéo phần DMS của Thành viên B.

## Điều rút ra

1. **Cờ bắt buộc phải mở ảnh mới quyết được (`ghe_tre_khong_tre` · `I-D16` vs `I-D17`–`I-D20`):**
   - Trên dữ liệu COCO JSON, cả 5 ảnh `10, 18, 36, 37, 39` đều có đặc điểm giống hệt nhau: tồn tại box `child_seat` nhưng không có box `person (age=child)` đi kèm. Vì script chỉ đọc nhãn JSON mà không thấy pixel ảnh nên chỉ có thể gắn cờ mức `thap` để đặt câu hỏi cho người kiểm.
   - Khi mở ảnh bằng `src/xem.py`, ảnh `oms_36.png` (`I-D16`) cho thấy rõ có em bé ngồi trong `child_seat #237` (ghế S3) nhưng bị bỏ sót nhãn `person` → chốt **`loi_that`** (cần gán bổ sung `person child`, bật `can_review=true` và gán pose). Ngược lại, 4 ảnh `oms_10, 18, 37, 39` (`I-D17`–`I-D20`) đều là ghế trẻ em trống hoàn toàn → chốt **`hop_le`** (giữ nguyên nhãn). Qua đó thấy rõ nguyên tắc *"máy gắn cờ là câu hỏi, người nhìn ảnh mới quyết"*.
2. **Tránh cờ nhầm chéo giữa các quy tắc và nhận diện lỗi có thể bỏ lọt:**
   - Khi cài đặt `thieu_mat_na`, cần loại trừ trường hợp cả hai vai (`6, 7`) bị che (thuộc `belt_khong_can_cu`, như `I-D14`) và trường hợp đã có mask dây chéo nằm trong box người nhưng nhãn `seat` bị lệch (thuộc `seat_theo_hong`, như `I-D15`); với `mat_na_phu_tay`, cần vẽ đủ mọi polygon trong `segmentation` thay vì chỉ lấy polygon đầu tiên.
   - **Lỗi script còn có thể bỏ lọt:** thiếu hoàn toàn cả box `person` trên ghế bình thường không có `child_seat`, box vẽ quá lỏng/cắt mất một phần người, hoặc polygon mặt nạ dây vẽ lệch khỏi dây thật nhưng vẫn ghi đúng `part`/`seat`. Để giảm rủi ro bỏ lọt, cần lấy thêm mẫu ngẫu nhiên các ảnh **không bị gắn cờ** mở kiểm tra bằng mắt trước khi chốt quyết định lô.
