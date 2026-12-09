# Báo cáo cá nhân · Day 23

- MSSV: 2A202603176
- Họ và tên: Bùi Kim Trại
- Tên nhóm: Nhóm 1

## Phần việc và bằng chứng

Hoàn thành `todo3_dms_su_kien_vs_frame` và `todo4_dms_ear` trong [src/kiem_cabin.py](../../src/kiem_cabin.py) (cùng helper `_doan_frame_lien_tiep`) trên nhánh `feat/dms-qc`, đồng thời cập nhật thông tin phân công vào [TEAM.md](../../TEAM.md).

- **TODO-3 (đối chiếu sự kiện DMS ↔ frame)**:
  - Rà nhãn ngoài `GIA_TRI` (`gia_tri_khong_hop_le`), hai sự kiện cùng loại chồng nhau (`chong_lan`), sự kiện không khớp nhãn frame (`su_kien_vs_frame`), và đoạn frame đạt ngưỡng tối thiểu (`eyes_closed` ≥ 16, `yawn` ≥ 30, `phone` ≥ 30) nhưng thiếu sự kiện phủ ≥ 1/2 (`frame_thieu_su_kien`).
  - Chuẩn hóa đầu/cuối khi xét độ phủ để tránh báo đúp lên lỗi `end_nho_hon_start`, và chỉ kiểm `su_kien_vs_frame` cho các sự kiện đạt độ dài tối thiểu để không báo trùng lên lỗi `su_kien_qua_ngan`.
- **TODO-4 (EAR theo từng clip)**:
  - Tính `ear_mat` riêng cho `mattrai` (14–21) và `matphai` (22–29) từ các điểm dùng được (`outside=0`, có tọa độ).
  - Lấy trung vị EAR ở các frame `eye=open` của chính clip đó làm mức mở mắt, gắn cờ `ear_vs_nhan` khi đoạn ≥ 5 frame `eye=open` có EAR `< 45%` mức mở (gộp hai mắt nếu khoảng cờ chồng nhau trên cùng clip).
- **Kiểm thử & kết quả trên lô luyện (`luyen/CAB-L01`)**:
  - Viết 6 unit test đối chứng trong `tests/test_dms_qc.py`; toàn bộ 14/14 unit test (`tests/test_qc.py` + `tests/test_dms_qc.py`) đều đạt.
  - Trên `CAB-L01`: bắt đủ 5/5 lỗi DMS sự kiện và EAR thuộc phạm vi (`end_nho_hon_start`, `ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`, `su_kien_qua_ngan`), không cờ nhầm ca đeo kính `cab_9002` (`ear_thap_do_kinh`), và `0` cờ không khớp đáp án nào. Toàn script hiện đạt `11/26` (`42,3%` recall, `33,3%` precision) do chưa ghép `TODO-1/2` của Quang và `TODO-5/6/7` của các bạn khác.
- **Mở và xác nhận cờ DMS trên lô chấm (`lo/CAB-B01`)**:
  - Xuất biểu đồ EAR/MAR và mở video bằng `src/xem.py` cho toàn bộ 11 cờ DMS trên `CAB-B01`, lưu bằng chứng ảnh cắt tại `ket-qua/issue/` và ghi nhận đủ 11 issue (`T-001`..`T-011`) trong `ket-qua/issue_trai.csv`.

## Điều rút ra

Ngưỡng EAR chung (như `0,2`) dễ cờ nhầm người đeo kính vì trung vị EAR lúc mở mắt của họ vốn thấp hơn (`~0,21` ở `cab_9002` và `cab_1003` so với `~0,29–0,30` ở người không đeo kính). Ngược lại, ngay cả khi đã dùng ngưỡng theo từng clip, một cờ `ear_vs_nhan` vẫn mới chỉ là **câu hỏi cần mở video xác nhận**:

- Ở **`cab_1004` (`92-109`, frame 100)**: cả hai mắt trên video đều nhắm hẳn nhưng `frames.csv` ghi `eye=open` → đây là **lỗi nhãn frame**, cần sửa `eye=closed`.
- Ở **`cab_1003` (`154-171`, frame 160)**: trên video cả hai mắt đều mở rõ nên nhãn `eye=open` là đúng, nhưng trên tròng kính bên trái ảnh có đốm lóa trắng khiến điểm landmark `mattrai` (`14–21`) bị co dẹt xuống (`EAR ~0,027–0,061`) trong khi `matphai` vẫn `~0,20` → đây là **lỗi điểm Bài 3 do lóa kính**, cần sửa tọa độ điểm (hoặc đánh dấu che khuất) chứ không sửa nhãn `eye`.

## Bàn giao và phần còn chờ

- Đã hoàn tất mã `TODO-3/4`, unit tests và `ket-qua/issue_trai.csv` (kèm ảnh cắt trong `ket-qua/issue/`) trên nhánh `feat/dms-qc`.
- Chờ **Dũng** kiểm chéo 11 issue DMS và ghép PR cùng `Quang` (`TODO-1/2`), `Dũng` (`TODO-5`), `Hương` (`TODO-6`), `Hùng` (`TODO-7`) vào `main` để chạy `report_CAB-B01.csv` bản cuối của nhóm.
- Chờ **Hương** gửi phần rà cờ dây an toàn và OMS mức cao để **Trại** kiểm chéo theo phân công trước khi **Quang** gộp `ket-qua/issue_list.csv` hoàn chỉnh.
- Ô 5 tự chấm đặt riêng tại `local/tu_cham_2A202603176.csv` để tự đánh giá và nộp trực tiếp trên LMS (không đẩy lên Git).
