# Quy tắc QC nhờ trợ lý AI viết — `ear_vs_nhan` (TODO-4 · DMS × Bài 3)

- **Thành viên thực hiện:** Hoàng Thuận Thiên (`2A202603270` · Role B — DMS)
- **Nhóm:** SongDai (K5-L2)
- **Vị trí cài đặt trong repo:** `todo4_dms_ear` trong [src/qc_dms.py](../src/qc_dms.py)

---

## 1. Prompt gửi trợ lý AI (đủ 4 phần chuẩn Day 23)

> **1. Dữ liệu vào:**
> - `dms/frames.csv`: các cột `clip, frame, eye, mouth, head, gaze, can_review` (đã nạp vào `L["frames"][clip]`, sắp xếp tăng dần theo `int(frame)`, tốc độ 30 fps, khoảng `start-end` tính cả hai đầu).
> - `dms/face_points.csv`: các cột `clip, frame, point_id, x, y, occluded, outside` (truy cập qua hàm `diem_dung_duoc(L, clip, frame)` trả về `dict[point_id -> (x, y)]` bỏ các điểm trống hoặc `outside == "1"`).
> - Đã có sẵn hàm tiện ích từ `cabin_chuan.py`: `ear_mat(diem, mat)` với `mat in ("mattrai", "matphai")` và `runs(day_bool)`.
>
> **2. Quy tắc (chép từ guideline Day 21 & Day 23, không tự suy đoán):**
> - Trái/phải tính theo ảnh: `mattrai` gồm điểm `14–21` (khoé `14, 18`, cặp đứng `15–21` và `17–19`); `matphai` gồm điểm `22–29` (khoé `22, 26`, cặp đứng `23–29` và `25–27`).
> - Ngưỡng EAR **phải tính riêng cho từng clip và từng mắt** (vì người đeo kính có EAR lúc mở thấp hơn, dùng ngưỡng cứng sẽ cờ nhầm cả clip):
>   - Mức "mắt mở" của clip = `statistics.median` của giá trị `ear_mat(diem, mat)` trên tất cả các frame có `eye == "open"` và EAR hợp lệ (`not None`) của chính clip đó.
> - Gắn cờ mọi đoạn liên tiếp **≥ 5 frame** thỏa mãn `eye == "open"` và `EAR < 0.45 * trung_vi_mo` (xét riêng từng mắt; nếu hai mắt chồng đoạn thì gộp để không báo trùng).
>
> **3. Kết quả ra:**
> - Gọi hàm `flag("dms", clip, f"{start}-{end}", "ear_vs_nhan", "cao", "DMS × Bài 3", chi_tiet)` để ghi dòng vào `ket-qua/report_CAB-B01.csv` với đủ 7 cột: `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
>
> **4. Ràng buộc:**
> - Chỉ dùng thư viện chuẩn Python (`statistics`, `math`, `csv`) và các hàm sẵn có trong `cabin_chuan.py`.
> - Không đọc ảnh hay video, không dùng OpenCV/PIL.
> - Bảo mật dữ liệu: **không dán ảnh mặt hay video vào trợ lý AI**, chỉ truyền tên cột và mô tả cấu trúc dữ liệu giả danh hoá.

---

## 2. Thử trước khi tin — Bộ thử 5 ca SAI cố ý & 5 ca ĐÚNG

Chạy kiểm thử trực tiếp hàm `todo4_dms_ear(L, flag, diem_dung_duoc)` trên 10 kịch bản tổng hợp (mỗi clip 60 frame, 30 fps) trước khi đưa vào chạy trên lô luyện và lô chấm.

### 2.1. Năm ca SAI cố ý (kỳ vọng: 5/5 cờ)

| Mã ca | Mô tả dữ liệu đầu vào giả lập | Kỳ vọng | Kết quả script | Đoạn cờ xuất ra |
| --- | --- | --- | --- | --- |
| `S1` | Cả 2 mắt mở `EAR=0.30`, nhưng đoạn frame `30-41` (12 frame) mắt nhắm thật `EAR=0.05` mà nhãn vẫn ghi `eye=open` | 1 cờ (`30-41`) | **1 cờ** | `30-41` |
| `S2` | Đúng ngưỡng tối thiểu 5 frame (`30-34`): `matphai` bình thường (`0.30`), chỉ `mattrai` tụt `EAR=0.08` (< 45% của `0.30` = `0.135`) khi `eye=open` (mô phỏng lệch landmark do lóa kính) | 1 cờ (`30-34`) | **1 cờ** | `30-34` |
| `S3` | Người đeo kính có trung vị mở thấp (`0.21`), đoạn `30-37` (8 frame) `eye=open` nhưng EAR tụt xuống `0.06` (< 45% của `0.21` = `0.0945`) | 1 cờ (`30-37`) | **1 cờ** | `30-37` |
| `S4` | Chỉ `matphai` tụt `EAR=0.10` (< 45% của `0.28` = `0.126`) trong 6 frame liên tiếp (`30-35`) khi `eye=open` | 1 cờ (`30-35`) | **1 cờ** | `30-35` |
| `S5` | Đoạn cuối sự kiện nhắm mắt: `22-41` nhãn đúng `eye=closed` (`EAR=0.04`), nhưng `42-59` (18 frame) mắt vẫn nhắm (`EAR=0.04`) mà nhãn đổi sớm sang `eye=open` | 1 cờ (`42-59`) | **1 cờ** | `42-59` |

**Tổng bộ ca SAI:** `5 / 5` cờ đúng vị trí (Recall = 100%).

### 2.2. Năm ca ĐÚNG đối chứng (kỳ vọng: 0/5 cờ)

| Mã ca | Mô tả dữ liệu đầu vào giả lập | Kỳ vọng | Kết quả script | Ghi chú |
| --- | --- | --- | --- | --- |
| `D1` | Người bình thường mở mắt đều toàn clip (`EAR=0.30`, `eye=open`) | 0 cờ | **0 cờ** | Hợp lệ |
| `D2` | Người đeo kính mở mắt có EAR thấp hơn bình thường (`EAR=0.21` toàn clip, `eye=open`) | 0 cờ | **0 cờ** | Không bị cờ nhầm như ngưỡng cứng `0.20` |
| `D3` | Mắt nhắm thật (`EAR=0.05`) 30 frame liên tiếp (`20-49`) và nhãn đúng `eye=closed` | 0 cờ | **0 cờ** | Nhãn khớp EAR |
| `D4` | Nhiễu ngắn chỉ **4 frame** liên tiếp (`30-33`) có `eye=open` và `EAR=0.08` (< ngưỡng tối thiểu 5 frame) | 0 cờ | **0 cờ** | Đúng ngưỡng biên ≥ 5 frame |
| `D5` | Mất điểm mắt (`outside=1` → `ear_mat` trả `None`) trong 10 frame (`25-34`) khi `eye=open` | 0 cờ | **0 cờ** | Không crash, không cờ nhầm |

**Tổng bộ ca ĐÚNG:** `0 / 5` cờ nhầm (False Positive = 0).

---

## 3. Những chỗ đã tự kiểm tra & chỉnh sửa từ code AI gợi ý

1. **Gộp đoạn chồng giữa 2 mắt để tránh cờ trùng:** Bản AI ban đầu gọi `flag(...)` độc lập trong vòng lặp `for mat in ("mattrai", "matphai")`, khiến khi cả 2 mắt cùng nhắm (như `cab_9004` frame `142-159` và `cab_1004` frame `92-109`) sinh ra 2 dòng cờ giống hệt nhau. Mình đã bổ sung bước gộp đoạn chồng nhau giữa `mattrai` và `matphai` (vẫn xét ngưỡng từng mắt độc lập để bắt được ca lóa 1 bên kính như `cab_1003` frame `154-171`).
2. **Đổi chỉ số mảng `runs()` sang số frame thực tế:** Hàm `runs()` trả về chỉ số danh sách `0..N-1`; cần quy đổi lại bằng `int(frames[i]["frame"])` để đảm bảo đúng số frame kể cả khi `frames.csv` không bắt đầu từ `0`.
3. **Bảo vệ biên khi `ear_open` rỗng hoặc `med <= 0`:** Thêm kiểm tra `if not ear_open` và `if med <= 0: continue` để tránh lỗi `StatisticsError` khi toàn bộ clip bị che mắt (`outside=1`).
4. **Kiểm chứng thực tế trên lô luyện & lô chấm:**
   - Trên `luyen/CAB-L01`: bắt đúng `CAB-L01-009` (`cab_9004`, `142-159`) và **không cờ nhầm** ca đeo kính hợp lệ `CAB-L01-005` (`cab_9002`, EAR mở ~ 0.21).
   - Trên `lo/CAB-B01`: bắt được 2 ca thật rõ ràng — `cab_1003` (`154-171`, lỗi lệch landmark `mattrai` do lóa kính) và `cab_1004` (`92-109`, lỗi gán `eye=open` khi mắt đang nhắm).
