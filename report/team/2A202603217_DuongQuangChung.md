# Báo cáo cá nhân · Chung · Day 23

- Họ và tên: DƯƠNG QUANG CHUNG
- MSSV: 2A202603217
- Email: 26ai.chungdq@vinuni.edu.vn
- Nhóm: BlueTeam; lớp L2 (theo tên repo).

## Phần việc và bằng chứng

Hoàn thành TODO-6 trong `src/kiem_cabin.py`: kiểm person fastened thiếu diagonal cùng ghế; cổ tay 10/11 Visible trong polygon dây chéo; từng cặp mask giao trên 30% diện tích mask nhỏ hơn. Raster hóa toàn bộ polygon bằng Pillow, dùng kích thước ảnh COCO và so pixel bằng NumPy. Cờ chỉ là câu hỏi, không tự sửa dữ liệu nguồn.

Đã chạy cả CAB-L01 và CAB-B01. B01 có 5 cờ mức cao về dây, đã mở ảnh overlay và đối chiếu thuộc tính/pose: CHUNG-001 đến CHUNG-005 trong `ket-qua/issue_list.csv`. Ảnh ở `ket-qua/issue/`; report riêng ở `ket-qua/report_OMS_day_Chung.csv`. Kết luận: 3 lỗi mặt nạ trực tiếp (17,19,21), 1 ca cần xem lại nhãn belt vì ngực che (33), 1 lỗi seat gây cờ thiếu mặt nạ (38).

## Kiểm thử

`python -m unittest discover -s tests`: 11 test đạt, gồm 3 test mới về dây: diagonal đúng ghế, cổ tay Visible trong polygon, và giao mask đúng 30%/trên 30% theo diện tích nhỏ hơn. Có kiểm tay Occluded/Outside và điểm trong bbox nhưng ngoài polygon không bị cờ.

Trên lô luyện, TODO-6 bắt cả 2 lỗi Bài 2 có trong đáp án (thiếu mask và phủ tay), đồng thời tạo thêm 2 cờ thiếu mask không khớp đáp án. Không gọi đó là precision 100%. Script toàn nhóm hiện precision 29.4%, recall 38.5% vì các TODO khác còn trống và checker phiếu cơ bản vẫn có cờ nhầm; đây chưa phải bản nhóm sẵn sàng nộp.

## Điều rút ra và bàn giao

Cờ thiếu mask không luôn cần vẽ thêm: ảnh 38 có mask S3 nhưng person ghi S4; ảnh 33 ngực bị che nên phải kiểm lại căn cứ fastened. Đề xuất giữ phần dữ liệu có issue để sửa/kiểm lại; quyết định lô cuối do nhóm tổng hợp.

Giới hạn: chỉ hỗ trợ segmentation polygon đúng định dạng lô lab, chưa giải mã COCO RLE. Kiểm cổ tay là dấu hiệu để mở ảnh, có thể bỏ lọt tay che dây ở vị trí khác. Mask cùng ghế vẫn có thể sai hình dạng mà checker không bắt. Chưa làm TODO-1/2/3/4/5/7, chưa xác nhận cờ OMS ngoài phạm vi dây, chưa nộp LMS.
