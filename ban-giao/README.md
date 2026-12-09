# Bàn giao trên nhánh main

Mỗi người push trực tiếp main và chỉ cập nhật thư mục MSV của mình. Không cần nhánh riêng hoặc Pull Request. Lead phụ trách script, kết quả và báo cáo chung.

| Người | Thư mục | Phần code |
| --- | --- | --- |
| Vũ Hoàng Nam | 2A202603268 | TODO-1/2 |
| Lê Văn Khởi | 2A202603290 | TODO-3/4/5 |
| Hoàng Quốc Mạnh | 2A202603219 | TODO-7 |
| Vũ Tiến Vinh | 2A202603269 | TODO-6 |

## Tên tệp thống nhất

```text
ban-giao/<MSV>/
    README.md               # Tiến độ, cách thử, hạn chế, kết quả kiểm chéo
    todo.py                 # Chỉ hàm TODO được giao và helper cần thiết
    report_CAB-L01.csv       # Report sau khi thử phần mình
    grader_CAB-L01.txt       # Log chấm lô luyện
    issue_list.csv          # Cùng cột với mau/issue_list.csv
    bao_cao_ca_nhan.md       # Lead chuyển sang report/team/ khi tích hợp
    issue/                  # Ảnh bằng chứng, nếu có
    prompt_ai.md            # Nam tổng hợp; các bạn có thể gửi phần thử liên quan
```

Không tạo tệp kết quả giả hoặc tệp rỗng để cho đủ bộ. Ghi rõ tệp chưa có trong README cá nhân.

Giữ nguyên tên và tham số hàm TODO trong src/kiem_cabin.py. todo.py là phần code bàn giao để lead tích hợp, chưa phải checker độc lập. Ghi rõ import/helper cần thiết; dùng flag của checker chung, không tạo danh sách FLAGS riêng. Không import thêm một bản kiem_cabin khác để ghi cờ.

Để thử ở máy mình, chép các hàm vào đúng vị trí trong src/kiem_cabin.py rồi chạy checker/grader theo README gốc. Chỉ stage thư mục bàn giao; bản sửa src/kiem_cabin.py ở máy không được đưa vào commit cá nhân. Ghi phiên bản script nền, lệnh chạy và những hàm đã thay vào README để lead tái tạo kết quả. Không dùng git add . hoặc git commit -a.

Issue đặt mã I-<MSV>-001, I-<MSV>-002...; ảnh dùng đường dẫn từ gốc repo, ví dụ ban-giao/2A202603290/issue/dms_01.png. Báo cáo và log của cá nhân không thay cho kết quả tích hợp cuối.

## Push phần của mình (ví dụ Khởi)

Đang ở main, sau khi chuẩn bị xong các tệp bàn giao:

```powershell
git branch --show-current
git status --short
git add -- ban-giao/2A202603290/
git diff --cached --stat
git commit -m "feat: hand off Khoi DMS TODO-3/4/5"
git pull --rebase origin main
git push origin main
```

Nếu pull báo còn thay đổi local chưa commit, cất riêng đúng tệp dùng thử trước khi pull, ví dụ:

```powershell
git stash push -m "local checker for testing" -- src/kiem_cabin.py
git pull --rebase origin main
git push origin main
git stash pop
```

Chỉ dùng ví dụ stash khi tệp còn sửa là src/kiem_cabin.py; xem git status để xử lý từng tệp khác. Nếu push bị từ chối vì người khác vừa push, chạy lại pull --rebase rồi push. Không force push. Nếu có conflict, dừng và gửi lead tên tệp bị conflict.

Lead tích hợp todo.py vào src/kiem_cabin.py (helper/module cuối đặt trong src/), ghép issue vào ket-qua/issue_list.csv, tạo report cuối và chuyển báo cáo cá nhân sang đúng vị trí nộp. Ô 5 giữ local và nộp riêng LMS.
