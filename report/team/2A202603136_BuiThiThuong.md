# Báo cáo cá nhân · Day 23

- MSSV: 2A202603136
- Họ và tên: Bùi Thị Thường
- Nhóm: T012 · K5 · L2A

## Phần việc và bằng chứng

Em phụ trách TODO-6 (QC mặt nạ dây an toàn) và xác nhận các cờ OMS mức cao. [Checker](../../src/kiem_cabin.py) quét toàn bộ 40 ảnh OMS của CAB-B01: tìm người có `belt=fastened` nhưng thiếu mặt nạ dây chéo cùng ghế, tìm cổ tay Visible nằm trong mặt nạ dây chéo, và phát hiện hai mặt nạ chồng quá 30% diện tích mặt nạ nhỏ hơn.

Em đối chiếu ảnh và lớp nhãn box, mặt nạ, pose trong CVAT với ID annotation COCO trong report. Kết quả chi tiết và tọa độ nằm trong [danh sách issue](../../ket-qua/issue_list.csv).

| Nhóm kiểm | Kết quả | Issue |
| --- | --- | --- |
| OMS cơ bản, mức cao | 3/3 cờ đúng: ảnh 03 có hai box người lớn cùng nhãn S5; ảnh 09 có trẻ được gán ghế lái S1; ảnh 12 có box S2 thiếu thuộc tính `belt`. | I-024–I-026 |
| TODO-6: lỗi mặt nạ | 4/5 cờ đúng loại: ảnh 17 và 33 thiếu mặt nạ dây chéo; ảnh 19 có hai mặt nạ chồng 91,6% theo checker; ảnh 21 có mặt nạ phủ cổ tay Visible. | I-027–I-030 |
| TODO-6: cờ lệch nguyên nhân | Ảnh 38 không thiếu mặt nạ. Box `ann=246` gán S4, nhưng trung điểm hông 12–13 nằm ở S3 và dây chéo S3 `ann=247` đã có. Đề xuất sửa `seat` từ S4 sang S3, không vẽ thêm dây. | I-031 |

Ảnh 06 là ca đối chứng không có cờ TODO-6: không có box `person` hay mặt nạ `seatbelt`; box `item` không làm phát sinh yêu cầu gán dây.

## Kết luận và điều rút ra

**Pass sơ bộ cho checker TODO-6**, không phải quyết định release lô. [Bộ kiểm thử](../../tests/test_todo6.py) đạt 18 ca, gồm kiểm ngưỡng chồng đúng 30%; lô luyện bắt được 2/2 lỗi TODO-6 trong đáp án. Kiểm tay các ca trên chưa chứng minh checker không bỏ sót trên toàn bộ CAB-B01. Phần kiểm chéo TODO-7 chưa được chốt trong báo cáo này.

Ảnh 21 cho thấy không nên đổi trạng thái pose chỉ để tắt cờ: cổ tay 10 vẫn nhìn thấy và che một phần dây, nên giữ Visible và chỉ chỉnh mặt nạ để loại vùng cổ tay. Ảnh 38 cho thấy cờ máy có thể phát hiện đúng mâu thuẫn nhưng chỉ ra sai loại lỗi. Giữ nguyên cờ để truy vết, ghi cách xử lý trong issue và không sửa dữ liệu gốc của lab.
