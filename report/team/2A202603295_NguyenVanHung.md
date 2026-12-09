# Báo cáo cá nhân · Day 23

- MSSV: 2A202603295
- Họ và tên: Nguyễn Văn Hùng (`hungnv0903`)
- Tên nhóm: (theo `TEAM.md` · L2)

## Phần việc và bằng chứng

- Hoàn thành **TODO-6** (`todo6_bai2_mat_na` + `_mask_polygon`) trong `src/kiem_cabin.py`: kiểm tra thiếu mặt nạ `diagonal` khi `belt=fastened` (`thieu_mat_na`), mặt nạ phủ cổ tay `10, 11` Visible (`mat_na_phu_tay`), và hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn (`mat_na_trung`).
- Hoàn thành **TODO-7** (`todo7_bai4_pose`) trong `src/kiem_cabin.py`: kiểm tra thiếu skeleton (`thieu_pose`), điểm vừa `occluded=1` vừa `outside=1` (`pose_occ_out`), `< 6` điểm Visible còn mốc đầu thiếu `UNCERTAIN_SCOPE` (`pose_thieu_scope`), và đảo L/R theo ảnh tại vai `6/7` và hông `12/13` (`pose_dao_lr`, giữ ngoại lệ khoanh tay).
- Hoàn thành phần tùy chọn **OMS nâng cao** (`tuychon_oms_nang_cao`): kiểm tra `seat_theo_hong` theo `so_do_ghe.json`, `belt_khong_can_cu`, `ghe_tre_lech`, và `ghe_tre_khong_tre`.
- Kiểm thử trên `luyen/CAB-L01` bằng `src/cham_report.py`: đạt `7/7` lỗi OMS bắt buộc (`100%`) và `3/3` lỗi OMS nâng cao (`100%`), không cờ nhầm ca khoanh tay hợp lệ (`CAB-L01-024`).
- Chạy `src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` và dùng `src/xem.py oms` xác nhận **15 dòng OMS** (`I-001` đến `I-015`, gồm toàn bộ **11 cờ OMS mức `cao`** và mẫu mức `tb`/`thap`) kèm ảnh minh họa trong `ket-qua/issue/` vào `ket-qua/issue_list.csv`.

## Điều rút ra

- **Cờ đúng nhưng sửa khác chỗ (`I-010`, `I-011`)**: trên `CAB-B01`, ảnh `33` (`ann=219`) và ảnh `38` (`ann=246`) đều bị máy gắn cờ `thieu_mat_na` (mức `cao`). Tuy nhiên khi mở ảnh `oms_0033.png` và `oms_0038.png` kết hợp cờ phụ từ `tuychon_oms_nang_cao`, mới thấy ảnh `33` bị khối đen che kín ngực (`vai 6, 7` đều `occluded=1`) nên lỗi thật là gán đoán `belt=fastened` thay vì `unknown`; còn ảnh `38` là người ngồi ở `S3` (đã có mặt nạ `#247/#248`) chỉ nghiêng đầu sang `S4` nên lỗi thật là gán nhầm `seat=S4` thay vì `S3`. Nếu không mở ảnh mà sửa hàng loạt theo cờ `thieu_mat_na`, người sửa sẽ vẽ nhầm thêm mặt nạ sai quy định.
- **Lỗi có thể bỏ lọt / cần kiểm tay (`I-014` vs `I-015`)**: `ghe_tre_khong_tre` bắt đúng ca thiếu nhãn trẻ hoàn toàn trong `child_seat` ở ảnh `36` (`I-014`), nhưng cũng bắt cả các ghế trẻ em trống hợp lệ ở ảnh `10, 18, 37, 39` (`I-015`). Vì vậy quy tắc này chỉ nên đặt mức `thap` làm danh sách ứng viên cho người kiểm mở ảnh phân loại, thay vì kết luận tự động.
