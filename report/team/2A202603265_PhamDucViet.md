# Báo cáo cá nhân · Day 23

- MSSV: 2A202603265
- Họ và tên: Phạm Đức Việt
- Tên nhóm: Nhóm 11

## Phần việc và bằng chứng

Tôi là TV3, phụ trách DMS Bài 3 (EAR, Facial Landmark 50) và kiểm mẫu ngoài cờ.

- Code `src/qc_dms_bai3.py`:
  - `TODO-4` (`ear_vs_nhan`): EAR từng mắt, ngưỡng 45% trung vị EAR frame `eye=open` của từng clip, đoạn ≥ 5 frame. Không dùng ngưỡng cứng 0,2 nên clip đeo kính `cab_9002` không bị cờ nhầm.
  - `TODO-5`: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`.
  - Điểm cộng `tuychon_bai3_vi_tri`: `diem_ngoai_hop`, `nhay_diem` (theo từng skeleton), `thu_tu_doc`.
  - Trên `luyen/CAB-L01`, các lỗi Bài 3 đều được bắt đúng vị trí (`cab_9004` 142-159 EAR, `cab_9002` 160-190, `cab_9003` 40-49 và 300-310, `cab_9001` 150, `cab_9004` 260).
- Kiểm tay lô `CAB-B01`: `cab_1004` 92-109 (nhãn eye sai), `cab_1003` 154-171 (chỉ mắt trái), `cab_1006` 20-80 (thiếu `longmayphai`), `cab_1001` frame 180 (môi ngoài nhảy). Ảnh ở `ket-qua/issue/`; các dòng đã gửi TV4 để đưa vào `issue_list.csv`.
- Kiểm mẫu ngoài cờ (gửi TV5): 8 mẫu (5 ảnh OMS, 3 clip DMS), 2 lọt (`oms_0021` dây đè cổ tay, `cab_1008` ngáp ghi nhầm `talk`).

## Điều rút ra

Cờ `ear_vs_nhan` ở `cab_1003` 154-171 chỉ xảy ra ở mắt trái (mắt phải EAR bình thường), nên script không phân biệt được nhãn `eye` sai hay điểm landmark sai. Phải mở video để xác nhận: nếu chỉ nháy một mắt thì giữ nguyên, còn nếu điểm sai thì chỉnh lại điểm 14-21.
Script cũng có thể bỏ lọt lỗi ngoài phạm vi Bài 3, ví dụ `cab_1008` frame ~128-170 có MAR ~1,0 mà nhãn `mouth=talk` và không có sự kiện `yawn`.

