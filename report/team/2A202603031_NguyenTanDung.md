# Báo cáo cá nhân · Day 23

- MSSV: 2A202603031
- Họ và tên: Nguyễn Tấn Dũng
- Tên nhóm: Nhóm 1
- Vai trò: Trưởng nhóm, phụ trách Facial Landmark QC

## Phần việc và bằng chứng

### TODO-5 - Kiểm tra cấu trúc Facial Landmark

Hoàn thành hàm `todo5_bai3_cau_truc` trong
[src/kiem_cabin.py](../../src/kiem_cabin.py).

Kiểm tra bốn quy tắc bắt buộc:

- `trung_point_id`: phát hiện Point ID xuất hiện nhiều lần.
- `thieu_skeleton`: phát hiện nhóm skeleton thiếu hoàn toàn.
- `occ_va_out`: phát hiện điểm đồng thời có occluded=1 và outside=1.
- `dao_trai_phai`: phát hiện mắt hoặc lông mày bị đảo trái/phải theo ảnh.

Các frame vi phạm liên tiếp được gộp thành khoảng lỗi để giảm
số lượng cờ và hỗ trợ reviewer kiểm tra.

### Phần nâng cao - Kiểm tra vị trí Facial Landmark

Hoàn thành hàm `tuychon_bai3_vi_tri` trên nhánh
`feat/landmark-advanced-qc`.

Triển khai ba quy tắc:

- `diem_ngoai_hop`: kiểm tra landmark nằm ngoài bounding box mặt.
- `nhay_diem`: phát hiện skeleton dịch chuyển vượt 10% chiều rộng mặt
  giữa hai frame liên tiếp, sau khi trừ chuyển động tâm bounding box.
- `thu_tu_doc`: kiểm tra thứ tự tọa độ trung bình của mắt, mũi và miệng.

Phiên bản V2 loại trừ ảnh hưởng của cặp skeleton mắt hoặc lông mày
đã bị đảo trái/phải khi kiểm tra nhảy điểm. Các skeleton khác
vẫn được kiểm tra độc lập.

Commit nâng cao: `f5c5ba8`.

### Kiểm thử và đánh giá trên CAB-L01

- Kiểm tra cú pháp Python thành công.
- 24/24 unit test tích hợp đạt.
- 6/6 ca kiểm thử giả lập phần nâng cao đạt.
- Các ca giả lập kiểm tra dữ liệu hợp lệ, điểm ngoài hộp,
  nhảy điểm, đảo trái/phải, nhảy độc lập và thứ tự dọc.

Kết quả toàn bộ checker tại các phiên bản đã chạy:

| Phiên bản | Số cờ | Precision bắt buộc | Recall bắt buộc |
|---|---:|---:|---:|
| Baseline | 30 | 26,7% | 30,8% |
| Sau TODO-5 | 33 | 33,3% | 42,3% |
| Sau tích hợp | 35 | 96,0% | 92,3% |
| Nâng cao V1 | 39 | 96,0% | 92,3% |
| Nâng cao V2 | 37 | 96,0% | 92,3% |

Kết quả V2 trên CAB-L01:

- Điểm script bắt buộc: 40/40.
- Bắt đúng 24/26 lỗi bắt buộc.
- Precision bắt buộc: 96,0%.
- Recall bắt buộc: 92,3%.
- Precision điểm cộng: 100%.
- Recall điểm cộng: 40% (2/5 lỗi điểm cộng toàn lô).
- Bắt đủ 2/2 lỗi điểm cộng Facial Landmark trong đáp án.
- Giảm hai cờ nhầm phần nâng cao so với V1.
- Không còn cờ không khớp đáp án nào.

Các kết quả trên là của checker tại thời điểm thử nghiệm,
chưa phải kết quả tích hợp cuối cùng của cả nhóm.

### Human Review trên CAB-B01

Chạy checker trên lô chấm và thu được 53 cờ tại thời điểm
thử nghiệm, trong đó có 8 cờ thuộc Facial Landmark.

Đã kiểm tra dữ liệu CSV, tọa độ landmark và ảnh đại diện,
ghi kết quả tại [issue_dung.csv](../../ket-qua/issue_dung.csv).

| Issue | Clip | Frame | Quy tắc | Kết quả |
|---|---|---|---|---|
| DUNG-01 | cab_1002 | 30-60 | dao_trai_phai | Lỗi thật |
| DUNG-02 | cab_1005 | 200-209 | trung_point_id | Lỗi thật |
| DUNG-03 | cab_1006 | 220-230 | occ_va_out | Lỗi thật |
| DUNG-04 | cab_1006 | 20-80 | thieu_skeleton | Lỗi thật |
| DUNG-05 | cab_1001 | 180-181 | nhay_diem | Lỗi thật |
| DUNG-06 | cab_1006 | 122-188 | thu_tu_doc | Cờ nhầm theo review lấy mẫu |
| DUNG-07 | cab_1007 | 90 | diem_ngoai_hop | Lỗi thật |
| DUNG-08 | cab_1007 | 90-91 | nhay_diem | Lỗi thật |

Bằng chứng cụ thể:

- DUNG-01: 31/31 frame đảo cả mắt và lông mày trái/phải.
- DUNG-02: Point ID 20 thuộc group F1 xuất hiện hai lần
  trong 10/10 frame.
- DUNG-03: Point ID 27 có occluded=1 và outside=1
  trong 11/11 frame.
- DUNG-04: 61/61 frame thiếu hoàn toàn skeleton longmayphai.
  Frame 50 chỉ có 45/50 điểm.
- DUNG-05: Viền môi ngoài dịch chuyển 45,15 px và 44,99 px
  qua hai lần chuyển tiếp, vượt ngưỡng 24,84 px.
  Đối chiếu ảnh xác nhận frame 180 bị gán sai.
- DUNG-06: 67/67 frame có head=up. Đối chiếu ba ảnh đại diện
  tại frame 122, 155 và 188 chưa thấy landmark bị gán sai rõ ràng.
  Ghi nhận cờ nhầm do ngoại lệ tư thế đầu dựa trên review lấy mẫu.
- DUNG-07: Point ID 11 có X=851,9 trong khi cạnh phải bounding
  box là X=773,6; vượt ra ngoài 78,3 px.
- DUNG-08: Point ID 11 rời khỏi sống mũi tại frame 90 và trở
  lại vị trí bình thường tại frame 91. Cùng nguyên nhân với DUNG-07.

Tổng kết Human Review:

- Đã review 8/8 cờ thuộc phạm vi cá nhân.
- 7 cờ lỗi thật và 1 cờ nhầm.
- Tỷ lệ cờ đúng phần bắt buộc: 4/4 (100%).
- Tỷ lệ cờ đúng phần nâng cao: 3/4 (75%).
- Tỷ lệ cờ đúng tổng thể cá nhân: 7/8 (87,5%).
- Lưu 12 ảnh PNG và 1 CSV bằng chứng trong `ket-qua/issue/`.
- Kiểm tra 8/8 đường dẫn bằng chứng tồn tại.

Hai cờ DUNG-07 và DUNG-08 có cùng nguyên nhân gốc,
không tính là hai lỗi annotation độc lập.

Không xác định Recall trên CAB-B01 do chưa có đáp án chuẩn.

## Điều rút ra

Cờ do checker sinh ra chỉ là nghi vấn, không phải kết luận cuối cùng.
Các lỗi cấu trúc như trùng Point ID, thiếu skeleton hoặc mâu thuẫn
thuộc tính có thể kiểm chứng trực tiếp bằng CSV. Các lỗi hình học
cần kết hợp tọa độ với ảnh hoặc video.

Ví dụ, tại cab_1001 frame 180, skeleton viền môi ngoài dịch chuyển
vượt ngưỡng trong khi khuôn mặt và các skeleton khác gần như
không thay đổi. Ảnh trước và sau xác nhận landmark bị gán sai,
không phải chuyển động thật của miệng.

Ngược lại, tại cab_1006 frame 122-188, quy tắc thứ tự dọc phát cờ
do tọa độ Y trung bình của sống mũi nhỏ hơn mắt. Tuy nhiên,
67/67 frame có head=up và ba ảnh đại diện chưa cho thấy lỗi
landmark rõ ràng. Đây là trường hợp cần xét thêm tư thế đầu.

Một hạn chế khác là việc loại trừ cặp skeleton bị đảo trái/phải
có thể bỏ lọt lỗi nhảy độc lập xảy ra đồng thời trên chính cặp đó.

Trong thực tế, cần xây dựng công cụ review hiển thị ảnh,
quy tắc, tọa độ và bằng chứng tương ứng với từng cờ để reviewer
có thể tự xác nhận mà không phụ thuộc vào AI hoặc phải chạy
nhiều đoạn lệnh thủ công.

## Bàn giao và phần còn chờ

- Hoàn thành TODO-5 và phần kiểm tra Facial Landmark nâng cao.
- Hoàn thành kiểm thử và Human Review cá nhân.
- Bàn giao issue_dung.csv và 13 file bằng chứng.
- Chờ kiểm chéo và merge PR nâng cao vào main.
- Với vai trò trưởng nhóm, tiếp tục kiểm tra bàn giao các thành viên,
  tích hợp 7 TODO, tái tạo report và tổng hợp báo cáo nhóm.
- Thực hiện Ô 5 tự chấm riêng, không đưa file tự chấm lên Git.

Không thay đổi dữ liệu annotation gốc trong quá trình QC.
