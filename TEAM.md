# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: T018
- Level/lớp: L3
- URL fork: https://github.com/ngmanhdunggg/K5-L3-DAY23-T018-CabinDataQC
- Lead: Nguyễn Mạnh Dũng

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603197 | Nguyễn Mạnh Dũng | Lead; setup, tích hợp script, chạy báo cáo cuối; tổng hợp Ô 4, quyết định lô và soát hồ sơ nộp | Vũ Hoàng Nam |
| 2A202603268 | Vũ Hoàng Nam | TODO-1/2: phiếu đồng ý, hồ sơ và phân bố dữ liệu; tổng hợp ket-qua/prompt_ai.md từ thử nghiệm của nhóm | Lê Văn Khởi |
| 2A202603290 | Lê Văn Khởi | TODO-3/4/5: sự kiện DMS đối chiếu frame, EAR theo clip và cấu trúc landmark mặt | Hoàng Quốc Mạnh |
| 2A202603219 | Hoàng Quốc Mạnh | TODO-7: cấu trúc pose OMS | Vũ Tiến Vinh |
| 2A202603269 | Vũ Tiến Vinh | TODO-6: mặt nạ dây an toàn OMS | Vũ Hoàng Nam |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Mạnh Dũng; từng thành viên hoàn thành TODO được giao | src/kiem_cabin.py; kết quả chấm lô luyện trước/sau; ket-qua/report_CAB-B01.csv |
| Đối chiếu cờ DMS, OMS và hồ sơ | Cả 5 thành viên; mỗi người nhận tối thiểu 4 cờ, kiểm chéo theo bảng trên | ket-qua/issue_list.csv; ảnh hoặc tọa độ cho DMS/OMS, bảng + khóa dòng + cột cho hồ sơ |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Mạnh Dũng; cả nhóm cung cấp kết quả kiểm tay | report/team/group_report.md; quyết định dẫn mã issue |
| Soát fork và hồ sơ nộp | Nguyễn Mạnh Dũng; Vũ Hoàng Nam kiểm chéo | Đủ tệp theo SUBMISSION.md; script tái tạo report; báo cáo cá nhân của 5 thành viên |

## Chi tiết công việc và bàn giao

### Nguyễn Mạnh Dũng — Lead (2A202603197)

- Chuẩn bị môi trường Python và dependency; chạy checker gốc, grader và các lệnh xem trên CAB-L01 để ghi nhận kết quả ban đầu.
- Tích hợp TODO-1–7 của các thành viên vào src/kiem_cabin.py; kiểm tra lời gọi trong main(), bỏ checker thiếu phiếu cơ bản sau khi thay bằng TODO-1 để tránh cờ sai/trùng.
- Chạy lại CAB-L01 và lưu số cờ, precision/recall bắt buộc trước/sau; mục tiêu precision ≥70%, recall ≥80%.
- Chạy phiên bản script cuối trên CAB-B01, tạo ket-qua/report_CAB-B01.csv; chia cờ kiểm tay cho nhóm và đối chiếu issue với report cuối.
- Tổng hợp report/team/group_report.md (Ô 4): số mục quét, số cờ/mức cao, kết quả kiểm tay, mẫu ngoài cờ, rủi ro còn lọt; chốt Release/Hold/Rework với mã issue và việc cần xử lý.
- Soát đủ hồ sơ theo SUBMISSION.md, tích hợp lên fork và kiểm tra kết quả đã đồng bộ; nhắc từng người tự nộp LMS và Ô 5.
- Bàn giao: script tích hợp, kết quả chấm lô luyện, report_CAB-B01.csv và group_report.md. Vũ Hoàng Nam kiểm chéo.

### Vũ Hoàng Nam — Hồ sơ và prompt AI (2A202603268)

- TODO-1: chỉ yêu cầu phiếu cho source=real; kiểm consent_id tồn tại và khớp person_id, đủ 6 ô đồng ý, người tick là người tham gia và phiếu chưa rút. Không cờ synthetic vì thiếu phiếu.
- TODO-2: phát hiện synthetic trong test và person_id xuất hiện ở cả train/test; đếm clip thật theo phụ kiện × ánh sáng, đối chiếu mục tiêu từng ô trong muc_tieu.json.
- Kiểm tay cờ hồ sơ bằng tên bảng, khóa dòng và cột; ghi rõ lỗi thật/hợp lệ và việc cần làm.
- Tổng hợp ket-qua/prompt_ai.md theo mẫu: đầu vào, quy tắc, đầu ra, ràng buộc; chọn một quy tắc AI hỗ trợ, ghi 5 ca sai, 5 ca đúng, kết quả chạy và phần code phải sửa. Các thành viên cung cấp nội dung thử nghiệm liên quan.
- Bàn giao: hai hàm TODO-1/2, kết quả thử trên CAB-L01, issue hồ sơ và prompt_ai.md. Lê Văn Khởi kiểm chéo.

### Lê Văn Khởi — DMS và landmark mặt (2A202603290)

- TODO-3: đối chiếu hai chiều events.csv với frames.csv; kiểm eyes_closed chứa eye=open, yawn/phone có đủ ít nhất một nửa số frame tương ứng; phát hiện đoạn closed ≥16 frame, yawn/phone ≥30 frame thiếu sự kiện phủ ít nhất một nửa.
- Bổ sung kiểm giá trị nhãn frame ngoài GIA_TRI và sự kiện cùng loại chồng nhau; dùng đúng mã trong docs/ma-quy-tac.md.
- TODO-4: tính EAR từng mắt, lấy trung vị EAR ở frame eye=open theo từng clip; cờ đoạn ≥5 frame eye=open nhưng EAR dưới 45% mức mở của mắt tương ứng. Mở video để phân biệt lỗi nhãn mắt với lỗi landmark/lóa kính.
- TODO-5: kiểm point ID lặp, skeleton mặt thiếu hoàn toàn, điểm đồng thời occluded/outside; kiểm trái/phải mắt và lông mày theo ảnh. Gộp frame lỗi liên tiếp thành đoạn.
- Kiểm tay cờ DMS bằng clip/frame cụ thể, lưu ảnh hoặc tọa độ và kết luận cần sửa nhãn, sửa điểm hay giữ nguyên.
- Bàn giao: ba hàm TODO-3/4/5, kết quả thử CAB-L01 và issue DMS kèm bằng chứng. Hoàng Quốc Mạnh kiểm chéo.

### Hoàng Quốc Mạnh — Pose OMS (2A202603219)

- TODO-7: nối pose với person bằng person_ann_id, phát hiện person thiếu skeleton và điểm đồng thời occluded/outside.
- Kiểm trường hợp dưới 6 điểm Visible nhưng scope khác UNCERTAIN_SCOPE khi còn mốc đầu 1–5.
- Kiểm trái/phải vai và hông theo ảnh, bám đúng điều kiện trong TODO-7; không suy luận lỗi từ cổ tay vì khoanh tay có thể hợp lệ.
- Kiểm tay cờ pose bằng ảnh OMS có vẽ nhãn, ghi image ID/person_ann_id, điểm liên quan và bằng chứng.
- Kiểm chéo kết quả DMS/landmark của Khởi, phản hồi các cờ nhầm hoặc thiếu bằng chứng trước khi lead tích hợp.
- Bàn giao: hàm TODO-7, kết quả thử CAB-L01 và issue pose kèm bằng chứng. Vũ Tiến Vinh kiểm chéo.

### Vũ Tiến Vinh — Mặt nạ dây an toàn OMS (2A202603269)

- TODO-6: đối chiếu person có belt=fastened với mặt nạ seatbelt part=diagonal cùng seat; cờ khi thiếu mặt nạ dây chéo.
- Chuyển polygon thành mặt nạ để kiểm cổ tay Visible (điểm pose 10/11) nằm trong mặt nạ dây chéo và hai mặt nạ chồng nhau quá 30% diện tích mặt nạ nhỏ hơn.
- Mở ảnh xác nhận mặt nạ phủ tay/chồng nhau; ghi image ID, annotation ID, tọa độ hoặc ảnh bằng chứng và hướng xử lý.
- Dùng sơ đồ ghế của chính CAB-B01; không áp vị trí ghế của Day22. Không coi can_review=true ở trẻ là lỗi.
- Bàn giao: hàm TODO-6, kết quả thử CAB-L01 và issue mặt nạ kèm bằng chứng. Vũ Hoàng Nam kiểm chéo.

## Yêu cầu chung

- Kiểm tay ít nhất 20 cờ, gồm toàn bộ cờ OMS mức cao do script nhóm tạo; phân bổ thêm nếu 20 cờ chưa bao phủ đủ.
- Mỗi thành viên ghi bằng chứng và kết luận cho cờ mình nhận, đồng thời kiểm chéo phần được giao.
- Mỗi người push thẳng nhánh main, chỉ stage thư mục ban-giao/<MSSV>/ của mình. Quy trình và tên tệp xem ban-giao/README.md. Thành viên bàn giao hàm TODO trong todo.py; lead tích hợp vào src/kiem_cabin.py, tệp kết quả và báo cáo chung.
- Issue phải điền đủ các cột theo mau/issue_list.csv, dùng mã không trùng; người lead thống nhất mã khi tổng hợp. Cờ hồ sơ dùng bảng/khóa dòng/cột, cờ DMS/OMS dùng clip/frame hoặc image/annotation ID cùng ảnh hay tọa độ.
- Kiểm tay là xác nhận cờ, không sửa dữ liệu đầu vào của bài; đề xuất việc cần làm trong issue. Không kết luận lỗi thật chỉ từ kết quả script.
- Mỗi thành viên viết report/team/<MSSV>_<HoTen>.md, tự nộp URL fork trên LMS và nộp riêng Ô 5 theo SUBMISSION.md.
- Giữ Ô 5 trong local/, không đưa lên Git.

## Thư mục bàn giao trên main

| Thành viên | Thư mục | Hàm cần bàn giao |
| --- | --- | --- |
| Vũ Hoàng Nam | ban-giao/2A202603268/ | TODO-1/2 và prompt_ai.md |
| Lê Văn Khởi | ban-giao/2A202603290/ | TODO-3/4/5 |
| Hoàng Quốc Mạnh | ban-giao/2A202603219/ | TODO-7 |
| Vũ Tiến Vinh | ban-giao/2A202603269/ | TODO-6 |

Lead chuyển báo cáo cá nhân từ thư mục bàn giao sang report/team/<MSSV>_<HoTen>.md khi tích hợp, bảo đảm đúng cấu trúc nộp của SUBMISSION.md.
