# Phân công công việc nhóm · Day 23 · Cabin Data QC

Tài liệu phân chia chi tiết công việc cho **4 thành viên** thực hiện bài Lab Day 23 (kiểm chéo lô `lo/CAB-B01` và luyện tập trên `luyen/CAB-L01`).

> Tham khảo thêm: [README.md](README.md) · [docs/ma-quy-tac.md](docs/ma-quy-tac.md) · [SUBMISSION.md](SUBMISSION.md) · [RUBRIC.md](RUBRIC.md)

---

## 1. Bảng phân công tổng quan

| Thành viên | Vai trò chính | Code trong `src/kiem_cabin.py` | Hồ sơ & Báo cáo nhóm | Kiểm chéo |
| :--- | :--- | :--- | :--- | :--- |
| **Thành viên 1 (Leader): Nguyễn Hữu Đăng (`2A202603300`)** | Setup, Hồ sơ & Tổng hợp | **TODO-1**, **TODO-2** (+ Tuỳ chọn: Danh tính nâng cao) | Điền `TEAM.md`, chạy `cham_report.py`, tổng hợp Ô 4 (`report/team/group_report.md`), soát fork & push | Tuan-Bach |
| **Thành viên 2: `Tuan-Bach`** | Chuyên trách DMS (Sự kiện & EAR) | **TODO-3**, **TODO-4** (+ Tuỳ chọn: MAR / Kịch bản) | Xác nhận **5–6 cờ DMS** trên `CAB-B01` (dùng `xem.py ear` / `xem.py dms`) + điền `ket-qua/issue_list.csv` | Nguyễn Hữu Đăng |
| **Thành viên 3: `hungvu208`** | Chuyên trách Điểm mặt & AI Prompt | **TODO-5** (+ Tuỳ chọn: Vị trí Bài 3) | Viết `ket-qua/prompt_ai.md` (prompt + 5 ca sai + 5 ca đúng) & xác nhận **4–5 cờ Bài 3** | hungnv0903 |
| **Thành viên 4: `hungnv0903`** | Chuyên trách OMS (Mặt nạ & Pose) | **TODO-6**, **TODO-7** (+ Tuỳ chọn: OMS nâng cao) | Xác nhận **toàn bộ cờ OMS mức `cao`** + mẫu OMS khác (dùng `xem.py oms`), điền `ket-qua/issue_list.csv` | hungvu208 |

---

## 2. Chi tiết công việc từng thành viên

### Thành viên 1 — Nguyễn Hữu Đăng (`2A202603300`) — Hồ sơ (`hoso`) & Điều phối tích hợp
- **Setup & Tích hợp:**
  - Cập nhật [TEAM.md](TEAM.md) (tên nhóm, lớp, URL fork public, MSSV, phân công).
  - Sau khi hoàn thành TODO-1, nhớ **bỏ lời gọi `hoso_thieu_phieu_co_ban`** trong `main()` của [src/kiem_cabin.py](src/kiem_cabin.py).
  - Chạy test trên `luyen/CAB-L01` bằng `src/cham_report.py` để đảm bảo **Recall ≥ 80%, Precision ≥ 70%** (mục tiêu rubric tối đa: **≥ 85% / ≥ 75%**).
  - Chạy chốt trên `lo/CAB-B01` xuất ra `ket-qua/report_CAB-B01.csv`.
- **Code phụ trách:**
  - `todo1_hoso_phieu(L)`: Chỉ kiểm phiếu cho `source=real` (bỏ qua synthetic); kiểm tra `consent_id` tồn tại, đúng `person_id`, đủ 6 ô tick, `nguoi_tick = nguoi_tham_gia`, `trang_thai != da_rut`.
  - `todo2_hoso_chia_tap_ma_tran(L)`: Kiểm tra `chia_tap.csv` (không có synthetic ở `test`, không rò rỉ `person_id` giữa `train` và `test`) và ma trận phủ `(phu_kien, light)` so với `muc_tieu.json`.
  - *(Tuỳ chọn +2.5đ)*: `tuychon_danh_tinh_nang_cao(L)` (bắt tên thường, toạ độ không chữ GPS, biển số xe).
- **Xác nhận & Báo cáo:**
  - Kiểm tra **3–4 cờ `hoso`** (ghi rõ tên bảng, khoá dòng, cột).
  - Tổng hợp số liệu từ 3 bạn còn lại để viết **Ô 4 & Quyết định lô** (`Release` / `Hold` / `Rework`) vào `report/team/group_report.md`.

---

### Thành viên 2 — `Tuan-Bach` — DMS (Sự kiện & EAR)
- **Code phụ trách:**
  - `todo3_dms_su_kien_vs_frame(L)`: Đối chiếu 2 chiều `events.csv` ↔ `frames.csv`:
    - Sự kiện `eyes_closed` không được chứa `eye=open`; `yawn`/`phone` phải khớp ≥ 50% số frame.
    - Đoạn frame liên tục đủ dài (`eye=closed ≥ 16`, `mouth=yawn ≥ 30`, `gaze=phone ≥ 30`) mà thiếu sự kiện.
    - Nhãn frame ngoài `GIA_TRI` và 2 sự kiện cùng loại chồng nhau.
  - `todo4_dms_ear(L)`: Tính EAR mắt trái/phải theo từng clip, lấy trung vị lúc `eye=open` làm chuẩn riêng của clip đó, gắn cờ đoạn ≥ 5 frame `eye=open` mà `EAR < 45%` mức mở.
  - *(Tuỳ chọn +2.5đ)*: `tuychon_dms_mar_kich_ban(L)` (MAR cao ≥ 10 frame không phải `yawn`, lệch số sự kiện so với `kich_ban.csv`).
- **Xác nhận cờ (`ket-qua/issue_list.csv`):**
  - Chạy `python src/xem.py ear ...` và `python src/xem.py dms ...` trên `CAB-B01`.
  - Xác nhận **5–6 cờ DMS** (phân biệt rõ lỗi nhãn hay lỗi điểm landmark do lóa kính), lưu ảnh cắt hoặc ghi rõ `clip`, `frame`.

---

### Thành viên 3 — `hungvu208` — Điểm mặt DMS (Bài 3) & Quy tắc AI
- **Code phụ trách:**
  - `todo5_bai3_cau_truc(L)`: Kiểm tra 50 điểm mặt theo `(clip, frame)` — trùng `point_id`, thiếu skeleton, vừa `occluded=1` vừa `outside=1`, đảo trái/phải theo ảnh (`mattrai` 14–21 < `matphai` 22–29; `longmaytrai` 0–4 < `longmayphai` 5–9). Dùng `gop_frame()` gộp đoạn liền nhau.
  - *(Tuỳ chọn +2.5đ)*: `tuychon_bai3_vi_tri(L)` (điểm ngoài hộp mặt, nhảy > 10% bề rộng mặt, thứ tự dọc mắt < mũi < miệng).
- **Quy tắc nhờ AI (`ket-qua/prompt_ai.md` — 10 điểm Rubric):**
  - Dựa theo mẫu [mau/prompt_ai.md](mau/prompt_ai.md), viết prompt đủ 4 phần (bám guideline, không lộ dữ liệu thật/API key).
  - Thử nghiệm và ghi lại kết quả **5 ca sai** và **5 ca đúng**.
- **Xác nhận cờ (`ket-qua/issue_list.csv`):**
  - Xác nhận **4–5 cờ Bài 3** (điểm mặt) trên `CAB-B01` và điền đủ 4 trường.

---

### Thành viên 4 — `hungnv0903` — OMS (Mặt nạ dây an toàn & Pose)
- **Code phụ trách:**
  - `todo6_bai2_mat_na(L)`: Kiểm tra `seatbelt` (`part`/`seat`) — `belt=fastened` mà thiếu mặt nạ `diagonal`, cổ tay (pose 10, 11) `Visible` nằm trong mặt nạ dây chéo (phủ tay), hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn (dùng `PIL.ImageDraw.polygon` + `numpy`).
  - `todo7_bai4_pose(L)`: Kiểm tra 17 điểm pose (`L = trái ảnh = số lẻ`) — `person` thiếu skeleton, `occluded=1` & `outside=1`, dưới 6 điểm `Visible` mà `scope != UNCERTAIN_SCOPE`, đảo L/R vai (7 < 6) & hông (13 < 12) *(không kiểm cổ tay)*.
  - *(Tuỳ chọn +2.5đ)*: `tuychon_oms_nang_cao(L)` (seat theo hông từ `so_do_ghe.json`, dây thiếu căn cứ, `child_seat` lệch ghế / không có trẻ).
- **Xác nhận cờ (`ket-qua/issue_list.csv` — Rất quan trọng):**
  - Chạy `python src/xem.py oms lo/CAB-B01 <image_id>`.
  - **Bắt buộc xác nhận toàn bộ cờ OMS mức `cao`** do script tạo ra + thêm vài mẫu OMS mức khác (tổng ~7–8 dòng), lưu ảnh cắt vào `ket-qua/issue/` nếu đính kèm.

---

## 3. Việc cá nhân (Cả 4 thành viên đều tự làm)
1. **Báo cáo cá nhân:** Tạo tệp `report/team/<MSSV>_<HoTen>.md` (theo mẫu [mau/bao_cao_ca_nhan.md](mau/bao_cao_ca_nhan.md)) và push lên fork nhóm.
2. **Ô 5 tự chấm (5 điểm):** Copy [mau/tu_cham.csv](mau/tu_cham.csv) thành `local/tu_cham_<MSSV>.csv`, điền và **nộp riêng lên LMS** (không push lên Git).
3. **Nộp URL fork public** lên LMS bằng tài khoản cá nhân trước hạn.

---

## 4. Lộ trình thực hiện
1. **Giai đoạn 1 (Trong lớp):** Cả 4 người clone fork về máy; TV1 chạy setup; TV2 làm nhanh **TODO-3 & TODO-4** để kịp báo cáo cuối giờ; TV1, 3, 4 bắt đầu đọc dữ liệu mẫu và làm **TODO-1, 5, 6**.
2. **Giai đoạn 2 (Hoàn thiện code):** Hoàn thiện toàn bộ **TODO-1 → TODO-7** (và phần `+` nếu kịp), merge vào `main`, TV1 chạy `cham_report.py` tinh chỉnh đạt **Recall ≥ 85%, Precision ≥ 75%**.
3. **Giai đoạn 3 (Xác nhận & Nộp bài):** Chạy ra `ket-qua/report_CAB-B01.csv` bản cuối → mở ảnh điền đủ **≥ 20 dòng** `ket-qua/issue_list.csv` → TV3 hoàn thiện `ket-qua/prompt_ai.md` → TV1 chốt `report/team/group_report.md` → tất cả nộp báo cáo cá nhân + Ô 5.
