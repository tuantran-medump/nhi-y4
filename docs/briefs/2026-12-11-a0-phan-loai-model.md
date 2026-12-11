# Brief: A0 bước 2, xếp loại file "cần xem" bằng model local

## Mục tiêu
Viết `toolbox/scripts/a0_classify.py`: đọc `sort_map.csv` (do `a0_sort.py` ghi), cho model local đọc đầu mỗi file rồi đề xuất loại và chuyên khoa; chấm được trên tập có đáp án.

## Bối cảnh đã xác minh
- Đọc `toolbox/scripts/a0_sort.py`, `toolbox/lib/vlm.py` (lớp `Server` khởi llama-server, `config.json` khóa `vlm`, Qwen3.5-9B có mmproj), `toolbox/lib/common.py`, `toolbox/profiles/nhi-y4.json`.
- Dữ liệu thật (chỉ đọc, ngoài worktree): `D:/nhi-y4-chay-lai-toolbox/data/sort_map.csv` (1379 dòng, 659 `needs_review=yes`; có cột `sha256`, `source`), đáp án `D:/Downloads-OneDrive/OneDrive_3_11-10-2026/danh_sach_sap_xep.csv` (cột `Duong dan goc`, `Ten file`, `Thu muc moi`).
- Luật hiện tại sai chủ yếu ở loại: slide bài giảng không có chữ gợi ý trong đường dẫn nên nằm ở "cần xem"; khoảng 20 ghi chú bị xếp thành Test.
- Máy: Windows, RX 6600 8 GB. Mỗi lúc một yêu cầu.

## Yêu cầu và ca kiểm
| Khi … thì … phải … | Chứng minh |
|---|---|
| Nhiều dòng cùng `sha256` thì chỉ hỏi model một lần, kết quả áp cho mọi dòng | |
| PDF/DOCX/PPTX có chữ thì gửi đường dẫn tương đối + chữ đầu file (cắt ngắn); PDF ít chữ hoặc ảnh thì gửi thêm ảnh trang đầu đã thu nhỏ | |
| File không đọc được (m4a, ppt cũ, hỏng) thì ghi lỗi vào cột riêng, không dừng cả lượt | |
| Model trả nhãn ngoài danh sách, JSON hỏng hoặc "không chắc" thì file vẫn ở "cần xem" | |
| Chạy lại thì bỏ qua file đã có trong cache (ghi cache sau từng file) | |
| Có `--score CSV` thì in độ đúng và tỷ lệ còn "cần xem", riêng cho loại và chuyên khoa, tách hai nửa dev / giữ lại theo `sha256` | |
| Có `--include-placed` thì hỏi cả file luật đã xếp và in số chỗ model khác luật, độ đúng của mỗi bên ở các chỗ đó | |
| Chạy thì chỉ ghi `model_map.csv` và cache trong `NHI_TOOLBOX_HOME/data/`; không sửa `sort_map.csv`, không chép hay đổi tên file | |

- Thêm `--limit N` và `--ids`/tương đương để thử vài file. In tiến độ mỗi 20 file.
- Nhãn lấy từ `sort_rules` của hồ sơ (không viết cứng tên môn Nhi trong code, để dùng cho Nội). Nội trong prompt phải mô tả cách phân biệt: Slide, CBL - Case, Notes, Textbook, Bệnh án, Pretest, Test.
- Prompt chỉ được chỉnh theo nửa dev (bạn không chạy được model nên chỉ cần tách sẵn).
- Tắt chế độ suy nghĩ của model nếu `vlm.py` có cách làm; đặt `max_tokens` nhỏ.

## File được sửa
`toolbox/scripts/a0_classify.py` (mới), `toolbox/tests/test_a0_classify.py` (mới), `toolbox/lib/vlm.py` (chỉ thêm hàm, không đổi hành vi cũ).

## File không được sửa
Mọi file khác, gồm `a0_sort.py`, `data/`, `kho/`, `PROGRESS.md`, `PROJECT.md`. Không ghi gì vào `D:/`.

## Lệnh kiểm
`python -m unittest discover -s toolbox/tests` (test dùng server giả và file tạm, không cần model hay mạng).

## Báo cáo
Câu trả lời cuối: file đã đổi, số test thật, mã commit, lệnh chạy thật mẫu, điều chưa kiểm được. Commit trên nhánh `codex/a0-phan-loai`. Không push, merge.
