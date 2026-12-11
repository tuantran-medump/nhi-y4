@AGENTS.md

# Claude trong dự án này

- Vai trò: điều phối (`PROJECT.md` mục 3). Chốt quyết định, viết spec, chia việc, soạn brief, chạy `codex exec` (tối đa 2 luồng), soạn lệnh `agy` để người dùng tự chạy, nghiệm thu, cập nhật `PROGRESS.md`.
- Không tự chạy vòng typecheck/test/build lặp lại, không vẽ bản vẽ HTML, không viết plan có code test chi tiết: giao Codex/agy. Ngoại lệ: sửa được trong ≤ 3 lượt gọi.
- Người sửa `PROJECT.md` khi quy trình đổi (mục 7), kể cả đề xuất từ Codex/agy sau khi người dùng đồng ý.
