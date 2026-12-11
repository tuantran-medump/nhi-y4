# Việc: làm nốt tách hồ sơ và A0 (lần 2, cũng là lần cuối)

Đọc: `PROJECT.md` (mục 2, 3, 5, 8), `docs/specs/2026-12-11-tach-ho-so.md`, `HANDOFF.md`, `docs/reports/2026-12-11-tach-ho-so.md`, brief lần 1. Worktree và nhánh như cũ; không push/merge/deploy, không gọi `agy`/model.

## Đã kiểm lại
- Commit `08c96a6`: 324/324 test PASS với `C:\Users\Admin\AppData\Local\Python\pythoncore-3.15-64\python.exe`. Dùng đúng Python này.
- A0 chưa xong: `sort_rules` rỗng nên 654/654 "cần xem". K2, K3 chưa chạy.

## Làm
1. A0: đích có dạng `<loại>/<chuyên khoa>` (xem cột `Thu muc moi` trong csv, vd `Tài liệu/Slide/Hô hấp`, `Pretest/Thận niệu`). Làm **hai bộ luật độc lập** trong hồ sơ: loại và chuyên khoa (chuyên khoa thường nằm ở tên thư mục gốc như `1. HÔ HẤP`, `THẬN`), rồi ghép. Tên thư mục đích đúng như csv. Được dùng dấu hiệu chung ngoài tên file nếu cần (đuôi file, trang PDF ngang là slide), không viết tên file nguyên vẹn vào luật. `--score` in tỉ lệ đúng và cần xem theo loại và theo chuyên khoa. Mục tiêu ≥ 85% đúng trong số đã xếp; không đạt thì báo số thật và nhóm sai nhiều nhất, đừng ép luật theo từng file.
2. Kiểm danh sách `specialties` trong hồ sơ có khớp giá trị mà A1/A6 thật sự dùng không (đối chiếu `manifest.csv` thật); sửa nếu lệch. Thêm test A6 với hồ sơ giả (K4).
3. K2: hai thư mục tạm dưới `C:\Users\Admin\AppData\Local\Temp\claude\s\052692270173\scratchpad\k2` (`cu`, `moi`). Code cũ lấy bằng `git archive main toolbox` giải ra thư mục tạm. Chép `data/` và `kho/*/p*.txt` từ cây chính (chỉ đọc, bỏ ảnh, không OCR lại A3). Chạy A1, A2, A6 bằng cả hai, so byte `manifest.csv`, `lesson_sources.csv`.
4. K3: chép `kho/lessons/G1-B04` (hoặc bài đã xong khác) vào hai thư mục tạm, dựng bản Markdown/HTML trước PDF bằng code cũ và mới, so trùng (trừ ngày). Không cần chạy Edge.
5. Test full, điền K1–K9 trong spec và báo cáo, xóa `HANDOFF.md`, commit.

## Được sửa / không được sửa
Như brief lần 1.

## Báo cáo
Cập nhật `docs/reports/2026-12-11-tach-ho-so.md`; câu trả lời cuối tóm tắt số thật.
