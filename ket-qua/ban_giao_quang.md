# Bàn giao phần Quang · Nhóm 1

Ngô Thị Minh Quang · 2A202603146. Phạm vi theo bảng phân công: TODO-1/2, xác nhận hồ sơ, gộp issue, kiểm chéo landmark và báo cáo cá nhân.

## Đã có

- Code TODO-1/2 và bỏ checker thiếu phiếu cũ khỏi `main()`.
- `report_CAB-L01.csv`: snapshot hiện tại, 25 cờ; toàn script precision 94,1%, recall 61,5% trên phần bắt buộc. Riêng TODO-1/2: 9/9 lỗi luyện được phát hiện, không có cờ nhầm, 8 cờ trùng.
- `report_CAB-B01.csv`: snapshot hiện tại, 32 cờ; TODO-3…7 của các thành viên khác vẫn trống.
- `issue_quang.csv`: 24 cờ TODO-1/2 đã đối chiếu hồ sơ, chờ Hùng kiểm chéo. Không có kết luận kiểm ảnh/video trong tệp này.
- `issue_list.csv`: đã gộp 24 cờ, chưa phải bản cuối.
- Báo cáo cá nhân tại `report/team/2A202603146_NgoThiMinhQuang.md`.
- Đối chiếu lại 24/24 issue khớp bảng nguồn: `ket-qua/doi_chieu_hoso_quang.csv`, tái tạo bằng `python -X utf8 src/doi_chieu_hoso_quang.py`.
- Tài liệu giải thích quy tắc và ví dụ: `report/team/2A202603146_GiaiThichQuyTac.md`.
- Mẫu Ô 5 riêng tại `local/tu_cham_2A202603146.csv`, chưa tự điền điểm năng lực thay người học.

## Cần nhận từ nhóm

1. Dũng tích hợp TODO-3…7 và chạy lại report cuối; gửi các issue landmark để Quang kiểm chéo.
2. Hương/Hùng gửi CSV xác nhận OMS cao và Trại gửi mẫu DMS; dùng cùng schema với `mau/issue_list.csv`.
3. Hùng kiểm chéo 24 issue hồ sơ; sửa nhận xét theo bằng chứng nếu cần.
4. Gộp lại bằng công cụ dưới đây, xử lý mọi dòng `CHƯA KIỂM OMS CAO`. Đủ 20 dòng hồ sơ vẫn chưa thỏa yêu cầu đủ OMS cao và mẫu các phần khác.

```powershell
python -X utf8 -m unittest discover -s tests -v
python -X utf8 src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
python -X utf8 src/gop_issue.py ket-qua/issue_quang.csv ket-qua/issue_huong.csv ket-qua/issue_hung.csv ket-qua/issue_trai.csv --report ket-qua/report_CAB-B01.csv --out ket-qua/issue_list.csv
```

Chỉ đưa vào lệnh những CSV thực sự đã có. `gop_issue.py` thoát 1 nếu chưa đủ 20 issue, thiếu OMS cao hoặc chưa có mẫu ở một phần có cờ trong report; không tự xác nhận issue. Khóa gộp là phần + đối tượng + vị trí + quy tắc; ID annotation được chuẩn hóa thứ tự. Hai kết quả kiểm khác nhau cho cùng cờ sẽ bị từ chối để nhóm đối chiếu. Mã issue được đánh lại sau mỗi lần gộp; Ô 4 chỉ dẫn mã sau khi chốt danh sách.

Hiện còn 3 OMS cao chưa kiểm: ảnh 3 `ann=15;18`, ảnh 9 `ann=51`, ảnh 12 `ann=85`. Đây chỉ là danh sách của snapshot hiện tại; code mới có thể sinh thêm cờ.

Lần rà soát bổ sung: 18 bài kiểm thử đều đạt. Công cụ gộp trả mã 1 đúng dự kiến vì còn thiếu 3 OMS cao và chưa có mẫu DMS/OMS. Không xem 24 issue hồ sơ là hoàn thành yêu cầu issue list của cả nhóm. Repo hiện chỉ có `main` và `Quang`; chưa có kết quả các nhánh khác để tích hợp.

Đã commit và push phần bài lên nhánh `Quang` của repo nhóm. Chưa thay trạng thái bảng web, chưa nộp LMS, chưa chốt quyết định lô. Giữ nguyên mọi tệp dữ liệu đầu vào.
