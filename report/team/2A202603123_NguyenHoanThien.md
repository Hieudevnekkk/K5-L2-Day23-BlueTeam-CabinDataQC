# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202603123`
- **Họ và tên:** NGUYỄN HOÀN THIỆN
- **Tên nhóm:** BlueTeam (Người 5 — Pose OMS và Ô 4)

## Phần việc và bằng chứng

- **Cài đặt `TODO-7` (`todo7_bai4_pose`) trong `src/kiem_cabin.py`:** kiểm tra đủ 4 quy tắc Pose 17 điểm (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` theo trục ảnh với vai `6/7` và hông `12/13`, không cờ cổ tay khoanh tay).
  - Chạy kiểm trên `luyen/CAB-L01`: bắt đúng `1/1` `pose_dao_lr`, `1/1` `pose_thieu_scope`, `0` cờ nhầm trên phần OMS.
- **Kiểm tra trực quan 7/7 cờ OMS mức `cao` trên `lo/CAB-B01` và lập `ket-qua/issue_list.csv` (`I-OMS-01`..`I-OMS-07`):**
  - Mở bằng `src/xem.py oms lo/CAB-B01 <image_id>`, lưu ảnh đối chứng tại `ket-qua/issue/oms_<id>.png` cho `image_id` = `3, 9, 12, 23, 26, 28, 31` (`7/7` lỗi thật, `0` hợp lệ).
  - Kiểm tay thêm 2 ảnh ngoài cờ (`image_id=1`, `image_id=2`) → `0` lỗi.
- **Tổng hợp Ô 4 và đề xuất quyết định lô (`report/team/group_report.md`):** ghi số liệu máy quét (`354` dòng manifest, `8` clip / `2.880` frame, `40` ảnh / `264` nhãn OMS), đánh giá rủi ro bỏ lọt và đề xuất **Hold** kèm danh sách việc cần hoàn tất.

## Điều rút ra

- **Cờ cần kiểm tay cẩn thận:** `pose_thieu_scope` (`I-OMS-06`, `image_id=28`, `ann=194`) chỉ kích hoạt khi còn mốc đầu 1–5 và `< 6` điểm Visible nhưng thiếu `scope=UNCERTAIN_SCOPE`. Người kiểm phải mở ảnh đối chứng xem các điểm còn lại thực sự bị che khuất hay bị gán sót để quyết định giữ `UNCERTAIN_SCOPE` hay gán bổ sung.
- **Lỗi có thể bỏ lọt:** Script `todo7_bai4_pose` và `oms_bai1_co_ban` chỉ kiểm trên các box/skeleton đã tồn tại; nếu annotator bỏ sót hoàn toàn cả box `person` hoặc `child_seat`, hoặc vẽ box lỏng, script sẽ không bắt được mà cần kiểm mẫu ngẫu nhiên ngoài cờ kết hợp đối chiếu với `TODO-6` (mặt nạ dây).
