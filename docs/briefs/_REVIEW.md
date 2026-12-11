# Brief: review 4 bước

Đọc trước: `PROJECT.md`, `PROGRESS.md` mục "Việc đang dở", rồi đối tượng và nguồn gốc liên quan. Review trên bản sao/worktree; chỉ đọc, không sửa đối tượng.

## Bối cảnh (đã xác minh)

- Đối tượng cần review: <file, thay đổi, hoặc quyết định>
- Phần ưu tiên / quyết định người dùng đã chốt: <ghi rõ>
- Điều đã kiểm và giả thuyết còn lại: <tách riêng>

## Làm

Dùng skill `review-4-buoc`. Trả lời cụ thể cho đối tượng:
1. Chuyên gia hàng đầu trong lĩnh vực này sẽ làm gì mà tài liệu chưa yêu cầu? Nêu ca biên, ràng buộc hoặc lỗi thường gặp.
2. Họ bắt đầu từ nguyên liệu thô nào? Đọc mã nguồn, dữ liệu hoặc tài liệu chính thức đúng phiên bản; đối chiếu các khẳng định chính.
3. Họ dùng phương pháp và công cụ nào? Nêu cách kiểm cụ thể còn thiếu.
4. Bằng chứng độc lập nào xác nhận từng lời hứa chính? Nêu lời hứa chưa có bằng chứng.

Sau đó kiểm interface giữa các phần, test có đo đúng điều hứa, và tham chiếu chéo với tài liệu liên quan. Không lật quyết định đã chốt nếu không nêu rõ cái giá.

## Được sửa / không được sửa

- Được: chỉ tạo một báo cáo `docs/reports/YYYY-MM-DD-review-<đối-tượng>.md`.
- Không: sửa đối tượng hoặc file khác; không cài gói, gọi server thật, hay dùng cờ bỏ qua quyền.

## Báo cáo

Ghi kết luận, 4 câu trả lời, kiểm interface/test/tham chiếu chéo, điều chưa kiểm. Xếp vấn đề theo mức **chặn / nên sửa / tùy chọn**. Tách rõ **đã kiểm bằng nguồn** (kèm link/đường dẫn) và **nhận định riêng**. Trong câu trả lời chỉ tóm tắt, nêu đường dẫn báo cáo.
