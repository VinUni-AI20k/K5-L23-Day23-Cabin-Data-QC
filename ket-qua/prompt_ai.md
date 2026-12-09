# Quy tắc nhờ AI hỗ trợ · Phiếu đồng ý không hợp lệ

## Prompt dùng để viết và kiểm quy tắc

1. **Dữ liệu vào.** `L["manifest"]` chứa `file`, `source`, `person_id`, `consent_id`. `L["phieu"]` tra theo `consent_id`, có `person_id`, sáu ô `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`, cùng `nguoi_tick` và `trang_thai`. CSV biểu diễn ô đã tick bằng chuỗi `1`.
2. **Quy tắc.** Áp dụng cho clip `source=real` có phiếu tồn tại và đúng người. Bất kỳ ô tick nào thiếu, người tick khác `nguoi_tham_gia` hoặc phiếu đã rút đều cho thấy phiếu chưa đáp ứng quy tắc. Schema dùng `hieu_luc` và `da_rut` cho trạng thái. Nhiều lỗi trên cùng phiếu của một clip phát một cờ và ghi đủ lý do. Clip synthetic được miễn kiểm phiếu. Thiếu mã, không thấy phiếu và sai người có quy tắc riêng của TODO-1.
3. **Kết quả ra.** Gọi `flag("hoso", file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", chi_tiet)` theo [bảng mã QC](../docs/ma-quy-tac.md). Mỗi cờ dùng khóa là tên clip trong manifest.
4. **Ràng buộc.** Chỉ sửa thân `todo1_hoso_phieu(L)`, dùng Python chuẩn, giữ phần kiểm trạng thái và sáu ô tick dưới 15 dòng. Giữ đầu vào để chạy lại, đọc bảng CSV đã nạp, giữ `FLAGS` của checker khác và không gửi hình hay dữ liệu thật.

## Kết quả thử

Mỗi ca mặc định dùng mã người và mã phiếu giả đúng cặp, sáu ô đều `1`, `nguoi_tick=nguoi_tham_gia` và `trang_thai=hieu_luc`. Chạy `todo1_hoso_phieu(L)` riêng trên hai bộ, mỗi bộ 5 ca.

| Bộ | Ca | Biến thể | Cờ thực tế |
| --- | --- | --- | --- |
| Sai | 1 | `muc_dich=0` | 1 |
| Sai | 2 | `lien_he` trống | 1 |
| Sai | 3 | `nguoi_tick=tro_giang` | 1 |
| Sai | 4 | `trang_thai=da_rut` | 1 |
| Sai | 5 | `don_vi=0` và `trang_thai=da_rut` | 1, có hai lý do |
| Đúng | 1 | Phiếu đầy đủ | 0 |
| Đúng | 2 | Phiên bản phiếu v1, đủ điều kiện kiểm | 0 |
| Đúng | 3 | Phiếu hiệu lực có `ngay_rut` trống | 0 |
| Đúng | 4 | Mã phiếu có khoảng trắng ở hai đầu | 0 |
| Đúng | 5 | Nguồn `synth`, mã phiếu trống | 0 |

Bộ sai sinh **5 cờ `phieu_khong_hop_le`**, bộ đúng sinh **0 cờ**. Phần kiểm được đặt sau bước tìm phiếu và kiểm `person_id`. Mã phiếu được cắt khoảng trắng khi tra bảng. Danh sách lý do giúp reviewer nhận ra ca có nhiều lỗi trên cùng một phiếu. Trong lô luyện, `C012` bị rút và `C015` thiếu tick `lien_he` đều được bắt, nhưng một phiếu có thể xuất hiện trên nhiều clip. Grader chỉ tính một lần nếu các cờ trỏ cùng một lỗi gốc.
