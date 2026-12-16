# AGENTS.md: Nhi Y4

Đọc trước khi làm bất cứ việc gì:
1. `PROJECT.md`: quy tắc cứng, vai trò, pipeline, bàn giao, cách tùy biến quy trình.
2. `PROGRESS.md` mục "Việc đang dở".
3. Nếu worktree đang mở có `HANDOFF.md`: đọc nó và làm tiếp, không làm lại phần đã xong.

- Xác định Chỉ huy, Người làm và Người kiểm theo `PROJECT.md` mục 3. Chỉ Chỉ huy hiện tại sửa `PROGRESS.md` và đề nghị merge.
- Chỉ sửa file brief cho phép, trong worktree và nhánh được giao. Không push, merge, deploy.
- Trước khi báo xong: chạy lệnh kiểm ở `PROJECT.md` mục 1, báo số thật; commit trên nhánh.
- Khi bàn giao, theo `PROJECT.md` mục 5 và skill `session-handoff`. Dùng mẫu 8 mục và commit `wip:` trên nhánh việc nếu phải dừng giữa chừng.
- Agent được tự gọi `agy` (từ 2026-12-16; tối đa 2 phiên agy cùng lúc trên cả máy, trần 3; chỉ tính phiên đang chạy việc). Lỗi quota/429/mã 3 thì dừng mọi lệnh agy và báo.
- Thấy quy trình không hợp: Người làm và Người kiểm đề xuất trong báo cáo theo `PROJECT.md` mục 7. Chỉ huy cập nhật quy trình theo mục đó.
