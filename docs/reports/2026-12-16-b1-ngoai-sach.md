# Pipeline B cho bài ngoài sách nhiều nguồn

Ngày 16/12/2026 · Người làm Codex · nhánh `codex/b1-ngoai-sach` · commit triển khai `97f3e1ea49be3440bafdb3763ac146ba870906f0`.

## Phạm vi và kết quả rà soát

Đường dẫn dưới đây tính từ `toolbox/`. Đã rà `<<p`, `book`, `PAGE`, `MARKER`, ID khối và đường dẫn ảnh trong `scripts/` và `lib/`.

| Tệp và dòng | Thay đổi |
|---|---|
| `lib/common.py:88–114` | Đọc hai dạng dấu, tạo ID trang, mở rộng khoảng trang theo thứ tự CSV. |
| `lib/phi.py:9–43` | So tên nguyên cụm, không phân biệt hoa thường, dấu, kể cả Đ và đ. Dùng cùng vị trí khớp để che chữ và ảnh. |
| `scripts/b1_slice.py:40–75` | Tách đường sách dùng pagemap và đường slide dùng danh sách trang. Làm sạch từng slide, che và đếm số lần thay. |
| `scripts/b2_review.py:31–117` | Bỏ giả định một PDF và một số trang duy nhất. Chọn PDF theo mã, tách ID và khóa hoàn tất theo nguồn, giữ khóa số cho sách. Xử lý bản sao một trang trong RAM. |
| `scripts/b2b_layout.py:77,100,103,135,172` | Nhận cả hai dấu khi phân dòng, nối dòng, kiểm từ. Bỏ mã trích dẫn bổ sung trong fixed khi đối chiếu. |
| `scripts/b5_annotate.py:34–49,87–92` | Gắn nguồn của dấu cho từng dòng nội dung của bài slide, trừ tiêu đề và phần trong khối. Sách vẫn theo điều kiện FACT. |
| `scripts/agy_run.py:397–417,439`, `scripts/crop_fig.py:27–49` | Đọc ID khối có tiền tố nguồn, chọn ảnh review và PDF cắt đúng mã. CLI nhận số trang cũ, `S071:p3` hoặc dấu đầy đủ. |
| `scripts/b8_render_b14.py:22` | Phát hiện thêm khi rà soát. Cho phép dấu gạch nối trong ID khối khi thay lưu đồ B14. |
| `scripts/check_lesson.py:64–73` | Kiểm từ và số trong khối khi có fixed, vẫn yêu cầu fixed với sách. |
| `scripts/b3_novel.py:54–56`, `scripts/b5_evidence.py:55–58` | Loại mã thân bài theo từng bài ở cả hai bước, kể cả kết quả cũ và chữ viết tay. |
| `data/lessons.csv:38–40`, `data/topic_keywords.csv:30–32`, `data/lesson_pages.csv:1–5` | Giữ X-04, thêm X-04T (29 trang) và X-04H (67 trang), sao chép từ khóa X-04. |
| `PLAYBOOK.md:138` | Hướng dẫn ghép, che, gộp ý và cắt hình. |

Giữ nguyên A1/A4 vì chỉ phân loại và lập bản đồ sách. B2 OCR bỏ qua mọi dấu dạng `<<...>>`. B7 đã ẩn các dấu khi dựng HTML (163, 206), phân kiểu trích dẫn (132) và dùng book rỗng để bật nhãn ngoài giáo trình (311). Biến book trong B3 là danh sách từ của thân bài.

## Kiểm thử

Dùng Python 3.15 và PyMuPDF 1.28.2. `python -m unittest discover -s toolbox/tests` đạt 347/347, gồm 8 test mới. `python -m unittest discover -s tests` trong `toolbox/hoctap` đạt 42/42. `git diff --cached --check` đạt. Test gọi công cụ giả, không chạy agy thật.

| Mục brief | Test trong `tests/test_outside_book.py` |
|---|---|
| 1 | `test_markers_and_ranges` kiểm dấu cũ, mới và dấu sai. |
| 2 | `test_markers_and_ranges` và `test_catalog` kiểm thứ tự, khoảng rời và bốn dòng cấu hình. |
| 3 | `test_slice_with_and_without_masking` kiểm ghép, làm sạch, tên, hai dạng ngày, số lần che và khi bỏ biến. |
| 4 | `test_review_pixels_sources_and_resume` kiểm hai PDF khác chiều rộng cùng trang 2, điểm ảnh, chữ ngắt dòng, PDF gốc và chạy tiếp. `test_images_removed_without_list_and_missing_list_fails_closed` kiểm thiếu biến và đường dẫn sai. |
| 5 | `test_layout_citations_and_checks` kiểm B2b, B5 và HTML B7. `test_block_and_crop_source` kiểm ảnh review, đường dẫn cắt và thay lưu đồ B14. |
| 6 | `test_layout_citations_and_checks` bắt cả body_changed và block_number. |
| 7 | `test_no_self_evidence_even_with_cached_novel_and_ink` kiểm B3 và B5, giữ nguồn thuộc thân bài khác. |
| 8 | `test_catalog` kiểm book, society, nhóm và từ khóa. |

## Giới hạn và bàn giao

Đã kiểm trực tiếp trên PDF giả, đối chiếu [API trang PyMuPDF](https://pymupdf.readthedocs.io/en/latest/page.html) và [API sao chép trang](https://pymupdf.readthedocs.io/en/latest/document.html). Chưa thử trên dữ liệu thật hay xuất PDF hai bài. Không truy cập kho thật hoặc on-tap. Tên ngoài danh sách, chữ dạng nét vẽ và hình cắt từ PDF gốc cần được kiểm riêng trước khi chia sẻ. Không đặt NHI_PHI_LIST thì không che tên/ngày. Không thay đổi lesson_sources.csv.

Git báo không tạo được packed-refs.lock khi commit nhưng đã ghi commit triển khai và xác nhận bằng rev-parse. Main giữ nguyên `e7f8e06074969b91953f33e9ad7bb207866bc3ef`. Không push, merge hoặc deploy.
