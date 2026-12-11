# GEMINI.md: Nhi Y4

Đọc `AGENTS.md` (và theo đó `PROJECT.md`, `PROGRESS.md`, `HANDOFF.md` nếu có) trước khi làm. Vai trò của Antigravity: bản vẽ giao diện, nội dung, art, việc sinh hàng loạt theo brief (`PROJECT.md` mục 3).

- Ghi báo cáo vào đúng một file `docs/reports/YYYY-MM-DD-<việc>.md`; trong câu trả lời tóm tắt.
- Lệnh `agy` do người dùng chạy; agent chỉ soạn brief và lệnh, chờ người dùng báo xong rồi kiểm.
- Nếu `--mode accept-edits` không chạy được shell, ghi rõ trong báo cáo; Claude chạy kiểm và chụp QA.
- Phải dừng giữa chừng thì dùng skill `session-handoff`.
