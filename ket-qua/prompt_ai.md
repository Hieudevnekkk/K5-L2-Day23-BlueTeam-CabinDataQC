# Quy tắc nhờ AI viết · EAR theo từng clip (TODO-4)

Quy tắc: cờ đoạn mà nhãn `eye=open` nhưng mắt trong điểm Bài 3 đang khép, với **ngưỡng riêng của từng clip**.
Code: `todo4_dms_ear` trong `src/kiem_cabin.py`. Bộ thử chạy lại được bằng `python src/thu_ear.py`.

## 1. Prompt (bốn phần, dán nguyên văn cho trợ lý AI)

> **Dữ liệu vào.** `dms/frames.csv` có cột `clip, frame, eye` (eye ∈ open | half | closed | occluded).
> `dms/face_points.csv` có cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`, 50 điểm mỗi frame,
> toạ độ điểm ảnh. Video 30 fps, đoạn frame `a-b` tính cả hai đầu. Điểm `outside=1` không có toạ độ dùng được.
>
> **Quy tắc (theo guideline, không tự suy đoán).** Trái/phải tính theo ảnh. Mắt trái ảnh `mattrai` = điểm 14–21,
> khoé 14 và 18, cặp đứng (15,21) và (17,19). Mắt phải ảnh `matphai` = điểm 22–29, khoé 22 và 26, cặp đứng (23,29) và (25,27).
> EAR = (|P15−P21| + |P17−P19|) / (2·|P14−P18|), tương tự cho mắt phải. Mức "mắt mở" của clip = **trung vị EAR ở các
> frame có eye=open của chính clip đó**. Cờ mỗi đoạn **từ 5 frame liên tiếp trở lên** có eye=open mà EAR < 45% mức mở,
> xét từng mắt riêng rồi gộp. **Không dùng một ngưỡng chung (như 0,2) cho mọi clip**, vì người đeo kính có EAR lúc mở thấp hơn.
> Thiếu điểm để tính EAR thì không cờ.
>
> **Kết quả ra.** Gọi `flag("dms", clip, "a-b", "ear_vs_nhan", "tb", "Bài 3 × DMS", chi_tiet)`. Cột: phan, doi_tuong, vi_tri,
> quy_tac, muc, bai, chi_tiet. Mỗi cờ là câu hỏi: nhãn sai hay điểm mắt sai?
>
> **Ràng buộc.** Chỉ thư viện chuẩn (math, statistics, csv); dưới 15 dòng; không đọc ảnh/video. Dùng sẵn `ear_mat`, `runs`,
> `diem_dung_duoc`, `gop_frame`. Tôi không gửi ảnh mặt, chỉ gửi tên cột và toạ độ tổng hợp.

## 2. Năm ca SAI cố ý (script phải cờ)
Dữ liệu tổng hợp 40 frame, mắt mở cao 4, mắt khép cao 0,5; nhãn vẫn là `open`.

| Ca | Mô tả | Cờ |
|---|---|---|
| SAI1 | khép 5 frame (đúng ngưỡng tối thiểu) | 1 |
| SAI2 | khép 6 frame | 1 |
| SAI3 | khép 10 frame | 1 |
| SAI4 | khép 15 frame | 1 |
| SAI5 | khép 20 frame, một nửa clip | 1 |

## 3. Năm ca ĐÚNG (script không được cờ)

| Ca | Mô tả | Cờ |
|---|---|---|
| ĐÚNG1 | 30 frame mở bình thường | 0 |
| ĐÚNG2 | 10 frame mắt khép thật, nhãn `closed` | 0 |
| ĐÚNG3 | mắt khép chỉ 4 frame, dưới ngưỡng 5 | 0 |
| ĐÚNG4 | kính: EAR thấp hơn nhưng đều cả clip (cao 2,4) | 0 |
| ĐÚNG5 | nhãn `half` khi mắt khép một phần | 0 |

## 4. Kết quả
- Bộ thử tổng hợp: **5/5 ca sai có cờ, 0/5 ca đúng bị cờ nhầm** (`python src/thu_ear.py`).
- Lô luyện CAB-L01: trúng `cab_9004` 142-159 (lỗi `nhan_mat_sai`, 1/1). Clip đeo kính `cab_9002` EAR lúc mở khoảng 0,21 không bị cờ.
  Ngưỡng chung 0,2 sẽ cờ nhầm cả clip này.
- Lô CAB-B01: 2 cờ, `cab_1004` 92-109 (nhãn sai, đã xác nhận trên ảnh EAR; ghi chung trong issue `I-DMS-04` của Người 2 vì cùng lỗi gốc) và `cab_1003` 154-171
  (chỉ mắt trái tụt EAR; mở frame 160 thấy lóa kính che mắt trái, nên là điểm Bài 3 sai chứ không phải mắt nhắm). Xem `ket-qua/issue_list.csv (I-DMS-06…10)` (I-DMS-09) và `I-DMS-04`.

## 5. Giới hạn đã biết
- Nếu **quá nửa** số frame `eye=open` của clip thực ra đã khép, trung vị bị kéo xuống và script không cờ
  (thử 29/40 frame khép: 0 cờ). Đây là loại lỗi lọt, cần người mở video.
- Cờ một mắt (như `cab_1003`) không nói được nhãn sai hay điểm sai; phải mở frame mới biết. Không tự sửa hàng loạt theo cờ.

## 6. Chỗ tôi phải sửa code do AI viết
<!-- Tự điền theo thực tế: bản AI sinh ra sai ở đâu, bạn sửa gì. Nếu không dùng AI thì ghi rõ "viết tay, không dùng AI". -->
(chưa điền)
