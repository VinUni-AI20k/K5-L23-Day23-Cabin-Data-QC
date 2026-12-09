# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603024
- **Họ và tên:** Lê Tuấn Khôi
- **Tên nhóm:** T012
- **Trạng thái:** bản nháp; chờ kiểm chéo và xác nhận trên phiên bản script tích hợp.

## Phần việc và bằng chứng

Thực hiện TODO-3 trong `src/kiem_cabin.py`: đối chiếu sự kiện với nhãn frame theo hai chiều, kiểm tra nhãn ngoài tập giá trị và sự kiện cùng loại chồng lấn. Các ca ranh giới nằm trong `tests/test_todo3.py`.

Trên lô luyện, bản gốc tạo 30 cờ, precision bắt buộc 26,7% và recall 30,8% (8/26). Sau TODO-3, script tạo 36 cờ, precision 31,4% và recall 42,3% (11/26). Đây là số liệu của toàn script khi các TODO khác chưa hoàn thành, không phải kết quả cuối của nhóm. Bộ kiểm thử có 12 bài đạt tại thời điểm kiểm tra.

Sau khi ghép phần Giang ở `d5b0c53`, chạy lại lô luyện được precision 90,5% và recall 73,1% (19/26); 18/18 bài kiểm thử đạt. Kiểm chéo TODO-1/2 và ghi hai trường hợp biên cần thống nhất trong `report/team/kiem_cheo_hoso_Khoi.md`.

Đã xem năm cờ DMS trên bản script `d5b0c53` và ghi `I-019`–`I-023` trong `ket-qua/issue_list.csv`, kèm ảnh frame và vị trí. `I-019` và `I-020` có thể cùng một lỗi gốc. Cần đối chiếu lại với report nhóm cuối sau khi các phần còn lại được tích hợp.

## Điều rút ra

Cờ không tự xác nhận lỗi: ví dụ `cab_9003` có sự kiện phone với start/end bị đảo, vì vậy phần kiểm đoạn frame không tính sự kiện đó là khoảng phủ và cũng cảnh báo đoạn thiếu sự kiện. Cần xem lại dữ liệu và cùng nhóm xác định cách xử lý. Khi thiếu frame trong một sự kiện, script không suy ra tỷ lệ nhãn khớp vì chưa đủ dữ liệu.
