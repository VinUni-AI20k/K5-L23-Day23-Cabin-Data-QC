# Báo cáo cá nhân · Day 23

- MSSV: 2A202603314
- Họ và tên: Bạch Đăng Ngọc Tuấn
- Tên nhóm: DTH (L2B)

## Phần việc và bằng chứng

- Hoàn thành **TODO-3** (`todo3_dms_su_kien_vs_frame`), **TODO-4** (`todo4_dms_ear`), và phần tuỳ chọn **DMS/MAR/Kịch bản** (`tuychon_dms_mar_kich_ban`) trong `src/kiem_cabin.py`:
  - `todo3_dms_su_kien_vs_frame`: đối chiếu hai chiều `events.csv` ↔ `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), kiểm tra giá trị ngoài `GIA_TRI` (`gia_tri_khong_hop_le`) và sự kiện cùng loại chồng lấn (`chong_lan`).
  - `todo4_dms_ear`: tính trung vị EAR ở các frame `eye=open` theo từng clip, gắn cờ `ear_vs_nhan` cho đoạn `>= 5` frame có `eye=open` nhưng `EAR < 45%` mức mở của chính clip đó (xét riêng `mattrai` và `matphai`).
  - `tuychon_dms_mar_kich_ban`: gắn cờ `mar_vs_nhan` khi `MAR > 0.55` liên tục `>= 10` frame nhưng `mouth != yawn`, và `lech_kich_ban` ở cấp clip khi số sự kiện khác `kich_ban.csv`.
- Kiểm thử trên `luyen/CAB-L01` bằng `src/cham_report.py`: phần bắt buộc đạt **precision 86.4%, recall 73.1% (19/26), 33/40 điểm** (tăng từ 61.5% / 25 điểm ở bản cơ bản; bắt đủ toàn bộ lỗi mục tiêu của TODO-3 và TODO-4).
- Mở ảnh/biểu đồ bằng `src/xem.py ear` và `src/xem.py dms` trên `lo/CAB-B01`, xác nhận 6 cờ DMS (`I-001` đến `I-006`) vào `ket-qua/issue_list.csv` kèm ảnh bằng chứng trong `ket-qua/issue/`.

## Điều rút ra

Cờ `ear_vs_nhan` luôn là câu hỏi chứ không thể sửa hàng loạt theo script. Khi mở `src/xem.py ear` và `src/xem.py dms` trên `lo/CAB-B01`, cùng một quy tắc `ear_vs_nhan` cho ra hai nguyên nhân ngược nhau:
- Ở `cab_1003` (frame `154-171`, `I-001`): chỉ `EAR mattrai` sụt xuống ~0.04 trong khi `matphai` giữ mức `0.20–0.25`. Ảnh `dms_cab_1003_f160.png` cho thấy người lái mở mắt bình thường và có đốm lóa trắng trên kính mắt trái, làm sập điểm landmark `14–21` → **giữ nhãn `eye=open`**, chỉ cần sửa điểm Bài 3.
- Ngược lại ở `cab_1004` (frame `92-109`, `I-003`): cả hai mắt đều có `EAR ~0.05` nằm cuối sự kiện `eyes_closed` (`70-109`), ảnh `dms_cab_1004_f95.png` xác nhận hai mắt nhắm thật → **lỗi nhãn**, cần sửa `frames.csv` từ `eye=open` sang `eye=closed`.
