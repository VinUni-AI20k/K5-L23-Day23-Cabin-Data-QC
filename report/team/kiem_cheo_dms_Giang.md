# Kiểm chéo TODO-3 (DMS) — Nguyễn Trường Giang (`2A202603073`)

- **Người được kiểm chéo:** Lê Tuấn Khôi (`2A202603024`)
- **Phạm vi kiểm:** PR #2 (`0155536` — `todo3_dms_su_kien_vs_frame` và `tests/test_todo3.py`), PR #3 (`599b716` — 5 ảnh bằng chứng DMS và `I-019`–`I-023` trong `ket-qua/issue_list.csv`), và kiểm chứng lại sau khi ghép bản sửa PR #4 (`4b882be`) tại `main` (`da2540f`).

## 1. Kiểm tra mã nguồn TODO-3 (`src/kiem_cabin.py` & `tests/test_todo3.py`)

- **Điểm đạt tốt:**
  - Bao phủ đầy đủ 4 quy tắc bắt buộc của TODO-3 (`su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan`) đúng mã trong `docs/ma-quy-tac.md`.
  - Bắt 100% các lỗi TODO-3 trên cả `CAB-L01` (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`) và `CAB-B01` (`cab_1001`, `cab_1003`, `cab_1004`, `cab_1007`).
  - Có bộ test ranh giới rõ ràng (`50%`, `15/16`, `29/30`, frame bị khuyết).
- **3 cờ nhầm (false positive) phát hiện khi kiểm chéo PR #2 (đã khắc phục tại PR #4 `4b882be`):**
  1. **Sự kiện đảo `start > end` gây cờ nhầm `frame_thieu_su_kien`**: `cab_9003` (`CAB-L01`, đã có `end_nho_hon_start`) và `cab_1002` (`CAB-B01`) bị báo thêm `frame_thieu_su_kien` do bỏ qua khoảng bị đảo khi kiểm độ phủ. → **Đã sửa** bằng cách chuẩn hóa `(min(start, end), max(start, end))` vào `khoang_phu`.
  2. **Sự kiện chớp mắt quá ngắn gây cờ nhầm `su_kien_vs_frame`**: `cab_9004` dòng 6 (`48-53`, 6 frame) và `cab_1005` dòng 8 (`141-146`, 6 frame — đã có `su_kien_qua_ngan`) bị báo thêm `su_kien_vs_frame` ở 1 frame rìa `eye=open`. → **Đã sửa** bằng cách bỏ qua `su_kien_vs_frame` khi `end - start + 1 < toi_thieu`.
  3. **Sự kiện trùng lặp chồng lấn gây cờ nhầm `su_kien_vs_frame` trên `CAB-B01`**: `cab_1007` dòng 10 (`156-194`, chồng lấn dòng 9 `150-185`) có đuôi `189-194` mắt mở thật (EAR ≈ `0.26–0.32`, không phải `nhan_mat_sai`). Vì `su_kien_vs_frame` không khớp mã `chong_lan` trong `cham_report.py`, cờ này có nguy cơ tính là cờ nhầm. → **Đã sửa** bằng cách bỏ qua `su_kien_vs_frame` cho sự kiện chồng lấn trùng lặp (`i in bi_chong`) khi đã có sự kiện hợp lệ trước đó chồng lên nó.
- **Kết quả sau sửa (trên `main` hiện tại):**
  - Toàn bộ unit test đạt (23/23 sau khi thêm test biên TODO-2), không còn cờ nhầm trên `CAB-L01` (**precision bắt buộc 100,0%**, recall 73,1% — 19/26, `33/40` điểm trước khi ghép TODO-4..TODO-7).
- **Lưu ý mở nhỏ về thiết kế:** điều kiện `len(trong_doan) == end - start + 1` (dòng 277) sẽ bỏ qua việc kiểm tỷ lệ `yawn`/`phone` nếu clip bị thiếu 1 frame giữa sự kiện hoặc `end` vượt quá frame cuối; không ảnh hưởng `CAB-L01`/`CAB-B01` (đủ `0..359`), Khôi có thể ghi ngắn vào mục giới hạn nếu cần.

## 2. Kiểm tra 5 bằng chứng ảnh DMS và `I-019`–`I-023` (`ket-qua/issue_list.csv`)

Đã mở trực tiếp cả 5 ảnh PNG trong `ket-qua/issue/` và đối chiếu với `ket-qua/report_CAB-B01.csv` (40 cờ):

| Mã issue | Cờ trong `report_CAB-B01.csv` | Ảnh bằng chứng đã mở kiểm | Kết luận kiểm chéo |
|---|---|---|---|
| `I-019` | `dms · cab_1001 · 286-348 · su_kien_vs_frame` | `xem_cab_1001_f320.png` (miệng ngậm kín `mouth=closed`) | **Đạt** — xác nhận sự kiện dòng 3 bị đặt lệch |
| `I-020` | `dms · cab_1001 · 226-288 · frame_thieu_su_kien` | `xem_cab_1001_f240.png` (miệng mở rộng `mouth=yawn`) | **Đạt** — đúng như Khôi nhận định, cùng lỗi gốc với `I-019` (dời dòng 3 về `226-288`) |
| `I-021` | `dms · cab_1003 · 230-277 · frame_thieu_su_kien` | `xem_cab_1003_f240.png` (mắt nhắm sau kính `eye=closed`) | **Đạt** — thiếu sự kiện `eyes_closed` cho đoạn 48 frame |
| `I-022` | `dms · cab_1004 · 300-304 · gia_tri_khong_hop_le` | `xem_cab_1004_f302.png` (nhãn `gaze=` trống, nhìn thẳng) | **Đạt** — thiếu giá trị `gaze`, cần điền nhãn đúng |
| `I-023` | `dms · cab_1007 · 156-185 · chong_lan` | `xem_cab_1007_f160.png` (mắt nhắm, đeo khẩu trang) | **Đạt** — dòng 9 (`150-185`) và dòng 10 (`156-194`) chồng lấn, xác nhận qua EAR rằng dòng 9 đúng còn dòng 10 bị lệch đuôi sang lúc mắt mở (`189-194`) |

## 3. Việc nhỏ Khôi cần cập nhật trước khi chốt nộp

1. Cập nhật lại [report/team/2A202603024_LeTuanKhoi.md](2A202603024_LeTuanKhoi.md) từ bản nháp sang bản chốt: cập nhật số liệu mới sau PR #4 (**precision 100,0%**, **0 cờ nhầm**, `22+` test đạt) và bổ sung nhận xét về cách xử lý `cab_9003`/`cab_1002` đã được thống nhất.
2. Cân nhắc phối hợp với Phạm Đức Mạnh (TODO-4 EAR) mở xác nhận thêm cờ **`cab_1004` `92-109`** (`su_kien_vs_frame`: `eye=open` nhưng EAR ≈ `0,05` — mắt nhắm thật) để đưa vào `ket-qua/issue_list.csv` cùng bằng chứng chung giữa TODO-3 và TODO-4.
3. Gọn lại 3 dòng tệp tạm cá nhân trong `.gitignore` (`/r_truoc_todo3.csv`, `/r_sau_todo3.csv`, `/report/team/ke_hoach_LeTuanKhoi.md`) trước khi nộp nếu nhóm muốn `.gitignore` sạch chuẩn theo repo gốc (nên để tệp nháp trong `/tam/` hoặc `/local/`).
