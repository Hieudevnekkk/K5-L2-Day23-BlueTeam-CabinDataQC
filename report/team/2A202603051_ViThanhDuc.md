# Báo cáo cá nhân · Day 23

- MSSV: 2A202603051
- Họ và tên: Vi Thanh Đức
- Tên nhóm: BlueTeam (Người 2 — Sự kiện DMS)

## Phần việc và bằng chứng

Vai trò: **Người 2 — Sự kiện DMS**. Làm TODO-3 (đối chiếu sự kiện trong `events.csv` với nhãn từng frame trong `frames.csv`) và 5 issue DMS có clip/frame và bằng chứng.

**Code TODO-3** (`src/kiem_cabin.py`, hàm `todo3_dms_su_kien_vs_frame`) kiểm bốn loại lỗi, dùng đúng mã trong bảng mã QC:
- `su_kien_vs_frame`: sự kiện `eyes_closed` chứa frame `eye=open`; sự kiện `yawn`/`phone` có chưa đến một nửa số frame đúng nhãn `mouth=yawn`/`gaze=phone`.
- `frame_thieu_su_kien`: đoạn nhãn liên tục `eye=closed` từ 16 frame, `mouth=yawn` hoặc `gaze=phone` từ 30 frame mà sự kiện cùng loại phủ chưa đến một nửa.
- `gia_tri_khong_hop_le`: nhãn frame ngoài tập `GIA_TRI`.
- `chong_lan`: hai sự kiện cùng loại chồng nhau.

Hàm bỏ qua sự kiện có start/end bị đảo và sự kiện quá ngắn, vì checker cơ bản đã bắt (`end_nho_hon_start`, `su_kien_qua_ngan`); nhờ vậy không sinh cờ thừa.

**Kết quả trên lô luyện CAB-L01** (chạy `cham_report.py`):

| | Bản gốc | Sau TODO-3 |
|---|---|---|
| Số cờ | 30 | 34 |
| Precision bắt buộc | 26,7% | 33,3% |
| Recall bắt buộc | 30,8% (8/26) | 42,3% (11/26) |
| `ngap_lech` (CAB-L01-001) | 0/1 | 1/1 |
| `nham_khong_su_kien` (CAB-L01-003) | 0/1 | 1/1 |
| `nhan_mat_sai` (CAB-L01-009) | 0/1 | 1/1 |
| Cờ không khớp đáp án nào | 0 | 0 |

Precision và recall còn thấp vì các TODO khác của nhóm chưa được ghép vào; phần DMS sự kiện của TODO-3 đã bắt đủ.

**Lô chấm CAB-B01:** script ra 71 cờ, trong đó 9 cờ DMS. Mình mở ảnh bằng `xem.py dms` và `xem.py ear` cho 5 issue, ghi trong `ket-qua/issue_list.csv` (ảnh trong `ket-qua/issue/`):

| Issue | Clip, đoạn | Kết luận |
|---|---|---|
| I-DMS-01 | cab_1001, 226-288 và 286-348 | Lỗi thật: sự kiện yawn dòng 3 lệch +60 frame, dời về 226-288 |
| I-DMS-02 | cab_1002, 120-269 | Lỗi thật: gõ đảo start/end, đổi lại |
| I-DMS-03 | cab_1003, 230-277 | Lỗi thật: mắt nhắm 48 frame, thiếu sự kiện `eyes_closed` |
| I-DMS-04 | cab_1004, 70-109 | Lỗi thật: sự kiện đúng, nhãn frame 92-109 ghi `open` dù EAR ~0,05 |
| I-DMS-05 | cab_1005, 141-146 | Lỗi thật: 6 frame là chớp mắt, xoá sự kiện |

## Điều rút ra

**Cờ đúng nhưng sửa khác chỗ (cab_1004, I-DMS-04).** Cờ `su_kien_vs_frame` báo sự kiện `eyes_closed` 70-109 có 18/40 frame `eye=open`. Nếu sửa theo cờ, ta sẽ thu hẹp sự kiện về 70-91. Nhưng ở biểu đồ EAR, cả hai mắt vẫn 0,05 đến frame 109, tức mắt nhắm thật. Vì vậy sự kiện đúng, chỉ nhãn frame 92-109 sai và cần sửa thành `closed`. Bài học: máy chỉ báo hai bên không khớp, phải mở ảnh và đối chiếu EAR mới biết bên nào sai.

**Phần có thể bỏ lọt.** TODO-3 chỉ bắt lỗi khi nhãn frame là `yawn`, `closed` hoặc `phone`. Ở cab_1008, frame 127-173, miệng há rộng (MAR ~0,95, mắt `half`) nhưng nhãn `mouth` nhảy giữa `closed` và `talk`, không có sự kiện `yawn`; TODO-3 không thấy vì không có nhãn nào đủ điều kiện. Chỉ phần tuỳ chọn MAR/kịch bản mới bắt được. Ở cab_1003, EAR mắt trái thấp trong frame 150-172 trong khi nhãn `eye=open`; đây là phần TODO-4 nên chuyển cho người phụ trách.
