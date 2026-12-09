# Phân công công việc — Nhóm 11 (5 thành viên) · Day 23 Cabin Data QC

> Tài liệu phân việc **đã cân tải đều (~20% khối lượng/người)** cho repo `K5-L2-DAY23-Nhom11-CabinDataQC`.  
> Mục tiêu: hoàn thành đủ **100 điểm chính + 10 điểm cộng** theo `RUBRIC.md`, tách rõ dữ liệu đầu vào để 5 người làm song song không bị conflict Git.

---

## 1. Bảng cân tải 5 thành viên (tổng ~27–29 điểm công việc/người)

| Thành viên | Họ tên & MSSV | Code phụ trách (tệp tách riêng) | Kiểm tay | Đầu việc nhóm chính | Tải ước tính (Code / Kiểm / Tài liệu) | Kiểm chéo cho |
| :--- | --- | :--- | :--- | :--- | :---: | :---: |
| **TV1** | **Trương Thành Đức** · `2A202603034` | `TODO-1`, `TODO-2`, `tuychon_danh_tinh_nang_cao`<br>(`src/qc_hoso.py`) | 5–6 cờ **Hồ sơ** (CSV) | Chủ trì **`ket-qua/prompt_ai.md` (10đ)** + điền **`TEAM.md`** | **27đ** (14 / 3 / 10) | TV2 (Vũ) |
| **TV2** | **Trần Trọng Hoàng Vũ** · `2A202603261` | `TODO-3` *(trên lớp)*, `tuychon_dms_mar_kich_ban`<br>(`src/qc_dms_event.py`) | 4 cờ **DMS** (sự kiện/MAR) | **Leader kỹ thuật**: ghép code vào `kiem_cabin.py`, chấm `CAB-L01`, chốt `report_CAB-B01.csv` & soát nộp | **27đ** (15 / 4 / 8) | TV3 (Việt) |
| **TV3** | **Phạm Đức Việt** · `2A202603265` | `TODO-4` *(trên lớp)*, `TODO-5`, `tuychon_bai3_vi_tri`<br>(`src/qc_dms_bai3.py`) | 3–4 cờ **Bài 3 / EAR** + **mẫu ngoài cờ** | Kiểm mẫu **không bị cờ** để ước lượng lỗi lọt cho Ô 4 | **28đ** (21 / 7 / 0) | TV4 (Thái Đức) |
| **TV4** | **Nguyễn Thái Đức** · `2A202603293` | `TODO-6`, 1/2 `tuychon_oms_nang_cao` (`ghe_tre_lech`, `ghe_tre_khong_tre`)<br>(`src/qc_oms_mask.py`) | **1/2 số cờ OMS `cao`** (Bài 1 & 2) | Chủ trì gom & chuẩn hóa **`ket-qua/issue_list.csv` (25đ)** | **28đ** (16 / 6 / 6) | TV5 (Tùng) |
| **TV5** | **Trần Anh Tùng** · `2A202603280` | `TODO-7`, 1/2 `tuychon_oms_nang_cao` (`seat_theo_hong`, `belt_khong_can_cu`)<br>(`src/qc_oms_pose.py`) | **1/2 số cờ OMS `cao`** (Bài 4 & bẫy) | Chủ trì viết **Ô 4 `report/team/group_report.md` (20đ)** + tổng hợp đối chứng điểm cộng | **29đ** (12 / 6 / 11) | TV1 (Thành Đức) |

> **Lý do chia mới đều hơn & gọn hơn:**
> - **Tách `TODO-3` (TV2) và `TODO-4` (TV3)** để trên lớp phút 10–40 có 2 người chạy song song; đồng thời `TODO-4` (EAR) cùng dùng `face_points.csv` với `TODO-5` & `tuychon_bai3_vi_tri` nên TV3 làm rất liền mạch.
> - **Chuyển `prompt_ai.md` (10đ) sang TV1** (vì mảng Hồ sơ code nhẹ và kiểm tay không phải cắt ảnh).
> - **Tách `tuychon_oms_nang_cao` làm đôi theo đúng nguồn dữ liệu**: TV4 làm 2 quy tắc chỉ dùng box (`ghe_tre_*`), TV5 làm 2 quy tắc dùng `pose_points.csv` (`seat_theo_hong`, `belt_khong_can_cu`).
> - **Tách `issue_list.csv` (TV4) và `group_report.md` (TV5)** để không ai bị dồn 45/100đ tài liệu vào phút cuối.

---

## 2. Chi tiết công việc từng thành viên

### TV1 — Trương Thành Đức (`2A202603034`) · Hồ sơ (`hoso`), Prompt AI & `TEAM.md`

**A. Code (`src/qc_hoso.py`)**
- [ ] **`TODO-1` (`todo1_hoso_phieu`)** — báo TV2 bỏ `hoso_thieu_phieu_co_ban` trong `main()` của `src/kiem_cabin.py`:
  - Chỉ kiểm dòng `source == "real"` (không cờ dữ liệu `synthetic`).
  - `consent_id` trống → `quy_tac="thieu_phieu"`, `vi_tri="consent_id"`.
  - Không có trong `phieu_dong_y.csv` → `quy_tac="phieu_khong_ton_tai"`, `vi_tri="consent_id"`.
  - `person_id` trong phiếu khác `person_id` trong manifest → `quy_tac="phieu_sai_nguoi"`, `vi_tri="consent_id"`.
  - Thiếu bất kỳ ô nào trong 6 ô (`muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`), hoặc `nguoi_tick != "nguoi_tham_gia"`, hoặc `trang_thai == "da_rut"` → `quy_tac="phieu_khong_hop_le"`, `vi_tri="consent_id"`.
  - `phan="hoso"`, `doi_tuong=r["file"]`.
- [ ] **`TODO-2` (`todo2_hoso_chia_tap_ma_tran`)**:
  - `synthetic` nằm ở `test` trong `chia_tap.csv` → `doi_tuong=file`, `vi_tri="split"`, `quy_tac="synth_trong_test"`.
  - Một `person_id` xuất hiện ở cả `train` và `test` → `doi_tuong=person_id`, `vi_tri="split"`, `quy_tac="ro_ri_nguoi"`.
  - Ma trận phủ: đếm clip `source == "real"` theo `(phu_kien từ nguoi_tham_gia.csv, light)` so với `muc_tieu.json["muc_tieu_moi_o"]` → thiếu thì cờ `doi_tuong="ma_tran"`, `vi_tri=f"{phu_kien}|{light}"`, `quy_tac="o_thieu"`.
- [ ] **Điểm cộng (+2,5đ) — `tuychon_danh_tinh_nang_cao`**:
  - Tên thật chữ thường / họ phổ biến (`tran.thi.binh_...`) → `quy_tac="danh_tinh_ten_nang_cao"`, `vi_tri="file"` hoặc `"ghi_chu"`.
  - Tọa độ không có chữ `GPS` (vd `10.7769, 106.7009`) và **không cờ nhầm `"GPS tắt"`** → `quy_tac="danh_tinh_gps_nang_cao"`, `vi_tri="ghi_chu"`.
  - Biển số xe (vd `30A-512.34`) → `quy_tac="danh_tinh_bien_so"`, `vi_tri="file"` hoặc `"ghi_chu"`.
  - *Lưu ý*: sửa hoặc thay `hoso_danh_tinh_co_ban` để không cờ nhầm bẫy `"GPS tắt"`.

**B. Kiểm tay & Tài liệu nhóm**
- [ ] Xác nhận **5–6 cờ Hồ sơ** trên `lo/CAB-B01` (ghi rõ tên bảng, khóa dòng và cột kiểm) và gửi TV4 đưa vào `issue_list.csv`.
- [ ] **Chủ trì `ket-qua/prompt_ai.md` (10đ)** theo mẫu `mau/prompt_ai.md`:
  - Chọn 1 quy tắc cụ thể (vd `TODO-1`, `TODO-4` hoặc `tuychon_danh_tinh_nang_cao`), viết đủ **prompt 4 phần** (Dữ liệu vào, Quy tắc chép từ guideline, Kết quả ra, Ràng buộc).
  - Chạy thử bộ test gồm **5 ca sai cố ý (ra đủ 5 cờ)** và **5 ca đúng (ra 0 cờ)**, ghi lại kết quả và chỗ nhóm sửa code AI.
- [ ] Điền đầy đủ **`TEAM.md`** (tên nhóm, lớp, URL fork, MSSV, họ tên, phân việc, kiểm chéo).

---

### TV2 — Trần Trọng Hoàng Vũ (`2A202603261`) · DMS Sự kiện/MAR & Leader kỹ thuật (Tích hợp, Chấm thử, Chốt nộp)

> **Ưu tiên 60 phút trên lớp**: tạo fork + hoàn thành `TODO-3` song song với TV3 làm `TODO-4`.

**A. Code (`src/qc_dms_event.py`)**
- [ ] **`TODO-3` (`todo3_dms_su_kien_vs_frame`)**:
  - Sự kiện → frame: trong sự kiện `eyes_closed` có frame `eye == "open"`; hoặc sự kiện `yawn`/`phone` có `< 50%` số frame `mouth == "yawn"` / `gaze == "phone"` → `quy_tac="su_kien_vs_frame"`, `vi_tri=f"{s}-{t}"`.
  - Frame → sự kiện: dùng `runs()` tìm đoạn liên tục `eye == "closed"` ≥ 16 frame, `mouth == "yawn"` ≥ 30 frame, `gaze == "phone"` ≥ 30 frame không có sự kiện cùng loại phủ ≥ 50% đoạn → `quy_tac="frame_thieu_su_kien"`, `vi_tri=f"{s}-{t}"`.
  - Nhãn frame ngoài `GIA_TRI` (`eye`, `mouth`, `head`, `gaze`) → gộp đoạn bằng `gop_frame()`, `quy_tac="gia_tri_khong_hop_le"`.
  - Hai sự kiện cùng loại trong cùng clip chồng khoảng `[s, t]` → `quy_tac="chong_lan"`.
- [ ] **Điểm cộng (+2,5đ) — `tuychon_dms_mar_kich_ban`**:
  - MAR cao liên tiếp ≥ 10 frame (chỉnh ngưỡng tránh cờ nhầm lúc `mouth == "talk"`) mà `mouth != "yawn"` → `quy_tac="mar_vs_nhan"`, `vi_tri=f"{s}-{t}"`.
  - So số sự kiện trong `events.csv` với `su_kien_ky_vong` trong `kich_ban.csv` (nối qua `manifest.csv` theo `clip + ".mp4"`) → `quy_tac="lech_kich_ban"`, `vi_tri=""` (cờ cấp clip).

**B. Kiểm tay & Tích hợp chốt nộp**
- [ ] Mở `xem.py ear` và `xem.py dms` xác nhận **4 cờ DMS** (sự kiện, MAR), lưu ảnh cắt vào `ket-qua/issue/` và gửi TV4.
- [ ] **Tích hợp & phát hành**:
  - Kiểm tra môi trường `.venv` (`pip install -r requirements.txt`) và chạy baseline trên `luyen/CAB-L01`.
  - Ghép 5 mô-đun vào `src/kiem_cabin.py` (bỏ `hoso_thieu_phieu_co_ban`), chạy `python -m unittest discover -s tests`.
  - Chấm trên `luyen/CAB-L01` bằng `src/cham_report.py` đến khi đạt **Recall ≥ 85%, Precision ≥ 75%** phần bắt buộc.
  - Chạy lệnh tạo bản chốt `ket-qua/report_CAB-B01.csv`, kiểm `git status --short` trước khi push cuối.

---

### TV3 — Phạm Đức Việt (`2A202603265`) · DMS Bài 3 (EAR & Landmark 50) & Kiểm mẫu ngoài cờ

> **Ưu tiên 60 phút trên lớp**: làm `TODO-4` song song với TV2 làm `TODO-3`.

**A. Code (`src/qc_dms_bai3.py`)**
- [ ] **`TODO-4` (`todo4_dms_ear`)**:
  - Tính `ear_mat(diem, "mattrai")` và `ear_mat(diem, "matphai")` từng frame.
  - Mức mở mắt từng clip = `median(EAR các frame eye == "open")` **xét riêng từng mắt**.
  - Cờ đoạn liên tiếp ≥ 5 frame có `eye == "open"` mà EAR `< 45%` mức mở → `quy_tac="ear_vs_nhan"`, `vi_tri=f"{s}-{t}"`.
  - *Bẫy*: không dùng ngưỡng cứng `0.2` (clip đeo kính mở mắt ~0.21 sẽ bị cờ nhầm).
- [ ] **`TODO-5` (`todo5_bai3_cau_truc`)** — gộp các frame liền nhau bằng `gop_frame()`:
  - Trùng `point_id` trong cùng `group` → `quy_tac="trung_point_id"`.
  - Thiếu hẳn 1 skeleton trong `SKELETON` → `quy_tac="thieu_skeleton"`.
  - Điểm vừa `occluded == "1"` vừa `outside == "1"` → `quy_tac="occ_va_out"` *(khẩu trang chỉ có `outside == "1"` là hợp lệ)*.
  - Đảo trái/phải **THEO ẢNH**: `mean_x(mattrai 14–21) >= mean_x(matphai 22–29)` hoặc `mean_x(longmaytrai 0–4) >= mean_x(longmayphai 5–9)` → `quy_tac="dao_trai_phai"`.
- [ ] **Điểm cộng (+2,5đ) — `tuychon_bai3_vi_tri`**:
  - Điểm không `outside` nằm ngoài hộp mặt `(face_x1, face_y1, face_x2, face_y2)` → `quy_tac="diem_ngoai_hop"`.
  - Tâm skeleton nhảy `> 10%` bề rộng mặt giữa 2 frame liên tiếp → `quy_tac="nhay_diem"`.
  - Thứ tự dọc mắt < mũi < miệng bị đảo (`muc="thap"`, mặt ngửa với camera táp-lô là hợp lệ) → `quy_tac="thu_tu_doc"`.

**B. Kiểm tay & Kiểm lỗi lọt**
- [ ] Mở `xem.py dms` / `xem.py ear` xác nhận **3–4 cờ Bài 3 & EAR** trên `lo/CAB-B01`, lưu ảnh cắt vào `ket-qua/issue/` và gửi TV4.
- [ ] **Kiểm mẫu ngoài cờ** cho Ô 4: chọn 4–5 ảnh OMS và 2–3 đoạn clip DMS **không bị script gắn cờ**, kiểm tay tìm lỗi lọt và gửi số liệu chi tiết cho TV5 đưa vào `group_report.md`.

---

### TV4 — Nguyễn Thái Đức (`2A202603293`) · OMS Bài 2 (Mặt nạ dây), Ghế trẻ em & Chủ trì `issue_list.csv`

> **Lưu ý chung OMS**: Camera trần nhìn về phía sau → **S1 (ghế lái) và S3 nằm bên phải ảnh**. Luôn lấy tọa độ vùng ghế từ `oms/so_do_ghe.json`. Mọi box `age=child` có `can_review=true` là hợp lệ, không phải lỗi.

**A. Code (`src/qc_oms_mask.py`)**
- [ ] **`TODO-6` (`todo6_bai2_mat_na`)** — dùng `PIL.ImageDraw.polygon` + `numpy`:
  - `person` có `belt == "fastened"` nhưng ghế `seat` đó không có mặt nạ `seatbelt` `part == "diagonal"` → `quy_tac="thieu_mat_na"`, `vi_tri=f"ann={person_id}"`.
  - Cổ tay `point` 10 hoặc 11 Visible (`x != ""`, `occluded == "0"`, `outside == "0"`) nằm trong polygon mặt nạ `seatbelt` `part == "diagonal"` cùng ghế → `quy_tac="mat_na_phu_tay"`, `vi_tri=f"ann={mask_id};{person_id}"`.
  - Hai mặt nạ `seatbelt` trong cùng ảnh giao nhau `> 30%` diện tích mặt nạ nhỏ hơn → `quy_tac="mat_na_trung"`, `vi_tri=f"ann={id1};{id2}"`.
- [ ] **1/2 Điểm cộng OMS nâng cao (+1,25đ)** — phần box `child_seat`:
  - `person` nằm trong box `child_seat` nhưng khác thuộc tính `seat` → `quy_tac="ghe_tre_lech"`, `vi_tri=f"ann={person_id};{cs_id}"`.
  - `child_seat` không có `person` (`age=child`) cùng ghế → `quy_tac="ghe_tre_khong_tre"`, `muc="thap"`, `vi_tri=f"ann={cs_id}"`.

**B. Kiểm tay & Chủ trì `ket-qua/issue_list.csv` (25đ)**
- [ ] Mở `xem.py oms` xác nhận **1/2 tổng số cờ OMS mức `cao`** (ưu tiên Bài 1 & Bài 2) trên `lo/CAB-B01`, lưu ảnh cắt vào `ket-qua/issue/`.
- [ ] **Chủ trì `ket-qua/issue_list.csv`** từ mẫu `mau/issue_list.csv`:
  - Xóa 2 dòng ví dụ mẫu (`I-001`, `I-002`).
  - Gom đủ phần kiểm tay của TV1–TV5: **≥ 20 cờ**, bắt buộc đủ **100% cờ OMS mức `cao`** trong `ket-qua/report_CAB-B01.csv`.
  - Soát chuẩn từng cột: `anh_cat_hoac_toa_do` (đường dẫn tương đối `ket-qua/issue/...` hoặc khóa bảng), `bai_phien_ban_dieu_khoan`, `quyet_dinh` (phân biệt `loi_that` và hợp lệ), `viec_can_lam`, `nguoi_xu_ly`, `quy_tac_script`.
  - Gửi bảng thống kê số cờ mở / lỗi thật / hợp lệ cho TV5 viết Ô 4.

---

### TV5 — Trần Anh Tùng (`2A202603280`) · OMS Bài 4 (Pose 17 điểm), OMS theo Pose & Chủ trì Ô 4 `group_report.md`

**A. Code (`src/qc_oms_pose.py`)**
- [ ] **`TODO-7` (`todo7_bai4_pose`)** — `L = số lẻ = bên trái ảnh`, `R = số chẵn = bên phải ảnh`:
  - `person` không có pose nào trong `L["pose"]` → `quy_tac="thieu_pose"`, `vi_tri=f"ann={person_id}"`.
  - Điểm pose vừa `occluded == "1"` vừa `outside == "1"` → `quy_tac="pose_occ_out"`, `vi_tri=f"ann={person_id}"`.
  - Số điểm Visible `< NGUONG_POSE_VISIBLE` (6) **và** vẫn còn ít nhất 1 mốc đầu (`point` 1–5) mà `scope != "UNCERTAIN_SCOPE"` → `quy_tac="pose_thieu_scope"`, `vi_tri=f"ann={person_id}"`.
  - Đảo L/R theo ảnh trên **vai và hông**: `x(7) >= x(6)` hoặc `x(13) >= x(12)` → `quy_tac="pose_dao_lr"`, `vi_tri=f"ann={person_id}"`. **KHÔNG kiểm cổ tay 10/11** (khoanh tay là hợp lệ).
- [ ] **1/2 Điểm cộng OMS nâng cao (+1,25đ)** — phần dùng `pose_points.csv`:
  - **Seat theo hông**: trung điểm hông (`point` 12–13) nằm trong vùng ghế nào của `so_do_ghe.json`; nếu khác `seat` của `person` → `quy_tac="seat_theo_hong"`, `vi_tri=f"ann={person_id}"`.
  - **Dây thiếu căn cứ**: `belt == "fastened"` nhưng cả hai vai (`point` 6–7) không Visible và không có mặt nạ dây nhìn thấy → `quy_tac="belt_khong_can_cu"`, `vi_tri=f"ann={person_id}"` *(tránh cờ nhầm ca che chân nhưng thấy dây)*.

**B. Kiểm tay & Chủ trì `report/team/group_report.md` (20đ)**
- [ ] Mở `xem.py oms` xác nhận **1/2 tổng số cờ OMS mức `cao`** (ưu tiên Bài 4 Pose & ca bẫy hợp lệ), lưu ảnh cắt vào `ket-qua/issue/` và gửi TV4.
- [ ] **Chủ trì Ô 4 trong `report/team/group_report.md`**:
  - Bảng *Máy quét gì*: điền số dòng/clip/ảnh/nhãn, tổng cờ và cờ mức `cao` khớp **100%** với `ket-qua/report_CAB-B01.csv`.
  - Mục *Người xem gì*: tổng hợp từ TV4 (số cờ mở, lỗi thật, hợp lệ, precision ước lượng) và TV3 (mẫu kiểm ngoài cờ, ước lượng lỗi lọt).
  - Mục *Rủi ro đã biết*: liệt kê lỗi script không thấy được, quy tắc còn dễ báo nhầm, kèm tóm tắt **mẫu hợp lệ đối chứng và giới hạn** của 4 nhóm điểm cộng (để lấy trọn phần +1đ/nhóm).
  - Mục *Quyết định lô*: thống nhất cả nhóm chọn **Release / Hold / Rework**, dẫn mã `I-xxx` từ `issue_list.csv` và ghi rõ việc phải xử lý trước khi giao khách.

---

## 3. Đầu việc cá nhân bắt buộc (Cả 5 thành viên)

- [ ] **Báo cáo cá nhân**: tạo tệp đúng tên theo từng thành viên (copy từ `mau/bao_cao_ca_nhan.md`), nêu rõ phần việc, dẫn quy tắc/issue đã làm và 1 cờ kiểm tay hoặc lỗi có thể bỏ lọt:
  - `report/team/2A202603034_TruongThanhDuc.md`
  - `report/team/2A202603261_TranTrongHoangVu.md`
  - `report/team/2A202603265_PhamDucViet.md`
  - `report/team/2A202603293_NguyenThaiDuc.md`
  - `report/team/2A202603280_TranAnhTung.md`
- [ ] **Ô 5 tự chấm (5đ)**: copy `mau/tu_cham.csv` thành `local/tu_cham_<MSSV>.csv` *(Git tự bỏ qua)*, điền đủ điểm, bằng chứng 1 câu và việc cụ thể trước Day 24.
- [ ] **Nộp LMS cá nhân**: nộp **URL fork public** (`https://github.com/thanhduc270998/K5-L2-DAY23-Nhom11-CabinDataQC`) + tải riêng **`local/tu_cham_<MSSV>.csv`** trước hạn.

---

## 4. Quy trình Git & Mốc tiến độ 3 giai đoạn

### Nhánh Git độc lập (không đụng cùng file)
- `feat/hoso` (TV1 · Trương Thành Đức) → `src/qc_hoso.py`
- `feat/dms-event` (TV2 · Trần Trọng Hoàng Vũ) → `src/qc_dms_event.py`
- `feat/dms-bai3` (TV3 · Phạm Đức Việt) → `src/qc_dms_bai3.py`
- `feat/oms-mask` (TV4 · Nguyễn Thái Đức) → `src/qc_oms_mask.py`
- `feat/oms-pose` (TV5 · Trần Anh Tùng) → `src/qc_oms_pose.py`

TV2 merge 5 nhánh vào `main` và gọi trong `src/kiem_cabin.py`. **Tuyệt đối không chỉnh sửa tệp trong `lo/` và `luyen/`.**

### 3 giai đoạn
1. **Trên lớp (60 phút)**:
   - TV1 mời đủ 4 thành viên vào fork public và bắt đầu `TODO-1`; TV2 cài `.venv` & code `TODO-3`; TV3 code song song `TODO-4` → chạy `cham_report.py` lấy số liệu trước/sau.
   - TV4 & TV5 chạy trên `lo/CAB-B01`, mở 5 cờ DMS ghi nháp 5 dòng issue cho checkpoint phút 40–55.
2. **Hoàn thiện Script & Chấm trên `CAB-L01`**:
   - TV1–TV5 xong toàn bộ `TODO-1` → `TODO-7` + 4 phần điểm cộng.
   - TV2 tích hợp, chạy `unittest`, chấm `luyen/CAB-L01` đạt **Recall ≥ 85%, Precision ≥ 75%**, rồi đóng băng script và xuất `ket-qua/report_CAB-B01.csv`.
3. **Kiểm tay, Báo cáo & Chốt nộp**:
   - Cả 5 người xác nhận cờ theo phần được giao và gửi ảnh vào `ket-qua/issue/`.
   - TV1 chốt `ket-qua/prompt_ai.md` & `TEAM.md`; TV3 hoàn tất kiểm mẫu ngoài cờ; TV4 chốt `ket-qua/issue_list.csv`; TV5 chốt `report/team/group_report.md`.
   - Cả 5 người đẩy `report/team/<MSSV>_<HoTen>.md` lên fork.
   - TV2 chạy lệnh chốt cuối trước khi nộp:
     ```sh
     python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
     git status --short
     ```

---

## 5. Checklist soát hồ sơ nộp (TV2 kiểm cuối, TV1 đối chiếu)

- [ ] `TEAM.md` đủ tên nhóm, lớp, URL fork public, 5 thành viên & bảng phụ trách.
- [ ] `src/kiem_cabin.py` + các mô-đun `src/qc_*.py` chạy sạch, đã bỏ `hoso_thieu_phieu_co_ban`, qua `unittest`.
- [ ] `ket-qua/report_CAB-B01.csv` khớp đúng commit cuối trên fork.
- [ ] `ket-qua/issue_list.csv` có ≥ 20 cờ đã xác nhận, đủ 100% cờ OMS mức `cao`, đã xóa dòng ví dụ; ảnh đính kèm trong `ket-qua/issue/`.
- [ ] `ket-qua/prompt_ai.md` đủ prompt 4 phần + test 5 sai / 5 đúng + ghi chú sửa code AI.
- [ ] `report/team/group_report.md` khớp 100% số liệu `report_CAB-B01.csv` và có quyết định lô dẫn mã issue.
- [ ] Đủ 5 tệp `report/team/<MSSV>_<HoTen>.md`.
- [ ] Không sửa `lo/` hay `luyen/`, không push `local/` hay `tu_cham_*.csv`.
- [ ] Cả 5 thành viên đã nộp URL fork public + tệp Ô 5 cá nhân trên LMS trước hạn.
