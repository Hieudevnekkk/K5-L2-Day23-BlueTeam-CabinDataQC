# Nhóm Day 23 · Cabin Data QC

- Tên nhóm BlueTeam
- Level/lớp L2
- [URL repo nhóm](https://github.com/Hieudevnekkk/K5-L2-Day23-BlueTeam-CabinDataQC)

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603091 | Nguyễn Minh Hiếu | Người 1 · TODO-1/2, kiểm hồ sơ, tích hợp script và tạo report | Nguyễn Hoàn Thiện |
| 2A202603051 | Vi Thanh Đức | Người 2 · TODO-3, đối chiếu sự kiện và nhãn frame DMS | Phạm Tiến Dũng |
| 2A202603061 | Phạm Tiến Dũng | Người 3 · TODO-4/5, kiểm EAR và điểm mặt, ghi thử nghiệm quy tắc AI | Vi Thanh Đức |
| 2A202603217 | Dương Quang Chung | Người 4 · TODO-6, kiểm mặt nạ dây an toàn OMS | Nguyễn Hoàn Thiện |
| 2A202603123 | Nguyễn Hoàn Thiện | Người 5 · TODO-7, kiểm pose và các cờ OMS còn lại, tổng hợp Ô 4 | Dương Quang Chung (OMS), Nguyễn Minh Hiếu (Ô 4) |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Minh Hiếu | TODO-1/2 trong `src/kiem_cabin.py`. CAB-L01 bản gốc có 30 cờ, precision 26,7% và recall 30,8%. Sau TODO-1/2 có 25 cờ, precision 94,1% và recall 61,5%. Report CAB-B01 tạm trong `ket-qua/report_CAB-B01.csv`. |
| Đối chiếu cờ hồ sơ | Nguyễn Minh Hiếu | I-001 đến I-004 trong `ket-qua/issue_list.csv` |
| Đối chiếu cờ DMS và ghi thử nghiệm AI | Vi Thanh Đức, Phạm Tiến Dũng | Issue DMS và `ket-qua/prompt_ai.md` |
| Đối chiếu cờ OMS | Dương Quang Chung, Nguyễn Hoàn Thiện | Issue OMS, gồm toàn bộ cờ mức cao |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Hoàn Thiện tổng hợp, cả nhóm chốt | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Nguyễn Minh Hiếu | Report tái tạo từ script của nhóm và danh sách tệp nộp |
