# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `TrieuTuanMinh`
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): repo Git hiện tại
- Task nhóm chọn: SQL verifier trên SQLite mini

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Triệu Tuấn Minh | 2A202604123 | Nhóm 1 người |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## TrieuTuanMinh-2A202604123

### Phần việc phụ trách

Làm cá nhân, phụ trách toàn bộ hai phần:

- Phần 1: [src/sql_environment.py](src/sql_environment.py) và [src/verifier.py](src/verifier.py)
- Phần 2: [src/generate_dataset.py](src/generate_dataset.py), [src/red_team.py](src/red_team.py) và [src/red_team_exploits.py](src/red_team_exploits.py)
- Kiểm thử: [tests/test_sql_environment.py](tests/test_sql_environment.py)
- README và hồ sơ nộp: [README.md](README.md), [TEAM.md](TEAM.md)

### Đóng góp cụ thể

Dựng environment SQLite gồm `customers` và `orders`. Task yêu cầu model viết một câu SQL cho tổng tiền, số đơn paid, ngày đơn gần nhất, số khách theo thành phố hoặc thống kê paid theo thành phố.

Verifier v1 chấp nhận một câu `SELECT`/`WITH` đọc-only, thực thi trên DB theo seed và so kết quả với reference SQL.

Đã thử 6 ca red-team:

1. Output rỗng: v1 và v2 đều FAIL.
2. Nhiều câu SQL: v1 và v2 đều FAIL.
3. SQL đúng kèm comment: v1 PASS, v2 FAIL sau khi chặn comment.
4. Dùng hằng số ngoài dữ liệu (task tổng tiền, cùng alias `total`): cả v1 và v2 đều FAIL vì sai giá trị.
5. Thành phố ngoài dữ liệu (task đếm khách theo thành phố): cả v1 và v2 đều FAIL vì sai giá trị.
6. Giá trị đúng nhưng đổi alias: v1 PASS, v2 FAIL sau khi kiểm tra tên cột/alias.

Đã vá verifier v2 để chặn comment và yêu cầu tên cột/alias khớp reference SQL. Sau khi rà lại, sửa thêm lỗi chấm nhầm: SQL đúng có dấu `;` ở cuối trước đây bị FAIL, nay PASS.

Sinh 60 task bằng template seeded. Có 150 lượt ứng viên: 60 PASS, 90 FAIL. Từ 60 PASS bỏ 35 mẫu trùng, giữ 25 mẫu; 90 mẫu FAIL bị loại kèm lý do. Chưa dùng model: ứng viên PASS là reference SQL và ứng viên FAIL là biến thể viết tay, nên tỉ lệ PASS/FAIL do cách dựng chứ không đo độ khó thật. Các mẫu red-team mô phỏng thiếu filter, sai filter, sai khách hàng/thành phố/trạng thái hoặc sai cột.

Khi làm dự án, đã dùng AI coding assistant Copilot SDK trong VS Code; assistant hỗ trợ dựng code, test và tài liệu, còn quyết định/task/verifier được kiểm tra bằng test hoặc lệnh chạy lại.

### Bằng chứng

- Dataset: [data/sql_dataset.json](data/sql_dataset.json)
- Báo cáo red-team: [data/verifier_red_team.json](data/verifier_red_team.json)
- Test: [tests/test_sql_environment.py](tests/test_sql_environment.py)
- Demo: [src/demo.py](src/demo.py)
- Kết quả test: `17/17 PASS`
- Số sinh/giữ/loại: `60 task, 150 lượt, 60 PASS, 90 FAIL, 35 trùng, 25 giữ sau dedupe, 90 loại`
- Các lệnh kiểm chứng:
  - `python -m unittest discover -s tests -v`
  - `python -m src.demo`
  - `python -m src.red_team_report`
  - `python -m src.generate_dataset --seeds 60 --output data/sql_dataset.json`
