# Trả nợ kỹ thuật cho lần chạy lại Nhi Y4

## Đã làm

- Gộp `codex/a0-phan-loai` vào `codex/no-chay-lai` tại `98a9434`. Git tự gộp, không có xung đột.
- Sửa `a0_sort.apply()` tại `596eaaa`. Mỗi SHA-256 có ít nhất một bản đã phân loại được xét chép. File khác nội dung trùng tên nhận hậu tố `(2)`, `(3)`, v.v. Nếu SHA-256 đã có trong cây đích, kể cả bản chép tay mang tên khác, script giữ file hiện có. CLI ghi từng dòng chép hoặc bỏ qua và lý do vào `data/sort_apply_log.csv`. Test giả kiểm đủ bốn nội dung, giữ nguyên file cũ và lượt hai chép 0 file.
- Đưa `classify_mac.py`, `slide_notes.py`, `copy_final.py`, `a3_mac.py`, `reuse_kho.py` và `docx2pdf.vbs` vào toolbox tại `bc921d5`. `GATE_URL` ưu tiên hơn `gate_url` trong cấu hình hoặc hồ sơ. Các script dùng `NHI_TOOLBOX_HOME`, `TOOLBOX_PROFILE` và tham số CLI cho đầu vào, đầu ra. `slide_notes.py --list-docx` tạo TSV UTF-16 cho VBS.
- Bỏ `extra_copy.py` vì `apply()` đã xử lý cả trùng tên lẫn trường hợp bản đầu cần xem. Kiểm tra xác nhận `a0_classify.py` chạy độc lập với `combine.py`. Hai script dùng bản đồ phân loại cuối có thể nhận CSV ghép qua `--map` hoặc ghép từ bản luật và bản model bằng hàm dùng chung, ưu tiên luật theo SHA-256. Không nhập `combine.py`, `eval.py`, `step3.py`, `soat.py`, `summary.py` và `raw.py`.
- Sửa renderer tại `618bdc2`. Chỉ áp kiểu danh sách La Mã cho các số La Mã hợp lệ có mục liền số cùng mức thụt lề. Các lựa chọn `A.`, `B.`, `C.`, `D.`, `I.`, `V.`, `X.`, `L.` và `M.` trong test giữ kiểu đoạn văn. Test kiểm cả chuỗi `I.`, `II.`, `III.` có mục con.
- Cập nhật bảng script ở mục 8 của playbook. Các bước đều đã commit trên nhánh việc. Kiểm lại `main` vẫn ở `bd4f012`. Git cảnh báo sandbox không cho tạo `packed-refs.lock` nhưng merge và commit đều thành công.

## Kết quả kiểm

| Lượt kiểm bằng Python 3.15 | Kết quả |
|---|---|
| Toolbox trước khi gộp, tại `bd4f012` | 325/326 qua |
| Toolbox ngay sau gộp, tại `98a9434` | 330/331 qua |
| Toolbox cuối | 339/339 qua |
| Hoctap cuối | 42/42 qua |

Hai lượt kiểm mốc cũ đều lỗi ở ca kiểm khóa `test_lock_blocks_second_run_and_clears_stale`. Sandbox trả `Access denied` cho `tasklist`. Test cuối giả lập phép kiểm PID để kiểm độc lập hành vi chặn khóa còn sống và xử lý khóa cũ. Mã thực thi của khóa giữ nguyên.

Kiểm toàn bộ `toolbox/scripts` và `toolbox/tests` theo biểu thức trong brief không có dòng khớp. Năm CLI Python mới trả trợ giúp. `git diff --check` sạch.

## Chưa chạy và việc cần nghiệm thu

- Chưa chạy gate thật, Word/VBScript hoặc quy trình trên dữ liệu thật. Phần TSV được kiểm bằng test với đường dẫn giả. Renderer được kiểm ở đầu ra HTML, không dùng Edge hoặc trình duyệt.
- Khi Claude nghiệm thu tích hợp, dùng hồ sơ chạy lại riêng với URL gate đã cấu hình và `prefix` gán mã `N` cho `Slide kèm ghi chú`. `copy_final.py` chỉ áp bản xếp vào thư mục đích và ghi log, không tự sửa hồ sơ.
- Claude có thể nghiệm thu phép kiểm PID thật trên máy cho phép `tasklist`. Người dùng quyết định có gộp nhánh việc vào `main` sau khi nghiệm thu.
