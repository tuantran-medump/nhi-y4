# HANDOFF – nhi-y4

Sổ tay quy trình: `toolbox/PLAYBOOK.md`. Quy tắc agy (từ 2026-11-30): agent **không** tự chạy `agy` hay `toolbox/scripts/agy_run.py`; Claude đưa đúng lệnh, người dùng tự chạy từng lệnh một, báo xong rồi Claude mới áp và kiểm. Mã thoát 3 (402/403/429/quota) thì dừng hẳn, không làm thay.

## Trạng thái đang làm dở (cập nhật 2026-11-24)

- **Giai đoạn 2 hoctap (kb-y4 + bộ sản phẩm học tập): Task 1-8 xong, người dùng duyệt 2026-11-24.** Nhánh `claude/hoc-tap-giai-doan-2` (worktree `C:/Users/Admin/orca/nhi-y4-hoctap`, chưa push, chưa merge main). Kế hoạch và spec ở bản `main` của nhi-y4 (`docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-2.md`, `specs/2026-11-24-hoc-tap-kb-design.md`, chưa theo dõi), KB ở `C:/Users/Admin/orca/kb-y4`. Mã ở `toolbox/hoctap/` (đọc `CONTRACT.md` và `README.md` ở đó): `boxes.py`, `build_cheatsheet.py --style warm|clean|screen [--pdf]` (dấu `{rong}` cho mục rộng cả trang), `html_to_md.py`, `check_fonts.py`, `check_sources.py`, `check_roundtrip.py`, `kb_flow.py` + `check_diagram.py` (lưu đồ và markmap từ kb-y4), `build_typst.py` (thử), `excalidraw/entry.js` (thử). CSS `styles/*.css`; agy chỉnh `clean.css` và `screen.css` (3440d4a; agy chạy được với `--mode accept-edits`, lệnh shell bị từ chối). **Nội dung giáo trình không vào git**: `toolbox/hoctap/content/` (HCTH.md đã gắn nguồn, 0 ý `[?]`, Opus quyết; dòng 125 giữ mã cũ, dòng 45 `[G1:p209]` còn nghi sai; SO-SANH-HCTH-VCTC.md) và `out/` (PDF, ảnh, `duyet-gd2.html`). Codex bị sandbox chặn chạy exe (typst, mmdc, markmap, Edge) nên Claude tự chạy bước dựng; test của Codex từng khẳng định lỗi, luôn chạy lại thật. **Đã quyết/xong sau duyệt (2026-11-24):** giữ HTML (Typst chỉ là bản thử); Excalidraw: chuyển được lưu đồ sang `.excalidraw` (78 phần tử) và nạp lại bằng thư viện, chưa mở bằng giao diện tương tác; kiểm mã nguồn lại bằng Opus (HCTH 88 ý: sửa 8 dòng; bảng so sánh 109 mục: sửa 2 ô); KB `kb-y4` thêm 11 thực thể và 25 cạnh (16 cạnh lấy trang theo dấu `<<pN>>`, ghi trong ghi_chu, cần duyệt riêng: `kb-y4/review/edges-moi-2026-11-24.md`), 2 chỗ giáo trình không có nguồn ghi vào gaps (HCTH/Cushing, VCTC/VCTSM); đã merge nhánh vào `main` của nhi-y4 và push (87c5cae). Mã còn chưa chắc: HCTH dòng 102, 125, 132 (vế ghi chú gộp cụm mã, không tách được trang). **Việc kế:** giai đoạn 3, kế hoạch `docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-3.md` (đóng gói `agent-kit/addons/research`, bàn giao), chờ người dùng duyệt và chốt ba quyết định trong kế hoạch.
- **Việc mới nhận 2026-11-24: knowledge base `kb-y4` + bộ sản phẩm học tập (giao từ phiên Claude ở dự án Chat-Project).** Đọc spec `docs/superpowers/specs/2026-11-24-hoc-tap-kb-design.md` (mục "Đã chốt thay người dùng" là quyết định) rồi làm theo kế hoạch giai đoạn 1 `docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-1.md`. Giai đoạn 2 (bộ style chuẩn, cheatsheet Typst, lưu đồ, sơ đồ tư duy) và 3 (đóng gói `agent-kit/addons/research`, bàn giao) chỉ viết kế hoạch sau khi người dùng duyệt giai đoạn 1. **Giai đoạn 1 đã làm và được người dùng duyệt (2026-11-24):** repo `C:/Users/Admin/orca/kb-y4`, nhánh `claude/kb-giai-doan-1` (chưa push, chưa merge main), 55 thực thể, 84 cạnh cho HCTH (G1-B13) và VCTC (G1-B12), `kb_check.py`, `kb_query.py`, `kb_review.py` (bảng duyệt có link Drive), 16 test. Mười quan hệ (thêm `la_nguyen_nhan_cua`, `la_the_cua`, `dieu_tri`, `yeu_to_khoi_phat`) và loại thực thể `dieu_tri`. Luật: mọi danh sách cạnh gửi duyệt phải kèm link bấm được (`kb_review.py`). Codex viết script, Claude nạp cạnh. Chưa đối chiếu số trang với PDF. Đã merge vào `main` của kb-y4 (không push) và đối chiếu số trang với văn bản trích từ PDF (sửa 4 cạnh, commit e344797). Kế hoạch giai đoạn 2 đã soạn: `docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-2.md`, chờ người dùng duyệt. Hai điểm mở đã chốt: hộp màu áp cả ba phong cách; loại hộp khai báo bằng dòng `{hop: <loai>}` đầu mục. **Giai đoạn 2 đã bắt đầu (người dùng duyệt kế hoạch 2026-11-24):** worktree `C:/Users/Admin/orca/nhi-y4-hoctap`, nhánh `claude/hoc-tap-giai-doan-2` (3 commit, chưa push/merge). Task 1 xong: Typst 0.15.1 (winget), `mmdc` (phải trỏ Edge bằng file cấu hình, puppeteer không tải Chrome), markmap (phải dùng `--offline`) đều chạy thật, ghi ở `toolbox/hoctap/README.md`. Task 2 xong (`boxes.py`, 12 test cùng `check_fonts.py`, Codex viết, Claude kiểm: trên `warm2.pdf` bắt đúng lỗi ≥ rơi sang Comic Sans). **Phát hiện:** cheatsheet cũ `kho/cheatsheet/*.html` không có mã nguồn từng ý; người dùng chọn chuyển sang markdown `content/HCTH.md` rồi gắn mã nguồn bằng cách đối chiếu `body.md` của bài (ý không tìm được nguồn thì đánh dấu cho người dùng quyết). Việc kế: Task 3 (CSS ba phong cách + `tokens.css`, bố cục sạch/màn hình cần agy), Task 4 (chuyển HCTH.html sang md, trình dựng `--style`), rồi Task 5-8. Không chạy model local khi người dùng chưa bật lại. Hai file spec và plan mới chưa commit (cây làm việc đang có file chưa theo dõi từ trước). Cuối spec có mục "Đã duyệt: bộ style học tập (2026-11-24)" (ba phong cách B14 ấm / sạch tối giản / màu màn hình, quy chuẩn hộp màu) và bản dựng thử ở `docs/superpowers/assets/styles-trial-2026-11-24/`.

- **Thử model qua OpenRouter (chưa bắt đầu, chờ người dùng có key).** Model: Qwen 3.6 27B, Qwen 3.6 35B-A3B, Gemma 4 31B, gpt-oss-120b và **DeepSeek V4.1 Flash** (thay V4 Flash: DeepSeek đã khai tử V4 Flash, tên cũ chỉ tạm chuyển hướng sang V4.1; V4.1 Flash nhận ảnh, nên cho chạy cả phần ảnh G1-B04 `review`/`ink`; chưa rõ có mở trọng số không). Phiên 2026-11-21 chưa có `OPENROUTER_API_KEY`. Không có skill nào gọi OpenRouter; `toolbox/kho/bakeoff/run.sh` chỉ gọi agy/codex. Đề xuất đang chờ người dùng gật: viết `toolbox/kho/bakeoff/or_run.py` (đọc biến môi trường, dự phòng file `~/.openrouter_key` ngoài repo), ghi kết quả vào `out/` để `score.py` chấm. `compare_review.py` mà mục dưới nhắc không có trong `bench_neon/G1-B04/`: tìm trong repo hoặc viết lại phần so sánh. Đề:
  - Soạn chú thích: `toolbox/kho/bakeoff/` (task.md, body_numbered.txt, evidence_chunk.md), chấm bằng `score.py`, đáp án 56 chú thích. Mốc: Sonnet 46, Hydrogen 41, Haiku ~30, Qwen3.5-9B 0 (chặt)/19 (nới).
  - OCR: bài G1-B04, kết quả Hydrogen và Neon cùng các dòng đã đối chiếu ảnh ở `toolbox/kho/bench_neon/G1-B04/` (`review_diff.json`, `ink_diff.json`, `compare_review.py`).
  - Script đọc key từ biến môi trường `OPENROUTER_API_KEY`. Người dùng nhắn "chạy bài thử API" mới được gửi nội dung giáo trình ra ngoài. Không tạo tài khoản, không nạp tiền.
  - Kết quả quyết định mua máy: ≥35/56 mới đáng mua; chỉ đạt OCR thì Mac Mini M5 Pro 48GB (~63,5tr, Phúc Anh); DeepSeek V4 Flash gần Hydrogen thì cân nhắc 2× Strix Halo / Gorgon Halo 192GB. Tóm tắt nghiên cứu phần cứng nằm trong memory `local-model-purchase-eval`.
- **Chọn model agy (xong, 2026-11-19).** `review` và `ink` dùng Neon (`gemini-4-neon-medium`, commit 6c3d163). `blocks`, `cards`, `compose`, `layout` giữ Hydrogen (người dùng: "giữ Hydrogen đi"). Luật mới trong `toolbox/templates/prompts/read_ink.md` (chép đủ ghi chú tay ở vùng có chữ in) chưa chạy thử lại trên ảnh t018 của G1-B04.
- **Cheatsheet HCTH và VCTC (xong).** Nguồn `toolbox/kho/cheatsheet/` (HTML + style.css, in bằng Edge headless), PDF ở `NHI_Y4_SAP_XEP/Cheatsheet/` trên OneDrive, đã đẩy repo riêng `nhi-y4-bai-hoc` (commit 80ab7b7). VCTC đã có mục nguyên nhân và biến chứng. Gợi ý chưa làm: cheatsheet Viêm mạch máu IgA.
- **Người dùng đang review lô Dinh dưỡng và Huyết học.** Chờ họ báo chỗ sửa.
- **Đề xuất chưa quyết:**
  - Thêm luật ô gộp nhiều cột vào `toolbox/templates/prompts/blocks.md`.
  - Thử DeepSeek-OCR 3B trên máy bàn (RX 6600) so với Qwen3.5-9B.
  - Các mục "Cần bổ sung" còn lại đều cần bịa nội dung sách (danh sách tham khảo, mục rỗng G1-B11 8.3, G2-B11 1.1, ô bảng trống G1-B04/G2-B08…), để nguyên trừ khi người dùng muốn bổ sung có trích nguồn.

## Chờ người dùng quyết

- **kb-y4 / hoctap (2026-11-24):** `kb-y4` có `main` và nhánh `claude/kb-giai-doan-1` cùng một commit (e344797), không có remote: chưa tạo remote, xóa nhánh thừa khi người dùng đồng ý. Worktree `C:/Users/Admin/orca/nhi-y4-hoctap` (nhánh `claude/hoc-tap-giai-doan-2`, 3 commit) giữ lại cho phiên sau; chưa push/merge. File spec, hai plan và `docs/superpowers/assets/` ở nhi-y4 vẫn chưa theo dõi (không commit hộ cùng nhóm file cũ). `toolbox/hoctap/out/` và `node_modules/` không vào git. Không còn tiến trình nền của phiên này.

- Repo công khai `nhi-y4`: 53 commit chưa push (tính cả commit bàn giao này là 54). Chỉ push khi được yêu cầu.
- `toolbox/data/ocr_dict.tsv` đang sửa dở từ trước, cùng các file chưa theo dõi (`debug.log`, `extra_data.py`, `ocr-qwen-test.png`, `on-tap/`, `toolbox/data/*.csv|json`): chưa rõ giữ hay bỏ.

## Giai đoạn 3 hoctap (2026-11-24, xong)

- Gói `research` của agent-kit: `node C:\Users\Admin\agent-kit\scripts\new-project.mjs <thư-mục> --research` (hoctap, kb, patterns, mục 10 PROJECT.md). Đã merge vào `main` của agent-kit (fc0f815, repo không có remote nên chưa push).
- Vault Obsidian của KB: `C:\Users\Admin\orca\kb-y4\obsidian\nhi` (đã mở được; làm mới bằng `kb_obsidian.py`).
- Còn chờ người dùng: duyệt 16 cạnh KB lấy trang theo `<<pN>>` (`kb-y4\review\edges-moi-2026-11-24.md`); HCTH.md dòng 102/125/132 chưa tách được trang; Excalidraw chưa kiểm giao diện tương tác; kb-y4 chưa có remote.
- Kế hoạch giai đoạn 3 `docs/superpowers/plans/2026-11-24-kb-y4-giai-doan-3.md` vẫn chưa theo dõi trong git.

## Việc dở sau phiên 2026-11-29

### Đã xong
- **Link Drive cho khối Tiêu hóa - Dinh dưỡng (G2-B01…B12):** PDF mẫu B14 ở OneDrive `NHI_Y4_SAP_XEP/Tiêu hoá có link Drive - mẫu B14/` (không đè bản cũ), 100% mã nguồn có link. Link mở tệp, không nhảy trang.
- **Hai tờ tiếp cận (đau bụng cấp 2 trang, nôn ói 3 trang):** PDF ở OneDrive `NHI_Y4_SAP_XEP/Cheatsheet/Tiếp cận *.pdf`. Nguồn `nhi-y4-hoctap/toolbox/hoctap/content/TC-*.md` (không vào git). Dựng lại: trong `nhi-y4-hoctap/toolbox/hoctap`, chạy `python build_cheatsheet.py content/TC-<tên>.md --style warm --out out` cho cả hai rồi `python content/tc_pdf.py`; kiểm `check_sources.py`, `check_fonts.py --allow Inter Oswald DancingScript PatrickHand Symbols`. Đã tự đối chiếu bằng ảnh trang gốc; chưa có model thứ hai kiểm.
- **Quy tắc đọc file:** người dùng yêu cầu "phân tích thì đọc đầy đủ"; đã thêm vào `~/.claude/CLAUDE.md`. Người dùng tự thêm `ALLOW_DIRS` vào `~/.agent-hooks/guard_read.py` (D:\Downloads-OneDrive, C:\Users\Admin\phan-tich), đã thử: ngoại lệ chạy, ngoài thư mục vẫn chặn.
- Bệnh án cá nhân của người dùng (trên Drive, không ghi ở đây): đã góp ý tiên lượng, điều trị, liều MMF; trợ lý không sửa tệp.

### Chờ người dùng quyết
- `toolbox/data/drive_links.csv` sửa chưa commit (thêm link Tiêu hóa và nguồn tiếp cận). Repo công khai: commit sẽ lộ mã kèm ID tệp Drive (tệp vẫn khóa quyền).
- Commit bàn giao này chưa push.
- Chưa làm: ghi chú viết tay trong CBL đau bụng/nôn; đau bụng mạn/tái diễn; kiểm chéo bằng Opus cho hai tờ tiếp cận; đối chiếu liều MMF với KDIGO 2025.
- Việc cũ còn mở: HCTH.md vế "giảm liều khi creatinin tăng >30%" đang nằm ở mục kháng corticoid trong khi nguồn đặt ở mục tái phát thường xuyên; Excalidraw chưa kiểm giao diện tương tác; agent-kit không có remote.

## Việc dở sau phiên 2026-12-02

### Đã xong
- **Cheatsheet Dinh dưỡng Nhi (10 bài: B2,3,4,5,6,7,8,10,11,12):** nguồn `nhi-y4-hoctap/toolbox/hoctap/content/DD-B*.md` (không vào git, nội dung từ `kho/lessons/G2-Bxx/body.md`, không mã nguồn). Dựng lại trong `nhi-y4-hoctap/toolbox/hoctap`: `python build_cheatsheet.py content/DD-Bxx.md --style warm --out out --pdf` (bắt buộc `--out out`, vì đường dẫn CSS tính theo thư mục xuất). Mỗi bài 2–3 trang; tổng `out/DD-tong-warm.pdf` 22 trang, có bookmark.
- **Nơi đã đặt:** OneDrive `NHI_Y4_SAP_XEP/Cheatsheet/Cheatsheet - Bài N <tên>.pdf` (10 tệp) + `Cheatsheet - Dinh dưỡng Nhi (tổng hợp).pdf`; Drive thư mục "Cheatsheet dinh dưỡng Nhi" (https://drive.google.com/drive/folders/1hdwkWB4Au_GgG33ryxBNSFv-lS1qacfo, riêng tư); artifact riêng tư: tổng https://claude.ai/artifact/8bxEcbFbsBboTxNdQMaGX4 (10 trang lẻ dựng bằng `scratchpad/cheat/pack.py`, scratchpad có thể mất).
- **Quy tắc người dùng chốt (2026-12-02):** cheatsheet phải theo form dự án (toolbox/hoctap, hộp 9 loại, kiểu warm, PDF), tách từng phần có tiêu đề riêng, không tự vẽ web, xem PDF trước khi báo; bài không có bệnh lý vẫn dùng form này; mặc định không mã nguồn. Đã ghi vào `toolbox/PLAYBOOK.md` §7 mục 6 (chưa commit) và memory `cheatsheet-form`.
- Bệnh án cá nhân của người dùng (trên Drive, không ghi chi tiết ở đây): đã góp ý và soạn các mục CLS, biện luận, chẩn đoán, điều trị, tiên lượng; trợ lý không sửa được tệp (docx của tài khoản khác), chỉ đưa văn bản/HTML để dán.

### Chờ người dùng quyết
- Đã commit và push (2026-12-02, người dùng đồng ý): PLAYBOOK.md, drive_links.csv, ocr_dict.tsv. Không chia sẻ thư mục Drive (người dùng nói không cần). Còn untracked: debug.log, extra_data.py, ocr-qwen-test.png, on-tap/, docs/superpowers/*, toolbox/data/{gaps,ink_cache,lesson_sources,manifest,pagemap_*,progress}.
- Chưa làm: cheatsheet Bài 1 và Bài 9 (người dùng nói 10 bài là đủ); bài trắc nghiệm B07 có đáp án Q1, Q5 mâu thuẫn bài giảng (đã tô vàng trong cheatsheet, cần kiểm lại với giảng viên).
- Việc cũ: viết 283 lời giải đề còn thiếu; xóa artifact pretest cũ của subagent (DtVP2kofbyj2XmQbDETGNW); cài đọc ảnh trên Mac mini; các mục ở phiên 2026-11-29.

## Việc dở sau phiên 2026-12-08

### Đã xong
- **Cheatsheet Tiêm chủng (6 trang):** `nhi-y4-hoctap/toolbox/hoctap/content/TIEM-CHUNG.md` → `out/TIEM-CHUNG-warm.pdf` (không vào git; chưa chép OneDrive/Drive). Cần soát: cột tháng bảng lịch tiêm (Imojev, MMR), nghĩa viết tắt; chưa chạy check_sources.
- **Dinh dưỡng:** bản tổng `out/DD-tong-warm.pdf` nay 29 trang (thêm mục lục, bảng viết tắt bằng `build_tong.py`, `viettat.py`, chưa commit ở worktree hoctap, nhánh claude/hoc-tap-giai-doan-2); bản mới chưa chép đè nơi đã đặt.
- **Poster tư vấn nuôi dưỡng (tiếng Việt, SVG):** `on-tap/tu-van-nuoi-duong/` (build.py, html, pdf, png).
- **Review 2 bệnh án trên Drive** (tiêu chảy cấp; tiêu chảy kéo dài 9 tháng): chỉ góp ý, không sửa file. Bản sau có báo cáo + tổng hợp với agy: `docs/reports/2026-12-08-review-benh-an-tieu-chay-keo-dai.md`.

### Chưa làm
- **Bài học Tiêm chủng:** người dùng chọn "Dựng lại bài học 27 trang" (2026-12-07), CHƯA làm. Cần hỏi "thiếu" ở đâu (Phần B chỉ 1,5 trang; mục lục mất câu 2, 4, 6, 7). Chạy lại cards/compose (G1-B04) là agy, người dùng tự chạy.
- Cheatsheet B05: thêm hộp nhân trắc từ "[Note] Đánh giá nhân trắc.pdf" (đã đề xuất, chưa được trả lời).

### Chờ người dùng quyết
- Chép PDF mới (Tiêm chủng, Dinh dưỡng tổng) lên OneDrive/Drive/artifact.
- Xóa worktree `nhi-y4-agy-benhan` (nhánh agy/review-benh-an, chỉ có file untracked trong on-tap/benh-an-tckd/).
- Xóa file `.agy-brief.md` cũ ở gốc worktree hoctap.

## Việc dở sau phiên 2026-12-08 (lần 2)

### Đã xong
- **Ngân hàng câu hỏi, 2 bộ x 200 câu tự luận** (tiêu hóa, dinh dưỡng, tiêm chủng, tâm vận): `on-tap/on-tap-tieu-hoa-200-cau{,-bo-2}.{md,pdf}` (không vào git). Bộ 1 có phần cơ chế sinh lý bệnh (đa phần ngoài nguồn). Đáp án CHƯA dò từng câu với sách; tâm vận lấy từ OCR thô.
- Artifact riêng tư: bộ 1 https://claude.ai/artifact/7NYrSgHzt4u9dL3m2nhRGG · bộ 2 https://claude.ai/artifact/DR3fXKuffoMx4nCQ4jgc66
- PDF dựng từ md bằng script tạm (mỗi hàng có thanh màu mỏng bên trái, màu theo phần; Edge headless). Script nằm ở scratchpad, không giữ.
- **Review bệnh án:** `docs/reports/2026-12-08-review-benh-an-tcc-viem-phoi.md`, `docs/reports/2026-12-08-review-benh-an-tieu-chay-keo-dai-lan-2.md` (chưa commit).

### Chờ người dùng
- Báo cáo VP–tiêu chảy cấp, mục F: chờ người dùng chạy agy, rồi mới tổng hợp. Lệnh:
  `cd C:\Users\Admin\orca\nhi-y4-agy-benhan` rồi `agy -p "Đọc on-tap/benh-an-vp-tcc/.agy-brief.md và làm đúng theo đó" --model gemini-4-neon-medium --mode accept-edits`
- **Chưa xóa** worktree `nhi-y4-agy-benhan` cho đến khi xong việc trên (thay cho dòng "Xóa worktree" ở mục trước).
- Ba việc ở mục trước (bài học Tiêm chủng, soát bảng lịch tiêm, hộp nhân trắc B05): người dùng nói "chưa cần làm" (2026-12-08).
- `main` có commit chưa push.
