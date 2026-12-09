# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Người 5 — Nguyễn Hoàn Thiện (`2A202603123`) tổng hợp cùng nhóm BlueTeam (Nguyễn Minh Hiếu, Vi Thanh Đức, Phạm Tiến Dũng, Dương Quang Chung)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
Số liệu từ bản script hoàn chỉnh `TODO-1`..`TODO-7` (`python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`; kết quả kiểm chuẩn trên `luyen/CAB-L01`: **precision `89,7%`**, **recall `100,0%` (`26/26`)**, đạt **`40/40` điểm phần bắt buộc**):

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 15 | 11 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 12 | 12 |
| **Tổng cộng** | | **54** | **47** |

## 2. Người xem gì
- **Đã mở ảnh/video/bảng:** **26 cờ** được ghi đầy đủ bằng chứng trong `ket-qua/issue_list.csv` (đạt ≥ 20 cờ theo yêu cầu), gồm:
  - **12/12 cờ OMS mức `cao`** (`I-OMS-01`..`I-OMS-07` về box/pose và `CHUNG-001`..`CHUNG-005` về mặt nạ dây an toàn, kèm ảnh đối chứng trong `ket-qua/issue/`).
  - **10 cờ DMS** (`I-DMS-01`..`I-DMS-10`: lệch sự kiện/frame, `end < start`, sự kiện quá ngắn, đảo trái/phải, thiếu skeleton, `occ_va_out`, lệch EAR, trùng point ID).
  - **4 cờ Hồ sơ** (`I-001`..`I-004`: thiếu phiếu `cab_0017.mp4`, phiếu sai người `C009`/`P009`, synthetic trong tập test `syn_0001.png`, thiếu ô ma trận phủ `khau_trang|nang_gat`).
- **Trong số đã mở:** **25 lỗi thật (`loi_that`)**, **1 ca cần xem lại (`can_xem_lai` — `CHUNG-004` `img=33 ann=219`: ngực bị che đen nhưng gán `belt=fastened` thay vì `unknown`, không phải lỗi vẽ thiếu mask)** → **precision ước lượng trên mẫu đã kiểm = 96,2%** (`25/26`).
- **Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):** đã mở 2 ảnh OMS không bị cờ (`image_id=1`, `image_id=2`), thấy **0 lỗi** (ước lượng lỗi lọt phần box/pose trên mẫu nhỏ ≈ `0%`).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script hiện tại chưa thấy được (vì nhóm chưa cài 4 hàm `tuychon_*`):**
  - **OMS:** người ngồi `belt=fastened` khi vai bị che (`belt_khong_can_cu`), `seat` gán theo đầu thay vì hông (`seat_theo_hong`), `child_seat` có trẻ nhưng thiếu box `person` (`ghe_tre_khong_tre`), box vẽ lỏng hoặc thiếu hẳn nhãn `person`/`child_seat`.
  - **DMS & Bài 3:** điểm landmark ngoài hộp mặt (`diem_ngoai_hop`), skeleton nhảy điểm giữa hai frame (`nhay_diem`), thứ tự dọc mắt–mũi–miệng (`thu_tu_doc`), MAR so với nhãn `yawn` và lệch số sự kiện so với `kich_ban.csv`.
  - **Hồ sơ nâng cao:** tên thật viết thường dạng `ho.ten_...`, tọa độ GPS không kèm chữ `GPS`, biển số xe.
- **Quy tắc còn báo nhầm nhẹ:**
  - Trên `CAB-L01`, `hoso_danh_tinh_co_ban` còn báo nhầm `1` ca có chữ `GPS` nhưng không chứa tọa độ (`CAB-L01-032`).
  - Ở `TODO-6`, trường hợp `belt=fastened` do gán sai (thực tế bị che nên phải là `unknown` như `CHUNG-004` `img=33`) sẽ kéo theo cờ `thieu_mat_na`, cần người kiểm mở ảnh phân biệt giữa "thiếu mask" và "đoán `belt=fastened`".

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Hold** *(tạm giữ lô `CAB-B01`, chưa phát hành cho khách)*
- **Lý do (dẫn mã issue):**
  - **Hồ sơ pháp lý & chia tập:** có clip thật thiếu phiếu (`I-001` `cab_0017.mp4`), phiếu sai người (`I-002` `C009`/`P009`), ảnh synthetic lọt vào tập test (`I-003` `syn_0001.png`), và ô ma trận thiếu dữ liệu (`I-004` `khau_trang|nang_gat` mới đạt `3/5` clip); ngoài ra report ghi nhận `phieu_khong_hop_le` (`14`), `ro_ri_nguoi` (`1`), `danh_tinh` (`3`).
  - **DMS & Bài 3:** có **10 lỗi thật** trên `cab_1001`–`cab_1006` (`I-DMS-01`..`I-DMS-10`: lệch sự kiện, `end < start`, quá ngắn, đảo trái/phải, thiếu skeleton, `occ_va_out`, EAR lệch nhãn, trùng point ID).
  - **OMS:** có **11 lỗi thật + 1 ca `can_xem_lai`** trên 12 cờ mức `cao` (`I-OMS-01`..`I-OMS-07` và `CHUNG-001`..`CHUNG-005`).
- **Việc phải xong trước khi gửi khách:**
  1. **Hồ sơ:** loại/cập nhật phiếu đồng ý hợp lệ (`I-001`, `I-002` và các cờ `phieu_khong_hop_le`/`phieu_sai_nguoi`), đưa toàn bộ `synthetic` về `train` (`I-003`), tách người rò rỉ `train/test`, xóa PII/GPS, và thu bổ sung đủ `muc_tieu_moi_o` (`I-004`).
  2. **DMS & OMS:** sửa dứt điểm `I-DMS-01`..`I-DMS-10`, `I-OMS-01`..`I-OMS-07`, `CHUNG-001`..`CHUNG-005` (đặc biệt đổi `belt=unknown` ở `img=33` `CHUNG-004` thay vì vẽ mask xuyên vật che).
  3. Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sau khi sửa để xác nhận `0` cờ lỗi mức `cao` trước khi chuyển trạng thái sang **Release**.
