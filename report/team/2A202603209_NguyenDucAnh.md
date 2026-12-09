# Báo cáo cá nhân · Day 23

- MSSV: 2A202603209
- Họ và tên: Nguyễn Đức Anh
- Tên nhóm: SongDai (K5-L2 · Vai trò C — Bài 3)

## Phần việc giai đoạn 3

- Rà soát QC Bài 3 trên `lo/CAB-B01/dms/face_points.csv`, đối chiếu `ket-qua/report_CAB-B01.csv` và ghi các issue đại diện `I-C01`–`I-C06` vào `ket-qua/issue_list.csv`.
- Xác nhận bằng dữ liệu bảng: `cab_1005` có Point ID trùng trong 10 frame 200–209; `cab_1006` thiếu skeleton `longmayphai` trong 61 frame 20–80 và điểm 27 vừa `occluded=1` vừa `outside=1` trong 11 frame 220–230. Đây là lỗi nhãn/cấu trúc cần sửa.
- Ghi nhận thêm cờ vị trí mức trung bình ở `cab_1007` frame 90–91 và cờ trái/phải ở `cab_1002` frame 59–60. Các trường hợp vị trí cần mở frame để xác nhận hướng sửa.
- Chọn mẫu ngoài cờ `cab_1001` frame 150. Bảng điểm có đủ 50 điểm thuộc 7 nhóm và frame không nằm trong các khoảng cờ Bài 3 của clip này. Chưa chốt hợp lệ vì chưa xem được ảnh.

## Kết quả QC trực quan

- Đã cài OpenCV vào `.venv`, xuất ảnh bằng `src/xem.py` và lưu 15 ảnh/frame tại `ket-qua/issue/`.
- `I-C01`: mở frame 200, 205, 210; frame 205 có hai dòng cùng group `F1/mattrai`, Point ID 20 nhưng tọa độ khác nhau `(571.6, 340.5)` và `(562.5, 338.3)`. Chốt `loi_that`.
- `I-C02`: mở frame 20, 50, 80; frame 50 thiếu hẳn group `longmayphai`, các group còn lại vẫn có. Chốt `loi_that` cho đoạn 20–80.
- `I-C03`: mở frame 220, 225, 230; điểm 27 bị gắn đồng thời `Occluded` và `Outside` trong đoạn. Chốt `loi_that`; cần sửa một trạng thái sau khi người gán nhãn đối chiếu ảnh gốc.
- `I-C04`: mở frame 89, 90, 91; điểm 11 nằm xa ngoài hộp mặt và dịch chuyển qua frame. Chốt `loi_that`.
- `I-C05`: mở frame 59, 60; nhóm mắt và lông mày trái/phải bị đảo theo ảnh. Chốt `loi_that`.
- `I-C06`: mở mẫu ngoài cờ `cab_1001` frame 150; đủ 50 điểm/7 nhóm, đúng thứ tự trái-phải, nằm trong hộp mặt. Chốt `hop_le`, giữ nguyên.

Ảnh đối chiếu được lưu với tên `xem_cab_*.png` trong `ket-qua/issue/`; không sửa dữ liệu nguồn.
