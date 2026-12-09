# Báo cáo cá nhân · Day 23

- MSSV: 2A202603061
- Họ và tên: Phạm Tiến Dũng
- Tên nhóm: BlueTeam

## Phần việc và bằng chứng

Vai trò: **Người 3 — EAR và điểm mặt** (DMS × Bài 3).

| Việc | Bằng chứng |
|---|---|
| Làm TODO-4 `todo4_dms_ear`: EAR từng mắt, ngưỡng 45% trung vị EAR lúc `eye=open` của **chính clip**, cờ đoạn ≥ 5 frame, mã `ear_vs_nhan` | `src/kiem_cabin.py`. Lô luyện CAB-L01 trúng `cab_9004` 142-159 (`nhan_mat_sai`), clip đeo kính `cab_9002` không bị cờ nhầm |
| Làm TODO-5 `todo5_bai3_cau_truc`: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` (trái/phải theo ảnh) | Lô luyện trúng 3 lỗi bắt buộc của phần này (`dao_trai_phai` cab_9002 160-190, `trung_point_id` cab_9003 40-49, `occ_va_out` cab_9003 300-310) |
| Chạy lô CAB-B01, mở ảnh xác nhận 5 cờ DMS | `ket-qua/issue_list.csv (I-DMS-06…10)` (I-DMS-06…10) và ảnh trong `ket-qua/issue/`: `cab_1002` 30-60, `cab_1006` 20-80, `cab_1006` 220-230, `cab_1003` 154-171, `cab_1005` 200-209 |
| Viết quy tắc nhờ AI, thử 5 ca sai và 5 ca đúng | `ket-qua/prompt_ai.md`; chạy lại bằng `python src/thu_ear.py` (5/5 sai có cờ, 0/5 đúng bị cờ nhầm) |

Chưa làm: gộp 5 issue vào `ket-qua/issue_list.csv` (Người 1 tích hợp) và đối chiếu chéo cờ DMS với Người 2.

## Điều rút ra

**Ca cần kiểm tay: `cab_1003` 154-171.** Script cờ vì `eye=open` nhưng EAR mắt trái chỉ ~0,04, trong khi mắt phải vẫn ~0,22.
Mình đọc cờ này như một câu hỏi: nhãn sai hay điểm sai? Mở frame 160 thấy người đeo kính và có đốm lóa trắng trên mắt trái,
nên điểm mattrai bị lệch do lóa kính, không phải mắt nhắm. Vì vậy ghi `loi_that` ở phần điểm Bài 3 và **không** đổi nhãn sang `closed`
(đổi hàng loạt theo cờ sẽ làm hỏng nhãn đúng). Việc cần làm: xem lại điểm 14–21 của 18 frame này, cân nhắc `eye=occluded`.

**Lỗi có thể bỏ lọt.** Ngưỡng dựa trên trung vị của chính clip, nên nếu quá nửa số frame `eye=open` thật ra đã khép thì trung vị
bị kéo thấp và script không cờ (thử tổng hợp 29/40 frame khép: 0 cờ). Cờ chỉ có ở mức một mắt cũng chưa nói được nguyên nhân.
Cách xử lý: người kiểm mở biểu đồ `xem.py ear` của mọi clip có tỉ lệ `eye=open` bất thường, và không sửa nhãn trước khi mở ảnh.
Ngoài ra bộ thử 5 sai/5 đúng là dữ liệu tổng hợp, chưa phải đoạn trích từ lô thật.
