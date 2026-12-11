# Bàn giao: tách hồ sơ và A0

- **Ngày / nhánh / worktree:** 2026-12-11 · `codex/tach-ho-so` · `C:\Users\Admin\orca\nhi-y4-codex-ho-so`.
- **Trạng thái:** đang dở; đã có commit WIP. Không push/merge/deploy.
- **Brief:** hoàn tất `docs/specs/2026-12-11-tach-ho-so.md` K1–K9; sửa các file được phép; báo cáo `docs/reports/2026-12-11-tach-ho-so.md`.
- **Đã làm:** chuyển một phần cấu hình riêng sang profile; thêm A0 (plan/apply/score); thêm 3 test; cập nhật bảng script và bằng chứng hiện có. Đọc `docs/reports/2026-12-11-tach-ho-so.md` trước khi tiếp tục.
- **Kiểm:** Python 3.15 full suite 323 test, 322 pass, một fail baseline `test_lock_blocks_second_run_and_clears_stale`; 3 test mới PASS. Python 3.12 thiếu pymupdf. `git diff --check` sạch.
- **Còn lại theo thứ tự:** (1) thiết kế/hiệu chỉnh luật A0 trong `toolbox/profiles/nhi-y4.json`, chạy score theo loại/chuyên khoa; (2) test A6 với 3 sách/profile giả và rà mọi script còn phụ thuộc source/output config; (3) đối chiếu A1–A6 byte trên 2 bản dữ liệu ở scratchpad; (4) đối chiếu HTML trước PDF; (5) full test, cập nhật K1–K9/report; (6) xóa file này và commit hoàn tất.
- **Giới hạn dữ liệu:** cây chính và cây nguồn không sửa. Lệnh A0 score dùng `NHI_TOOLBOX_HOME` trong scratchpad; kết quả 654/654 cần xem do hiện chưa khai báo luật.
- **Lệnh kiểm:** `& 'C:\Users\Admin\AppData\Local\Python\pythoncore-3.15-64\python.exe' -m unittest discover -s toolbox/tests`.
- **Prompt tiếp tục:** mở worktree trên; đọc `PROJECT.md` mục 2, 3, 5, 8, spec, rồi file báo cáo và `HANDOFF.md`; tiếp tục các bước còn lại trong handoff; chỉ sửa phạm vi đã duyệt; không chạy agy/model, không sửa cây chính/nguồn, không push/merge/deploy.
