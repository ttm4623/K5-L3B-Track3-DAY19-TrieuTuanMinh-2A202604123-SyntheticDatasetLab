# LAB 19 · Dataset từ environment của bạn

## Kết quả cá nhân

- **Task:** Viết SQL trên SQLite mini với bảng `customers` và `orders`.
- **Environment:** `reset(seed)` tạo DB và task xác định; `step(sql)` chạy và chấm truy vấn.
- **Verifier:** v2 chấp nhận đúng một câu `SELECT`/`WITH`, chặn SQL ghi dữ liệu/multiple statements/comment, kiểm tra tên cột/alias và so kết quả.
- **Red-team:** 6 ca gồm output rỗng, nhiều câu SQL, text thêm, hằng số ngoài dữ liệu, thành phố biên và sai alias. v1 để lọt SQL đúng kèm comment/sai alias; v2 đã chặn hai ca đó.
- **Dataset:** 60 task, 150 lượt ứng viên, 60 PASS, 90 FAIL. Giữ 25 mẫu duy nhất sau dedupe; 90 mẫu bị loại kèm lý do.
- **Code:** [src/sql_environment.py](src/sql_environment.py), [src/verifier.py](src/verifier.py), [src/generate_dataset.py](src/generate_dataset.py), [src/red_team_report.py](src/red_team_report.py).
- **Dữ liệu:** [data/sql_dataset.json](data/sql_dataset.json) và [data/verifier_red_team.json](data/verifier_red_team.json).
- **Kiểm thử:** `python -m unittest discover -s tests -v` → 15/15 test PASS.
- **Giới hạn:** Dataset được sinh bằng template seeded, chưa dùng model để sinh SQL; một số task có thể thiếu độ phủ nếu dữ liệu seed không tạo ra mọi tình huống biên.
- **AI coding assistant:** Đã dùng Copilot SDK trong VS Code để hỗ trợ triển khai code, test và tài liệu; kết quả được kiểm bằng test, demo và script sinh dữ liệu.

**Dựng một environment nhỏ có verifier, rồi dùng nó để sinh và lọc một dataset của riêng bạn.**

Đề tài, công cụ, model, ngôn ngữ, cách làm: bạn chọn. Không có starter pack, không có bước bắt buộc.
Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

![Task, environment, model, verifier, dataset; thử lừa verifier trước](assets/lab19-loop.svg)

## Hai phần

1. **Environment.** Một chỗ để model làm việc, và code biết thế nào là đúng.
   Tự hỏi: code chấm được không? Model có lúc đúng lúc sai không? Lừa được verifier không?
2. **Dataset.** Cho model chạy trong đó nhiều lần, giữ những gì verifier chấp nhận.

![Nhiều lượt chạy qua verifier; giữ một phần, phần bị loại có lý do](assets/lab19-funnel.svg)

### Vì sao chọn độ khó ở giữa

Task mà model luôn đúng hoặc luôn sai cho cùng một kết quả ở mọi lượt, nên verifier không phân biệt được gì.
Hình dưới tính tỉ lệ task có cả PASS lẫn FAIL theo pass rate *p* và số lượt *k*: `1 − pᵏ − (1 − p)ᵏ`.

![Tỉ lệ task có cả PASS lẫn FAIL theo pass rate và số lượt](assets/lab19-passrate.svg)

## Nộp ba thứ, kể cả những gì không chạy

![Ba thứ cần nộp: code, dataset, README](assets/lab19-deliverables.svg)

Miễn phí, máy chấm được, đo trung thực. Không cộng điểm cho dataset lớn. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Guide tương tác

Mở [`guide/index.html`](guide/index.html) trong trình duyệt (chạy offline): định hướng hai phần, vài trang
"hiểu thêm" có tương tác, công cụ, cách nộp, **24 tài liệu đọc thêm** và hỏi đáp.

[![Guide tương tác LAB 19](assets/guide-preview.png)](guide/index.html)
