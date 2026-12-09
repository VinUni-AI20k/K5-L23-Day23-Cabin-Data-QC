# Giải thích phần hồ sơ · Ngô Thị Minh Quang

MSSV: 2A202603146 · Nhóm 1. Tài liệu đọc cùng báo cáo cá nhân, không thay Ô 5.

## TODO-1: phiếu đồng ý

Mỗi dòng manifest mô tả một file. Nếu `source=real`, lấy `consent_id` để tìm phiếu và so `person_id` của phiếu với người trong manifest. Phiếu cần đủ sáu tick: mục đích, dữ liệu, thời hạn, rút lại, liên hệ, đơn vị; người tick phải là `nguoi_tham_gia`, trạng thái không được là `da_rut`.

| Tình huống | Mã cờ | Cách xử lý đề xuất |
| --- | --- | --- |
| File real không có consent_id | `thieu_phieu` | Tạm giữ, yêu cầu hồ sơ hợp lệ |
| Có mã nhưng không tìm được phiếu | `phieu_khong_ton_tai` | Kiểm lại mã hoặc bổ sung phiếu |
| Phiếu thuộc người khác | `phieu_sai_nguoi` | Đối chiếu đúng người, không tự đổi mã cho khớp |
| Thiếu tick, nhân viên tick thay hoặc phiếu đã rút | `phieu_khong_hop_le` | Tạm giữ và xử lý theo quy trình đồng ý/rút lại |
| Synthetic không có phiếu | Không cờ thiếu phiếu | Dữ liệu mô phỏng không có người thật |

Ví dụ `cab_2094.mp4`: manifest ghi P002, consent_id C001; C001 thuộc P001. Phiếu tồn tại nhưng sai người nên cờ đúng là `phieu_sai_nguoi`. Ví dụ C021 đủ sáu tick nhưng đã rút, vẫn không hợp lệ. Dữ liệu phát hành dùng `synth`, code cũng nhận cách viết `synthetic`.

## TODO-2: chia tập và độ phủ

Ghép manifest với `chia_tap.csv` theo tên file. Synthetic nằm trong test bị cờ `synth_trong_test`. Gom tập theo person_id; người xuất hiện đồng thời ở train và test bị cờ `ro_ri_nguoi` một lần theo mã người. Nếu cùng một người có dữ liệu ở cả hai tập, mô hình có thể nhớ người đó, làm đánh giá không phản ánh khả năng tổng quát hóa.

P002 có `cab_2074.mp4` ở train và năm file khác ở test, nên cần chia lại theo người. Không sửa dữ liệu đầu vào bài lab; chỉ ghi vấn đề và đề xuất xử lý.

Độ phủ chỉ đếm dòng manifest có `source=real`. Lấy phụ kiện từ bảng người tham gia qua person_id, ghép với `light` rồi đếm theo từng ô quy định trong `muc_tieu.json`. CAB-B01 đặt mục tiêu 10: khẩu trang/đêm IR đạt 7, khẩu trang/nắng gắt đạt 0 và khẩu trang/hầm đạt 8; lần lượt thiếu 3, 10 và 2 clip. Synthetic không được bù vào số clip real.

## Hiểu kết quả kiểm tra

`ket-qua/doi_chieu_hoso_quang.csv` đối chiếu lại 24 issue với bảng nguồn bằng `src/doi_chieu_hoso_quang.py`, không gọi hai checker TODO-1/2. Kết quả: 24/24 khớp dữ liệu nguồn. Đây là kiểm tra dữ liệu bổ sung, không thay xác nhận kiểm chéo của Hùng.

Riêng TODO-1/2 trên CAB-L01 ghép được 9/9 lỗi thuộc phạm vi, không có cờ nhầm; 17 cờ máy gồm 8 cờ trùng theo grader vì nhiều file dùng chung phiếu. Các tỷ lệ 100% ở đây chỉ thuộc TODO-1/2. Toàn script hiện tại có precision 94,1%, recall 61,5% và chưa đạt mục tiêu recall nhóm. CAB-B01 không có đáp án để kết luận điểm.

## Gộp issue và việc chờ nhóm

Chỉ nhận dòng đã kiểm có bằng chứng, điều khoản, quyết định và người xử lý. `gop_issue.py` ghép theo phần, đối tượng, vị trí và quy tắc; không đếm lại cùng cờ. Chương trình báo lỗi nếu hai bản kiểm mâu thuẫn hoặc issue không còn trong report hiện tại. Đủ 24 dòng hồ sơ vẫn thiếu nếu chưa kiểm tất cả OMS cao và chưa có mẫu DMS/OMS.

Sau khi nhóm xong: Dũng tích hợp code và sinh report cuối; Hùng kiểm chéo hồ sơ; Quang nhận landmark của Dũng để mở frame đối chiếu; nhận CSV DMS/OMS rồi chạy lại công cụ gộp. Chỉ chốt mã issue cuối để Dũng dẫn trong Ô 4 sau bước này.

## Ô 5 và nộp bài

Ô 5 là tự đánh giá mức độ hiểu bài. Cần dùng mô tả thang điểm Coach đã công bố; nếu chưa có, hỏi Coach trước khi chốt. Bằng chứng code và kết quả chạy không tự chứng minh mức độ hiểu của người học. Các buổi Day16–22 chưa có bằng chứng trong phần bài này, nên không tự điền điểm hoặc nhận là đã hoàn thành.

Tệp riêng đã chuẩn bị tại `local/tu_cham_2A202603146.csv`: người học điền điểm đúng thực tế và bổ sung bằng chứng các buổi trước. Theo SUBMISSION.md, Ô 5 nộp riêng trên LMS, không push lên Git. URL fork nộp bằng tài khoản LMS của từng thành viên; chưa có thao tác nộp LMS trong lần bàn giao này.
