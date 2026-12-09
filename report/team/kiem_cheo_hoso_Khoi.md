# Kiểm chéo TODO-1/2 — Lê Tuấn Khôi

- **Phiên bản kiểm:** `d5b0c53`, sau khi ghép phần Giang và Khôi.
- **Phạm vi:** đọc TODO-1/2 và `tests/test_hoso_qc.py`; chạy bộ kiểm thử và chấm lại CAB-L01. Đây là phản hồi để Giang xem, chưa phải xác nhận của Giang.

## Kết quả

- 18/18 bài kiểm thử toàn repo đạt; test hồi quy hồ sơ kiểm tra các lỗi và bẫy trong đáp án lô luyện. Test phát hai `ResourceWarning` từ hàm nạp JSON có sẵn.
- Sau tích hợp, CAB-L01 có 30 cờ; precision bắt buộc 90,5%, recall 73,1% (19/26). Phần hồ sơ bắt được 11/11 lỗi bắt buộc và không có cờ nhầm theo đáp án lô luyện. Điều này chỉ xác nhận trên các trường hợp của lô luyện.
- TODO-1 có ca thử cho thiếu phiếu, phiếu không tồn tại, sai người, đã rút, thiếu tick, người tick sai, phiếu hợp lệ và synthetic; TODO-2 có ca train/test, synthetic/test và thiếu ô phủ.

## Trường hợp cần Giang xem lại

1. **Cảnh báo rò rỉ train/val:** `todo2_hoso_chia_tap_ma_tran` hiện phát `ro_ri_nguoi` khi một người nằm ở bất kỳ hai split khác nhau (`len(splits) > 1`). Mô tả TODO-2 nêu cụ thể một người có clip ở cả **train và test**. Với dữ liệu giả lập cùng P ở `train` và `val`, hàm vẫn phát cờ. Cần thống nhất guideline có cấm chia người giữa mọi tập hay chỉ train/test, rồi chỉnh logic/test nếu cần; dữ liệu hiện tại không chứng minh trường hợp này xảy ra.
2. **Nguồn không xác định bị gọi là synthetic:** điều kiện `source != "real"` phát `synth_trong_test` với cả `source` trống hoặc giá trị lạ. Thử `source=""`, `split="test"` cho ra cờ synthetic dù chưa có bằng chứng nguồn là synthetic. Nên cân nhắc chỉ dùng `source="synth"` cho quy tắc này và xử lý dữ liệu nguồn không hợp lệ theo quy ước riêng; đây là trường hợp biên giả lập, không khẳng định có trong lô chuẩn.

Không sửa code của Giang trong lần kiểm chéo này. Trước khi chốt, Giang cần xem lại guideline và phản hồi hai điểm trên.

## Bàn giao report

`ket-qua/report_CAB-B01.csv` trong commit này được sinh trước khi ghép TODO-3: hiện script ở `d5b0c53` tạo 43 cờ, trong đó có 11 cờ DMS. Cần Quang chạy lại report cuối sau khi tích hợp các phần còn lại, rồi đối chiếu lại issue list. I-019 đến I-023 là năm cờ DMS đã được Khôi kiểm sơ bộ trên `d5b0c53`; I-019 và I-020 có thể là cùng một lỗi gốc.
