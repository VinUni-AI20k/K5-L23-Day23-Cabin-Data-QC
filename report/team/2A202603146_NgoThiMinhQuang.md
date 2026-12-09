# Báo cáo cá nhân · Day 23

- MSSV: 2A202603146
- Họ và tên: Ngô Thị Minh Quang
- Tên nhóm: Nhóm 1

## Phần việc và bằng chứng

Hoàn thành `todo1_hoso_phieu` và `todo2_hoso_chia_tap_ma_tran` trong `src/kiem_cabin.py`, bỏ lời gọi checker thiếu phiếu cơ bản trong `main()`. TODO-1 chỉ yêu cầu phiếu cho real; kiểm mã phiếu, đúng người, 6 tick, người tick và trạng thái đã rút. TODO-2 kiểm synthetic trong test, rò rỉ người giữa train/test và ma trận clip real. Dữ liệu phát hành dùng `source=synth`; code hỗ trợ cả `synth` và `synthetic`.

Đã chạy các ca đối chứng trong `tests/test_metadata_qc.py`: 5 ca phiếu sai ra đúng 5 cờ; 5 ca hợp lệ không ra cờ. Có thêm kiểm từng tick, nhân viên tick thay, giá trị `synth`, độ phủ đúng ngưỡng và rò rỉ người. Trên CAB-L01, riêng TODO-1/2 tạo 17 cờ, ghép được 9/9 lỗi thuộc phạm vi với 8 cờ trùng theo grader, không có cờ nhầm: precision 100%, recall 100% cho riêng phần này. Các tỷ lệ này không đại diện toàn script.

Trên CAB-B01, riêng TODO-1/2 tạo 24 cờ. Đã đối chiếu bảng manifest, phiếu, chia tập, người tham gia và mục tiêu; ghi 24 issue hồ sơ vào `ket-qua/issue_quang.csv`, gộp vào `ket-qua/issue_list.csv`. Mỗi issue có khóa dòng, cột, bằng chứng, điều khoản và việc cần làm. Ví dụ: `cab_2033.mp4` thiếu phiếu, `cab_2094.mp4` dùng C001 của P001 nhưng manifest ghi P002, C021 đã rút, C026 thiếu tick `rut_lai`, C045 do `nhan_vien` tick. P002 xuất hiện trong train và test. Ba ô khẩu trang thiếu là `dem_ir` 7/10, `nang_gat` 0/10 và `ham` 8/10.

Viết `src/gop_issue.py` để gộp CSV đã xác nhận, loại cờ trùng, phát hiện quyết định mâu thuẫn, issue không còn trong report và cờ OMS cao chưa được kiểm. Công cụ không suy ra kết luận từ cờ máy.

Rà soát bổ sung bằng `src/doi_chieu_hoso_quang.py`, đối chiếu trực tiếp bảng nguồn và không gọi TODO-1/2: 24/24 issue khớp dữ liệu. Kết quả lưu tại `ket-qua/doi_chieu_hoso_quang.csv`. Tài liệu `report/team/2A202603146_GiaiThichQuyTac.md` giải thích quy tắc, ví dụ và cách đọc chỉ số để ôn lại phần việc. Toàn bộ 18 bài kiểm thử hiện tại đều đạt. Các bằng chứng này không thay xác nhận kiểm chéo của Hùng.

## Điều rút ra

Một mã phiếu tồn tại chưa chứng minh file được dùng hợp lệ: cần kiểm đúng người và trạng thái/tick. Synthetic không có phiếu là hợp lệ nhưng synthetic ở test vẫn là lỗi chia tập. Nhiều file dùng chung phiếu sai cần được rà từng file; grader có thể gom chúng thành một lỗi gốc.

## Bàn giao và phần còn chờ

Hùng chưa kiểm chéo các issue hồ sơ. Dũng chưa cung cấp kết quả TODO-5 để Quang kiểm chéo landmark. TODO-3…7 còn trống trong checkout này, vì vậy report hiện tại chưa phải report nhóm cuối.

Toàn script hiện tại trên CAB-L01: 25 cờ, precision bắt buộc 94,1%, recall 61,5% (16/26), chưa đạt recall 80% của nhóm. CAB-B01 hiện có 32 cờ; không có đáp án để tính điểm lô chấm. Issue list hiện có 24 cờ hồ sơ nhưng còn thiếu xác nhận OMS cao: ảnh 3 `ann=15;18` (`trung_ghe`), ảnh 9 `ann=51` (`tre_ghe_lai`), ảnh 12 `ann=85` (`thieu_thuoc_tinh`), cùng mẫu DMS/landmark.

Sau khi ghép code và nhận CSV kiểm của các thành viên, chạy lại report rồi gộp lại issue. Chưa chốt Ô 4 hoặc quyết định lô thay Dũng. Ô 5 đặt trong `local/`, cần cá nhân tự chấm và nộp riêng; chưa nộp LMS.
