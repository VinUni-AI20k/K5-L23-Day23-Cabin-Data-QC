"""qc_bai3.py — Module QC Bài 3 Facial Landmark 50 (Role C · Thành viên C).

Phụ trách:
  - TODO-5: todo5_bai3_cau_truc (trung_point_id, thieu_skeleton, occ_va_out, dao_trai_phai)
  - (+):    tuychon_bai3_vi_tri (diem_ngoai_hop, nhay_diem, thu_tu_doc)

Lưu ý:
  - Trái/phải tính THEO ẢNH (mattrai 14–21 nằm bên trái ảnh < matphai 22–29).
  - Gộp các frame liền nhau bằng `gop_frame()` để báo theo đoạn "start-end".
  - Xem bảng mã chuẩn tại `docs/ma-quy-tac.md`.
"""
import statistics
from collections import defaultdict

from cabin_chuan import SKELETON


def todo5_bai3_cau_truc(L, flag, gop_frame):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group -> trung_point_id
    - Skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào) -> thieu_skeleton
    - Điểm vừa occluded=1 vừa outside=1 -> occ_va_out
    - Trái/phải THEO ẢNH: trung bình x của mattrai (14–21) < matphai (22–29);
      longmaytrai (0–4) < longmayphai (5–9) -> dao_trai_phai.
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    frames = defaultdict(list)
    for (clip, frame), rows in L["diem"].items():
        frames[clip].append((frame, rows))
    for clip, clip_frames in frames.items():
        seen = defaultdict(list)
        for frame, rows in clip_frames:
            by_skeleton = defaultdict(list)
            for row in rows:
                by_skeleton[row["skeleton"]].append(row)
            # The same landmark index is valid in different face groups; only
            # duplicate IDs inside one group indicate a malformed skeleton.
            group_ids = defaultdict(list)
            for row in rows:
                group_ids[row["group"], int(row["point_id"])].append(row)
            duplicates = sorted({point for (_, point), points in group_ids.items() if len(points) > 1})
            if duplicates:
                flag("dms", clip, f"{frame}-{frame}", "trung_point_id", "cao", "Bài 3",
                     f"frame {frame}: Point ID lặp {duplicates}")
            present_ids = {int(row["point_id"]) for row in rows}
            missing = sorted(name for name, points in SKELETON.items()
                             if not any(point in present_ids for point in points))
            if missing:
                flag("dms", clip, f"{frame}-{frame}", "thieu_skeleton", "cao", "Bài 3",
                     f"frame {frame}: thiếu skeleton {','.join(missing)}")
            both = sorted({int(row["point_id"]) for row in rows
                           if row["occluded"] == "1" and row["outside"] == "1"
                           and row["skeleton"] in SKELETON})
            if both:
                flag("dms", clip, f"{frame}-{frame}", "occ_va_out", "cao", "Bài 3",
                     f"frame {frame}: điểm vừa Occluded vừa Outside {both}")
            for skeleton in ("mattrai", "matphai", "longmaytrai", "longmayphai"):
                pts = [row for row in by_skeleton[skeleton]
                       if row["x"] != "" and row["outside"] == "0" and row["occluded"] == "0"]
                expected = len(SKELETON[skeleton])
                if len(pts) >= max(2, expected // 2):
                    by_skeleton[skeleton] = pts
                else:
                    by_skeleton[skeleton] = []
            def mean_x(name):
                pts = by_skeleton[name]
                return statistics.mean(float(row["x"]) for row in pts) if pts else None
            left_eye, right_eye = mean_x("mattrai"), mean_x("matphai")
            left_brow, right_brow = mean_x("longmaytrai"), mean_x("longmayphai")
            if ((left_eye is not None and right_eye is not None and left_eye >= right_eye) or
                    (left_brow is not None and right_brow is not None and left_brow >= right_brow)):
                flag("dms", clip, f"{frame}-{frame}", "dao_trai_phai", "cao", "Bài 3",
                     f"frame {frame}: vị trí trái/phải theo ảnh bị đảo")


def tuychon_bai3_vi_tri(L, flag, gop_frame):
    """(+) Điểm cộng — Vị trí Bài 3:
    - Điểm ngoài hộp mặt -> diem_ngoai_hop
    - Skeleton nhảy > 10% bề rộng mặt giữa hai frame -> nhay_diem
    - Thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ) -> thu_tu_doc.
    """
    frames = defaultdict(list)
    face_boxes = {(clip, int(row["frame"])): row
                  for clip, rows in L["frames"].items() for row in rows}
    for (clip, frame), rows in L["diem"].items():
        frames[clip].append((frame, rows))
    for clip, clip_frames in frames.items():
        clip_frames.sort(key=lambda item: item[0])
        outside_frames = []
        order_frames = []
        jump_frames = []
        prev = {}
        prev_width = None
        for frame, rows in clip_frames:
            pts = {int(r["point_id"]): r for r in rows}
            face = [r for r in rows if r["x"] != "" and r["y"] != "" and r["outside"] == "0"]
            if face:
                box = face_boxes.get((clip, frame))
                if box:
                    x1, y1, x2, y2 = (float(box[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
                    if any(r["x"] != "" and r["y"] != "" and r["outside"] == "0" and
                           not (x1 <= float(r["x"]) <= x2 and y1 <= float(r["y"]) <= y2)
                           for r in rows):
                        outside_frames.append(frame)
                eye_y = [float(pts[p]["y"]) for p in range(14, 30) if p in pts and pts[p]["y"] != "" and pts[p]["outside"] == "0"]
                nose_y = [float(pts[p]["y"]) for p in range(10, 14) if p in pts and pts[p]["y"] != "" and pts[p]["outside"] == "0"]
                mouth_y = [float(pts[p]["y"]) for p in range(30, 50) if p in pts and pts[p]["y"] != "" and pts[p]["outside"] == "0"]
                if eye_y and nose_y and mouth_y and statistics.mean(eye_y) >= statistics.mean(nose_y) > statistics.mean(mouth_y):
                    order_frames.append(frame)
                box = face_boxes.get((clip, frame))
                face_width = float(box["face_x2"]) - float(box["face_x1"]) if box else 0
                if face_width > 0:
                    if prev_width is not None:
                        for row in rows:
                            if row["x"] == "" or row["y"] == "" or row["outside"] != "0":
                                continue
                            key = int(row["point_id"])
                            current = (float(row["x"]), float(row["y"]))
                            if key in prev and ((current[0] - prev[key][0]) ** 2 + (current[1] - prev[key][1]) ** 2) ** .5 > .10 * prev_width:
                                jump_frames.append(frame)
                    for row in rows:
                        if row["x"] == "" or row["y"] == "" or row["outside"] != "0" or row["occluded"] != "0":
                            continue
                        key = int(row["point_id"])
                        current = (float(row["x"]), float(row["y"]))
                        prev[key] = current
                    prev_width = face_width
                else:
                    # Do not compare across gaps or frames without a valid face box.
                    prev.clear()
                    prev_width = None
        for rule, found, detail in (
            ("diem_ngoai_hop", outside_frames, "điểm landmark nằm ngoài vùng landmark của mặt"),
            ("nhay_diem", jump_frames, "điểm landmark dịch chuyển hơn 10% bề rộng hộp mặt giữa hai frame"),
            ("thu_tu_doc", order_frames, "thứ tự dọc mắt/mũi/miệng bất thường"),
        ):
            for start, end in gop_frame(found):
                flag("dms", clip, f"{start}-{end}", rule, "tb", "Bài 3 vị trí", detail)
