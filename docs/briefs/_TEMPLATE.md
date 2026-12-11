# Việc: <tên ngắn>

Đọc trước: `PROJECT.md` (mục 2, 3, 5), rồi <đường dẫn spec/plan nếu có>. Bạn ở worktree `<đường dẫn>`, nhánh `<codex|agy>/<việc>`. Chỉ sửa trong worktree này. Không push, merge, deploy.

## Bối cảnh (đã xác minh)
<Điều đã biết chắc: nguyên nhân, dữ liệu, ảnh. Ghi rõ cái gì còn là giả thuyết.>

## Làm
1. <bước cụ thể, kết quả mong đợi>

## Skill (việc giao diện bắt buộc; việc khác bỏ mục này)
Đọc trước khi làm: `impeccable`, `frontend-design`, `design-taste-frontend`. Xong chạy `audit`, `polish`.

## Được sửa / không được sửa
- Được: <file, thư mục>
- Không: <file, thư mục; repo khác; cấu hình bí mật>

## Kiểm (bắt buộc, báo số thật)
- <ca kiểm cụ thể>
- Lệnh: <typecheck> · <test> · <build> đều PASS. Commit trên nhánh: `<type>(<scope>): <mô tả>`.

## Báo cáo
Ghi báo cáo vào `docs/reports/YYYY-MM-DD-<việc>.md` (một file); trong câu trả lời chỉ tóm tắt. Có spec thì kèm bảng ca kiểm → test/lệnh chứng minh (K1, K2…). Nêu file đã sửa, skill đã đọc, mã commit, số test, kết quả từng lệnh, điều còn vướng, đề xuất đổi quy trình (nếu có).
Phải dừng giữa chừng: skill `session-handoff` (ghi `HANDOFF.md`, commit `wip:`).
