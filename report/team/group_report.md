# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Người 5 — Nguyễn Hoàn Thiện (2A202603123) (tổng hợp phần OMS & Ô 4, chờ tích hợp TODO-1..6)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
Số liệu chạy `python src/kiem_cabin.py lo/CAB-B01` (bản đã hoàn thành **TODO-7** và các checker cơ bản; chưa tích hợp TODO-1..6 của Người 1–4):

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 59 | 59 *(gồm cờ `thieu_phieu` cơ bản trước khi tích hợp TODO-1)* |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 2 | 2 *(chưa tích hợp TODO-3/4/5)* |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 7 | 7 *(3 cờ `oms_bai1_co_ban` + 4 cờ `TODO-7`; chưa tích hợp TODO-6)* |

## 2. Người xem gì
- **Đã mở ảnh (phần OMS của Người 5):** 7/7 cờ OMS mức `cao` (`image_id` = `3, 9, 12, 23, 26, 28, 31`), lưu ảnh đối chứng tại `ket-qua/issue/oms_<id>.png` và ghi chi tiết trong `ket-qua/issue_list.csv` (`I-OMS-01`..`I-OMS-07`). *(Nhóm sẽ bổ sung thêm mẫu DMS và Hồ sơ khi Người 1–4 tích hợp đủ 20+ cờ).*
- **Trong số OMS đã mở:** **7 lỗi thật, 0 hợp lệ** → **precision ước lượng phần OMS cơ bản + TODO-7 = 100,0%** (`7/7`).
- **Mẫu kiểm tay ngoài cờ (ảnh OMS KHÔNG bị cờ):** đã mở 2 ảnh (`image_id=1`, `image_id=2`), thấy **0 lỗi** (tỷ lệ lỗi lọt ước lượng trên mẫu nhỏ ≈ `0%`, tuy nhiên vẫn cần kiểm thêm mặt nạ dây ở `TODO-6`).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script hiện tại chưa thấy được:**
  - Box lỏng hoặc thiếu hẳn nhãn `person` / `child_seat` trong ảnh (script chỉ kiểm các box đã vẽ).
  - Các lỗi thuộc phần chưa tích hợp ở nhánh hiện tại: mặt nạ dây an toàn (`TODO-6`: thiếu mặt nạ, phủ tay, trùng mặt nạ), sai lệch sự kiện/EAR/landmark 50 (`TODO-3/4/5`), và kiểm tra đồng ý/chia tập/ma trận phủ (`TODO-1/2`).
  - Lỗi OMS nâng cao (tùy chọn): `belt=fastened` khi vai khuất, `seat` lệch vị trí hông (`so_do_ghe.json`), `child_seat` bỏ quên nhãn trẻ.
- **Quy tắc còn báo nhầm nhiều:**
  - `hoso_thieu_phieu_co_ban` đang cờ toàn bộ dòng `synthetic` thiếu `consent_id` (sẽ hết khi Người 1 tích hợp `TODO-1` và bỏ lời gọi `hoso_thieu_phieu_co_ban`).
  - `pose_thieu_scope` chỉ kích hoạt khi còn mốc đầu 1–5; trường hợp mất toàn bộ mốc đầu nhưng vẫn gán pose sai quy ước cần reviewer kiểm thêm bằng mắt.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Hold** *(tạm giữ lô `CAB-B01` để sửa lỗi OMS và hoàn tất tích hợp kiểm tra)*
- **Lý do (dẫn mã issue):**
  - Phần OMS cơ bản & Bài 4 đã xác nhận **7 lỗi thật mức `cao`** trên 40 ảnh: `I-OMS-01` (`trung_ghe` `img=3`), `I-OMS-02` (`tre_ghe_lai` `img=9`), `I-OMS-03` (`thieu_thuoc_tinh` `img=12`), `I-OMS-04` (`pose_dao_lr` `img=23`), `I-OMS-05` (`pose_occ_out` `img=26`), `I-OMS-06` (`pose_thieu_scope` `img=28`), `I-OMS-07` (`thieu_pose` `img=31`).
  - Các phần `TODO-1..6` của Người 1–4 cần được tích hợp và đối soát nốt để xác nhận có lỗi nghiêm trọng (như rút đồng ý, rò rỉ dữ liệu test, mặt nạ dây) trước khi chốt `Release` hay `Rework`.
- **Việc phải xong trước khi gửi khách:**
  1. Sửa toàn bộ 7 lỗi OMS `I-OMS-01`..`I-OMS-07` và chạy lại `kiem_cabin.py` xác nhận hết cờ lỗi.
  2. Tích hợp `TODO-1..6` từ Người 1–4, chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`, mở đủ ≥ 20 cờ vào `ket-qua/issue_list.csv` và cập nhật số liệu cuối cùng cho Ô 4.
