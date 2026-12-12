# Nhi Y4: tiến độ

Chỉ huy hiện tại: chưa xác nhận · quota còn: chưa có số liệu để so sánh

Cập nhật: 2026-12-12. Chỉ Chỉ huy sửa file này theo `PROJECT.md` mục 3 và 5. Người làm trên nhánh riêng ghi `HANDOFF.md` trong worktree. Chuyển từ `HANDOFF.md` cũ ngày 2026-12-11 (bản cũ xem git `880f3cc`).

## Việc đang dở

- **Chạy lại quy trình trên Nhi từ file gốc** · 2026-12-11 · tách hồ sơ + A0 đã merge vào `main` (`b25c1c8`, chưa push; 326/326 test toolbox, 42/42 hoctap). Người dùng: "ok chạy tiếp đi" (2026-12-11). Chưa bắt đầu chạy lại. Các bước:
  - **Đã làm 2026-12-11 · bước 1:** `--apply` vào `D:\nhi-y4-chay-lai` (387 file, đủ mọi nội dung được xếp; 10 file `a0_sort --apply` bỏ sót do trùng tên hoặc bản đầu "cần xem" chép bằng `D:\nhi-y4-chay-lai-toolbox\extra_copy.py`: cần sửa `apply()`). Home và hồ sơ riêng: `D:\nhi-y4-chay-lai-toolbox` (`NHI_TOOLBOX_HOME`, `TOOLBOX_PROFILE=...\profile.json`). **Bước 3 (với luật hiện tại):** 314 nguồn: 79 đúng, 23 sai loại (20 Notes → Test), 212 "cần xem" (161 slide); `step3.py` cùng thư mục, chạy lại sau bước 2.
  - **Bước 2 chạy xong 2026-12-11 (Mac mini, Qwen4 Unbound, 793 nội dung, 12,5 phút):** `toolbox/scripts/a0_classify.py` trên nhánh `codex/a0-phan-loai` (`c08dd1d`, 331/331 test, **chưa merge**; trỏ Mac bằng `D:\nhi-y4-chay-lai-toolbox\classify_mac.py`, chưa đưa vào repo: cần cho `config.json` nhận URL gate). Chạy lại: `run_classify.sh`; ghép + chấm: `combine.py` → `combined_map.csv`. Giữ luật ở chỗ luật đã xếp (luật thắng model 28–9 ở chỗ khác nhau), model chỉ cho "cần xem". Nửa giữ lại, đúng cả loại và khoa: luật 167/185 (90%), model 102/141 (72%); nhầm chủ yếu Slide ↔ Notes/CBL. Bước 3 với bản ghép: 314 nguồn đúng 216 (trước 79), sai loại 81, sai cả hai 4, cần xem 13.
  - **2026-12-11 · người dùng:** thêm loại **Slide kèm ghi chú** (ba loại: slide sạch, slide kèm ghi chú, notes); 314 nguồn trong manifest có thể xếp sai, đang soát (`soat-314.html`). Thử phân ba loại bằng cách cho model nhìn 4 trang: `slide_notes.py` → `soat-slide-notes.html` (30 file lệch Slide/Notes: 6 sạch, 10 kèm ghi chú, 6 notes, 8 chưa phân được do docx/pptx), chờ người dùng kiểm; chưa chốt mã trích dẫn cho loại mới.
  - **2026-12-11 · người dùng xác nhận** cách phân ba loại là đúng; PPT/PPTX tự vào Slide; slide kèm ghi chú dùng mã `N` (thư mục riêng `Tài liệu/Slide kèm ghi chú`). Đã chạy `slide_notes.py all` (289 file: 128 sạch, 130 kèm ghi chú, 29 notes, 2 chưa phân được) → `slide_notes.json`, `soat-slide-notes.html`; DOCX chuyển PDF bằng `docx2pdf.vbs` (PowerShell COM Word lỗi `TYPE_E_CANTLOADLIBRARY`, VBScript chạy được).
  - **Đã chép bản xếp cuối 2026-12-11** (người dùng: "chép đi"): `D:\nhi-y4-chay-lai` có 769 file, mỗi file một nội dung (Pretest 212, Test 117, Bệnh án 106, Slide 112, Slide kèm ghi chú 97, CBL 84, Notes 22, Textbook 19); 24 file "cần xem" không chép (`can_xem.txt`). `copy_final.py` + `copy_final_log.csv`. Người dùng nêu "file chữ trơn không ghi chú → Slide" rồi bảo "không cần thiết": **không chạy lại**, 29 Notes giữ nguyên.
  - **Bước 4 · A1–A6 xong 2026-12-11** trên `D:\nhi-y4-chay-lai` (home `D:\nhi-y4-chay-lai-toolbox`; `toolbox/kho`, `data` cũ không đổi). 334 file: S 112, N 119 (97 kèm ghi chú + 22 Notes), C 84, G 2, R 17; không mã trùng, 8 bản trùng. Chữ của 266 file chép từ kho cũ theo sha256 (`reuse_kho.py`), OCR thử 3 trang khớp 100%, còn lại OCR bằng Tesseract. Bản đồ trang G1/G2 chép từ bản cũ đang dùng cho các bài đã soạn (bản dựng mới ở `data\pagemap_G*.csv.a4-moi`). A6: 1508 liên kết (cũ 1124). Cần xử lý tay: C055 (`.m4a`), N013 (`.doc`).
    - **Thiếu so với bản cũ:** 41 nguồn cũ không còn trong `Tài liệu` (`nguon_cu_khong_con.csv`): 20 Notes nay là Test, 8 nay là Bệnh án, 13 không được chép; mất 180 liên kết bài - nguồn. Chờ người dùng soát.
  - **Bài thử giai đoạn B: G1-B03** (tâm vận; chưa soạn lần nào, 17 trang slide kèm ghi chú). Đã chép lại trang 39–49 bằng Unbound trên Mac mini (`a3_mac.py`; chưa đo độ chính xác, soi trang 42 thấy sai 1 chữ "sõi"→"sôi"), B1, task soát B2 (11 trang) và task viết tay B4. `review` và `ink` xong 2026-12-11 (56 chỗ sửa; Claude soát dấu, không phải sửa thêm). `blocks` (8 khối), `layout` xong; Claude đã ghép `body.md` (khớp từng từ), `b3_novel.py`, `b5_evidence.py`, `b5_annotate.py G1-B03 number`. `cards`, `compose` người dùng đã chạy; B6, B7 xong (mục dưới).
  - **G1-B03 dựng xong 2026-12-11** (người dùng chạy cards, compose; Claude làm B6, B7): `check_lesson` trả về rỗng; 2 PDF ở `D:\nhi-y4-chay-lai\Bài học\Tổng quát` (16 trang) và `...\Bài học - mẫu B14\Tổng quát` (18 trang). **Chờ người dùng xem.** 1 mâu thuẫn (mốc ngồi 6 tháng, theo CDC, mã E39/E40 trong home chạy lại; `lessons.csv` home đó ghi hiệp hội CDC). Sửa lỗi agy: ASO → ASQ, thêm K-ABC, phản xạ nguyên phát ghi rõ tuổi thai. Bản agy gốc: `notes.agy.json`, `extra.agy.json`. Lỗi còn lại của renderer: đáp án "C." bị hiểu là số La Mã nên thụt lề (`b7_render.py`); thứ tự A, C, B, D theo hai cột của sách. `progress.py` đã đánh dấu B1–B7. Đã tách tay một dòng trong `body.base.md` (đáp án D câu 2 dính với tình huống sau): chạy lại B1/layout sẽ mất. `check_fonts.py` (viết cho hoctap) báo font Type3 và Coiny ở tiêu đề mẫu B14, dấu hiển thị đúng. **Chờ quyết:** hiệp hội trọng tài của bài này (CDC, AAP, hay ghi "Chưa thấy có nguồn... xác nhận").
  - **Còn nợ:** `a0_sort.apply()` bỏ sót file trùng tên và bản trùng sau bản "cần xem"; nhánh `codex/a0-phan-loai` chưa merge; đoạn nối gate (`classify_mac.py`), phân ba loại (`slide_notes.py`), `copy_final.py`, `a3_mac.py`, `reuse_kho.py` còn ở `D:\nhi-y4-chay-lai-toolbox`, chưa vào repo (cần cho bộ Nội).
  1. `scripts/a0_sort.py D:\Downloads-OneDrive\OneDrive_3_11-10-2026` chạy plan trước (chỉ đọc), rồi `--apply` vào thư mục **ngoài OneDrive và ngoài thư mục gốc** (vd `D:\nhi-y4-chay-lai`; D: còn 46 GB). Đặt `NHI_TOOLBOX_HOME` riêng (chép `data/` nền: lessons, topic_keywords, ocr_dict, pagemap_overrides, external_sources) và `TOOLBOX_PROFILE` riêng trỏ `source_root` vào đó. Không đè `kho/`, `data/`, 30 bài hiện có. `--apply` mới chỉ test trên dữ liệu giả.
  2. File "cần xem" (659/1379; trên tập có đáp án 286/654, chủ yếu thiếu loại): thử model local đọc trang đầu để xếp loại, chấm bằng `--score` với `danh_sach_sap_xep.csv`.
  3. So bằng sha256 với `data/manifest.csv` hiện có: 314 nguồn có rơi đúng tiền tố (S/C/N/R) và chuyên khoa không (tiền tố quyết định mã trích dẫn).
  4. Chạy A1–A6 trên bản mới (OCR: dùng lại chữ theo sha256, chỉ thử OCR vài trang), rồi thử 1 bài giai đoạn B (bước agy do người dùng chạy), người dùng xem trước khi làm thêm. Không soạn lại 30 bài.
- **Review bệnh án VP–tiêu chảy cấp, mục F** · agy · worktree `C:\Users\Admin\orca\nhi-y4-agy-benhan` (`agy/review-benh-an`, chỉ có file chưa theo dõi trong `on-tap/benh-an-*`). Chờ người dùng tự chạy: `cd C:\Users\Admin\orca\nhi-y4-agy-benhan` rồi `agy -p "Đọc on-tap/benh-an-vp-tcc/.agy-brief.md và làm đúng theo đó" --model gemini-4-neon-medium --mode accept-edits`; xong thì Claude tổng hợp vào báo cáo `docs/reports/2026-12-08-review-benh-an-tcc-viem-phoi.md`. **Không xóa worktree này** trước khi xong.
- **hoctap (sản phẩm học tập)** · worktree `C:\Users\Admin\orca\nhi-y4-hoctap` (`claude/hoc-tap-giai-doan-2`), có commit chưa merge, và `build_tong.py`, `viettat.py` chưa commit. Nội dung ở `toolbox/hoctap/content/`, PDF ở `out/` (không vào git). Dựng: `python build_cheatsheet.py content/<TÊN>.md --style warm --out out --pdf` (bắt buộc `--out out`).
  - Đã có PDF chưa chép lên OneDrive/Drive/artifact: `out/TIEM-CHUNG-warm.pdf` (6 trang, cần soát cột tháng Imojev/MMR, viết tắt, chưa chạy `check_sources`), `out/DD-tong-warm.pdf` (29 trang, có mục lục và bảng viết tắt).
  - Đã đặt trước đó: Cheatsheet Dinh dưỡng 10 bài, hai tờ tiếp cận (đau bụng cấp, nôn ói), HCTH, VCTC ở OneDrive `NHI_Y4_SAP_XEP/Cheatsheet/`.
- **Ôn tập** · `on-tap/` (không vào git): 2 bộ × 200 câu tự luận tiêu hóa/dinh dưỡng/tiêm chủng/tâm vận, đáp án chưa dò từng câu với sách (tâm vận lấy từ OCR thô); poster tư vấn nuôi dưỡng.
- **kb-y4** (`C:\Users\Admin\orca\kb-y4`, không có remote): chờ người dùng duyệt 16 cạnh lấy trang theo `<<pN>>` (`kb-y4\review\edges-moi-2026-11-24.md`). HCTH.md dòng 102/125/132 chưa tách được trang; vế "giảm liều khi creatinin tăng >30%" đang ở mục kháng corticoid trong khi nguồn đặt ở mục tái phát thường xuyên. Excalidraw chưa kiểm giao diện tương tác.
- **Thử model qua OpenRouter** · chưa bắt đầu, chờ người dùng có `OPENROUTER_API_KEY` và nhắn "chạy bài thử API" (mới được gửi nội dung giáo trình ra ngoài). Model: Qwen 3.6 27B, Qwen 3.6 35B-A3B, Gemma 4 31B, gpt-oss-120b, DeepSeek V4.1 Flash. Đề xuất chờ gật: viết `toolbox/kho/bakeoff/or_run.py` (key từ biến môi trường), chấm bằng `score.py` (đáp án 56 chú thích; mốc Sonnet 46, Hydrogen 41, Haiku ~30). OCR: `toolbox/kho/bench_neon/G1-B04/`. Ngưỡng mua máy: ≥35/56.

## Chờ quyết

- File chưa theo dõi ở `main` từ trước: `debug.log`, `extra_data.py`, `ocr-qwen-test.png`, `on-tap/`, `docs/reports/`, `docs/superpowers/{assets,plans/2026-11-24-*,specs/2026-11-24-*}`, `toolbox/data/{gaps,ink_cache,lesson_sources,manifest,pagemap_*,progress}`: giữ, commit hay bỏ.
- kb-y4: tạo remote; xóa nhánh thừa `claude/kb-giai-doan-1` (cùng commit với `main`).
- Đề xuất chưa quyết: luật ô gộp nhiều cột trong `toolbox/templates/prompts/blocks.md`; thử DeepSeek-OCR 3B (RX 6600) so với Qwen3.5-9B; cheatsheet Viêm mạch máu IgA; hộp nhân trắc cho cheatsheet B05; bài học Tiêm chủng dựng lại 27 trang (người dùng nói "chưa cần làm" 2026-12-08); xóa `.agy-brief.md` cũ ở gốc worktree hoctap.
- Còn mở: ghi chú viết tay trong CBL đau bụng/nôn; đau bụng mạn/tái diễn; kiểm chéo bằng Opus hai tờ tiếp cận; 283 lời giải đề còn thiếu; bài trắc nghiệm B07 có đáp án Q1, Q5 mâu thuẫn bài giảng (cần hỏi giảng viên); cheatsheet Dinh dưỡng Bài 1 và 9 (người dùng nói 10 bài là đủ); xóa artifact pretest cũ của subagent (`DtVP2kofbyj2XmQbDETGNW`); cài đọc ảnh trên Mac mini; luật `read_ink.md` mới chưa chạy thử lại trên ảnh t018 của G1-B04; các mục "Cần bổ sung" cần bịa nội dung sách thì để nguyên.

## Bảng việc

| # | Việc | Spec / plan | Trạng thái |
|---|---|---|---|
| 1 | Bài học chuẩn theo lô chuyên khoa | `toolbox/PLAYBOOK.md`, `toolbox/docs/plan-toolbox.md` | Dinh dưỡng, Huyết học: chờ người dùng review |
| 2 | hoctap + kb-y4 giai đoạn 1–3 | `docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-*.md` | Xong (gói research vào agent-kit) |

## Đã deploy

- _(không có deploy; sản phẩm đặt thủ công lên OneDrive/Drive)_

## Lịch sử

- 2026-12-11 · chuyển sang agent-kit v1.0.0 (`HANDOFF.md` → `PROGRESS.md`, `PROJECT.md`), người dùng đồng ý merge và push.
- 2026-12-08 · review 2 bệnh án tiêu chảy (`docs/reports/2026-12-08-*.md`, chỉ góp ý); ngân hàng câu hỏi 2 × 200 câu; cheatsheet Tiêm chủng; Dinh dưỡng tổng 29 trang.
- 2026-12-02 · cheatsheet Dinh dưỡng 10 bài (OneDrive, Drive, artifact); quy tắc cheatsheet đúng mẫu vào PLAYBOOK §7.6; commit và push PLAYBOOK, `drive_links.csv`, `ocr_dict.tsv`.
- 2026-11-29 · link Drive khối Tiêu hóa–Dinh dưỡng (G2-B01…B12, mẫu B14); hai tờ tiếp cận đau bụng cấp, nôn ói.
- 2026-11-24 · kb-y4 giai đoạn 1 (55 thực thể, 84 cạnh), hoctap giai đoạn 2 (ba phong cách, merge `87c5cae`), giai đoạn 3 (gói `research` của agent-kit).
- 2026-11-19 · chọn model agy: `review`, `ink` dùng Neon (`6c3d163`); `blocks`, `cards`, `compose`, `layout` giữ Hydrogen.
- Cheatsheet HCTH, VCTC (`toolbox/kho/cheatsheet/`, repo `nhi-y4-bai-hoc` `80ab7b7`).
