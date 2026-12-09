# Nhờ trợ lý AI viết một quy tắc kiểm — Bài 4 (`pose_dao_lr`)

- **Người thực hiện:** Hùng (Nhóm 1)
- **Quy tắc chọn làm:** `pose_dao_lr` — Kiểm tra đảo trái/phải của vai `(6, 7)` và hông `(12, 13)` theo tọa độ ảnh (Bài 4 · Human Pose 17 điểm).
- **Bảo mật dữ liệu:** Chỉ cung cấp schema cột và các dòng tọa độ số mô phỏng đã giả danh hóa; **không** dán ảnh mặt hay video vào trợ lý AI.

---

## 1. Prompt đã dùng (đủ 4 phần)

> Hãy viết một hàm kiểm tra quy tắc `pose_dao_lr` bằng Python theo đúng 4 phần sau:
>
> 1. **Dữ liệu vào**:
>    - Tệp `oms/pose_points.csv` gồm các cột: `image_id, person_ann_id, point, x, y, occluded, outside, scope`.
>    - Đơn vị: `x, y` tính bằng pixel theo trục ảnh (trái sang phải tăng dần theo `x`), có thể rỗng `""` khi `outside="1"`; `point` là số nguyên `1..17`; `occluded` và `outside` nhận `"0"` hoặc `"1"`.
>    - Liên kết với box lớp `person` trong `oms/instances_default.json` (COCO 1.0) qua khóa `person_ann_id`.
> 2. **Quy tắc (chép từ guideline Day 22 · Bài 4 — Human Pose 17 điểm)**:
>    - Đánh số 1–17; **L = bên trái ảnh = số lẻ**, **R = bên phải ảnh = số chẵn**: `6: vai_R`, `7: vai_L`, `12: hang_R`, `13: hang_L`.
>    - Với mỗi `person`, kiểm tra 2 cặp `(6, 7)` và `(12, 13)`: khi cả 2 điểm của cặp có tọa độ (`x != ""`) và không nằm ngoài khung (`outside == "0"`), bắt buộc thỏa `x(7) < x(6)` và `x(13) < x(12)`.
>    - Nếu vi phạm một hoặc cả hai cặp, gắn đúng **1 cờ** cho `person_ann_id` đó.
>    - **Không kiểm tra cổ tay `(10, 11)`** hoặc khuỷu/gối/cổ chân vì người khoanh tay bắt chéo cổ tay là hợp lệ.
> 3. **Kết quả ra**:
>    - Thêm dòng vào `ket-qua/report_CAB-B01.csv` qua hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` với `phan="oms"`, `doi_tuong=image_id`, `vi_tri=f"ann={person_ann_id}"`, `quy_tac="pose_dao_lr"`, `muc="cao"`, `bai="Bài 4"`, và `chi_tiet` nêu rõ cặp bị đảo cùng giá trị `x`.
> 4. **Ràng buộc**:
>    - Chỉ dùng thư viện chuẩn Python (`csv`, `math`, `statistics`), không đọc ảnh/video.
>    - Phần logic quy tắc dưới 15 dòng.

---

## 2. Đoạn code quy tắc sau khi rà soát (9 dòng, trong `todo7_bai4_pose` của `src/kiem_cabin.py`)

```python
dao = []
for r_id, l_id, ten_cap in ((6, 7, "vai"), (12, 13, "hong")):
    if r_id in pts and l_id in pts:
        pr, pl = pts[r_id], pts[l_id]
        if pr["x"] != "" and pl["x"] != "" and pr["outside"] == "0" and pl["outside"] == "0":
            if float(pl["x"]) >= float(pr["x"]):
                dao.append(f"{ten_cap}(x{l_id}={pl['x']}>=x{r_id}={pr['x']})")
if dao:
    flag("oms", img, f"ann={aid}", "pose_dao_lr", "cao", "Bài 4",
         "đảo L/R theo ảnh: " + ", ".join(dao))
```

---

## 3. Kết quả chạy thử thực tế (5 ca SAI cố ý và 5 ca ĐÚNG hợp lệ)

Chạy kiểm thử trực tiếp trên bộ dữ liệu mô phỏng gồm 5 ca sai cố ý và 5 ca đúng hợp lệ bằng Python (`.venv\Scripts\python.exe`):

### Bộ 5 ca SAI cố ý — Kết quả thực tế: **5/5 cờ (đạt)**

| Mã ca | Mô tả ca thử (tọa độ giả danh hóa) | Kỳ vọng | Thực tế | Chi tiết cờ sinh ra |
|---|---|---|---|---|
| `SAI-1` | Đảo cả vai và hông (`x6=888.5, x7=1062.3`; `x12=916.4, x13=1030.9`) | 1 cờ | **1 cờ** | `vai(x7>=x6), hong(x13>=x12)` |
| `SAI-2` | Chỉ đảo vai 6/7 (`x6=220.0, x7=390.0`), hông đúng (`x12=360.0, x13=250.0`) | 1 cờ | **1 cờ** | `vai(x7>=x6)` |
| `SAI-3` | Chỉ đảo hông 12/13 (`x12=245.0, x13=365.0`), vai đúng (`x6=390.0, x7=220.0`) | 1 cờ | **1 cờ** | `hong(x13>=x12)` |
| `SAI-4` | Đảo vai 6/7 (`x6=602.0, x7=678.0`) trong khi hông `outside=1` (`x=""`) | 1 cờ | **1 cờ** | `vai(x7>=x6)` |
| `SAI-5` | Đảo hông 12/13 khi bị che khuất (`occluded=1, outside=0`, `x12=620.2, x13=663.7`), vai đúng | 1 cờ | **1 cờ** | `hong(x13>=x12)` |

### Bộ 5 ca ĐÚNG hợp lệ — Kết quả thực tế: **0/5 cờ (đạt)**

| Mã ca | Mô tả ca thử (tọa độ giả danh hóa) | Kỳ vọng | Thực tế | Ghi chú |
|---|---|---|---|---|
| `DUNG-1` | Ngồi bình thường (`x7=887.6 < x6=1059.7`, `x13=918.4 < x12=1031.1`) | 0 cờ | **0 cờ** | Đúng thứ tự L/R theo ảnh |
| `DUNG-2` | **Khoanh tay bắt chéo cổ tay** (`x11=326.4 > x10=284.7`), vai & hông đúng (`x7=221.3 < x6=393.2`, `x13=251.4 < x12=361.1`) | 0 cờ | **0 cờ** | Không báo nhầm ca khoanh tay hợp lệ |
| `DUNG-3` | Một bên hông `outside=1` (`x13=""`), vai đúng (`x7=906.9 < x6=1015.7`) | 0 cờ | **0 cờ** | Không lỗi `ValueError` khi `x` rỗng |
| `DUNG-4` | Vai và hông đều `occluded=1, outside=0` nhưng thứ tự L/R vẫn đúng (`x7=906.9 < x6=1015.7`, `x13=910.0 < x12=996.1`) | 0 cờ | **0 cờ** | Giữ nguyên, không báo nhầm |
| `DUNG-5` | Ngồi nghiêng lệch trái khung ảnh, vai & hông vẫn đúng (`x7=180.5 < x6=265.0`, `x13=195.0 < x12=258.2`) | 0 cờ | **0 cờ** | Giữ nguyên, không báo nhầm |

### Kiểm chứng bổ sung trên lô luyện `luyen/CAB-L01`
Chạy `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` và `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`:
- Bắt trúng **1/1** lỗi `pose_dao_lr` (`image_id=10, ann=54`, đáp án `CAB-L01-023`).
- Không báo nhầm ca hợp lệ khoanh tay (`image_id=11, ann=63`, đáp án `CAB-L01-024`).

---

## 4. Các chỗ cần kiểm tra / chỉnh tay & giới hạn còn lại

1. **Chỉnh phạm vi cặp điểm kiểm tra:** Nếu để AI tự duyệt toàn bộ `CAP_POSE` (gồm cả `8/9`, `10/11`, `14/15`, `16/17`), script sẽ báo nhầm ca `DUNG-2` (khoanh tay bắt chéo cổ tay). Đã khóa chặt vòng lặp chỉ kiểm 2 cặp `((6, 7), (12, 13))` theo đúng guideline.
2. **Xử lý tọa độ rỗng khi `outside="1"`:** Bổ sung điều kiện `pr["x"] != "" and pl["x"] != "" and pr["outside"] == "0" and pl["outside"] == "0"` trước khi ép `float(...)` để tránh văng `ValueError` ở các ca như `SAI-4` và `DUNG-3`, đồng thời vẫn bắt được lỗi đảo nhãn ở các điểm `occluded="1"` (như `SAI-5`).
3. **Gộp cờ theo từng `person_ann_id`:** Đưa các cặp lỗi vào danh sách `dao` rồi chỉ gọi `flag(...)` 1 lần/người, tránh sinh 2 cờ trùng `ann=<id>` khi một người bị đảo cả vai lẫn hông (`SAI-1`).
4. **Giới hạn / ca có thể còn nhầm:** Quy tắc dựa hoàn toàn vào hoành độ `x` của vai và hông trên ảnh; nếu người trong cabin quay lưng hoàn toàn hoặc xoay ngang gần 90° so với camera trần, script vẫn có thể báo cờ → luôn phải mở ảnh bằng `python src/xem.py oms <lo> <image_id>` để xác nhận bằng mắt trước khi kết luận lỗi thật.
