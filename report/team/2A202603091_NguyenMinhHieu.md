# Báo cáo cá nhân · Day 23

- MSSV 2A202603091
- Họ và tên Nguyễn Minh Hiếu
- Nhóm BlueTeam · L2

## Phần việc và bằng chứng

Phần việc của tôi là kiểm hồ sơ và tích hợp script. Trong [script QC](../../src/kiem_cabin.py), TODO-1 kiểm mã phiếu, người đứng tên, sáu mục xác nhận, người tick và trạng thái rút đồng ý. TODO-2 kiểm dữ liệu synthetic trong test, người xuất hiện ở cả train và test, và các ô thiếu clip thật theo phụ kiện và ánh sáng.

Trên CAB-L01, bản gốc sinh 30 cờ, precision 26,7% và recall 30,8%. Sau TODO-1/2, script sinh 25 cờ, precision 94,1% và recall 61,5%. Đây là kết quả trước khi tích hợp TODO-3 đến TODO-7.

Trên CAB-B01, tôi đối chiếu bốn cờ hồ sơ với bảng nguồn và ghi I-001 đến I-004 trong [danh sách issue](../../ket-qua/issue_list.csv). [Report tạm](../../ket-qua/report_CAB-B01.csv) có 32 cờ và cho cùng kết quả khi chạy lại.

## Điều rút ra

Ở I-002, clip `cab_2094.mp4` có mã phiếu `C001` trong manifest. Khi tra bảng phiếu, tôi thấy `C001` thuộc `P001`, còn manifest gắn clip cho `P002`. Nếu chỉ kiểm ô mã phiếu có giá trị, script sẽ bỏ lọt trường hợp này. Đề xuất xử lý là tạm giữ clip và đối chiếu lại phiếu đúng của `P002` trước khi dùng clip.
