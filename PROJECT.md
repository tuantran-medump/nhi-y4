# Nhi Y4: sổ tay dự án

Mọi agent (Claude, Codex, Antigravity) đọc trang này đầu mỗi phiên, rồi đọc `PROGRESS.md` mục "Việc đang dở". Trang này chỉ ghi quy tắc và đặc điểm lâu dài; tiến độ nằm ở `PROGRESS.md`. Tạo từ agent-kit ngày 2026-12-11.

## 1. Dự án là gì

- Mục tiêu: gom tài liệu Nhi Y4 (slide, CBL, note, giáo trình) thành bài học PDF chuẩn có mã nguồn, cùng cheatsheet, lưu đồ, ngân hàng câu hỏi để ôn thi. Quy định nội dung, danh mục bài, quy trình A/B/C và bảng script: `toolbox/PLAYBOOK.md` (đọc mục 1, 2, 7 đầu phiên; các mục khác khi tới bước đó).
- Người dùng cuối: chính người dùng (sinh viên Y4), đọc PDF trên máy và điện thoại; sản phẩm đặt ở OneDrive `NHI_Y4_SAP_XEP/` và Drive.
- Công nghệ: Python (script `toolbox/scripts`, `toolbox/lib`), Tesseract/VLM local cho OCR, Edge headless dựng PDF; sản phẩm học tập ở `toolbox/hoctap/` (Markdown → HTML → PDF, Node cho `mmdc`/`markmap`). KB ở repo riêng `C:\Users\Admin\orca\kb-y4`. Repo `nhi-y4` **công khai**.
- Lệnh kiểm chuẩn: `typecheck`: không có · `test`: `python -m unittest discover -s toolbox/tests` và `python -m unittest discover -s tests` (trong `toolbox/hoctap`) · `build`: theo bước (`b7_render.py`, `build_cheatsheet.py ... --pdf`), kiểm bằng `check_lesson.py`, `check_fonts.py`, `check_sources.py`.

## 2. Quy tắc cứng (không agent nào được tự đổi)

- **Không push, merge vào nhánh chính, deploy, xóa dữ liệu khi người dùng chưa đồng ý.** Hỏi lại mỗi lần; đồng ý lần trước không áp cho lần sau.
- Không đọc hoặc ghi secret vào code, commit, log, URL. Email và dữ liệu cá nhân của người dùng là riêng tư.
- Không dùng cờ bỏ qua quyền (`--yolo`, `--dangerously-*`, `danger-full-access`…).
- Windows: gọi `npm.cmd`, `npx.cmd`; không chạy `.ps1`, không `Set-ExecutionPolicy`.
- Không giao agy/Codex việc về xác thực, thanh toán, xóa dữ liệu, deploy, secret, trừ khi người dùng giao rõ trong lần đó (và vẫn không đụng secret).
- Báo kết quả thật: test hỏng thì nói hỏng, kèm số; bước bỏ qua thì nói bỏ qua.

## 3. Vai trò và giao việc

Mỗi việc có ba vai. Việc nhỏ có thể gộp vai. Việc rủi ro cao (xác thực, dữ liệu, deploy, spec mới) phải có kiểm độc lập.

| Vai | Trách nhiệm |
|---|---|
| Chỉ huy | Chốt mục tiêu và quyết định, viết spec khi cần, chia việc, nghiệm thu, cập nhật `PROGRESS.md`, xin người dùng đồng ý trước khi merge. |
| Người làm | Thực hiện trong worktree và nhánh `<agent>/<việc>`; commit và bàn giao khi dừng. |
| Người kiểm | Chạy lại lệnh kiểm và điền cột "Chứng minh". Tách khỏi Người làm, trừ việc nhỏ. Việc rủi ro cao cần agent thứ ba hoặc script độc lập. |

- Ba agent có quyền ngang nhau đọc `PROJECT.md`, `PROGRESS.md`, `HANDOFF.md`, làm/commit trên nhánh việc và ghi bàn giao. Chỉ Chỉ huy hiện tại sửa `PROGRESS.md` và đề nghị merge; không agent nào push, merge hoặc deploy khi chưa có đồng ý.
- Người dùng chỉ định Chỉ huy hoặc đặt trần quota thì theo đó. Nếu không chỉ định, agent còn quota nhiều nhất làm Chỉ huy. Nếu thiếu quota để so sánh, hỏi người dùng. Ghi Chỉ huy và ghi chú quota ở đầu `PROGRESS.md`. Chọn Người làm theo công cụ cần dùng, quota còn và độ lớn ngữ cảnh.
- Kênh giao việc:

| Từ → tới | Claude | Codex | Antigravity |
|---|---|---|---|
| Claude | — | `codex exec` (tối đa 2 luồng; mỗi luồng worktree/nhánh riêng) | `agy -p` / `agy_run.py` (tối đa 2 phiên agy cùng lúc trên cả máy, trần 3). |
| Codex | Orca `agent launch --agent claude` hoặc `claude -p` (sau khi T0 thử đạt) | — | `agy -p` (tối đa 2 phiên agy cùng lúc trên cả máy, trần 3). |
| Antigravity | `claude -p` | `codex exec` | — |

Mọi kênh chưa xác nhận thì dừng và báo người dùng. Không đoán cờ hay dùng cờ bỏ qua quyền. Người dùng có thể mở phiên agent khác bằng lệnh dán sẵn. **Agent được tự gọi `agy` từ 2026-12-16** (tối đa 2 phiên agy cùng lúc trên cả máy, trần 3, chỉ tính phiên đang chạy việc (kể cả phiên người dùng mở hay agent khác gọi); phiên tương tác để mở mà ngồi không thì không tính; gặp 402/403/429/quota/mã 3 thì dừng mọi lệnh agy và báo). Người dùng vẫn có thể tự chạy lệnh agent soạn. Trong Antigravity, chính agy được gọi model Google làm subagent.

**Biến thể Nhi Y4**

- Claude đã được người dùng cho phép tự chạy `codex exec`, tối đa hai luồng, mỗi luồng một worktree và nhánh riêng, không trùng file. Khi Claude giao Codex, mặc định dùng CLI. Dùng Orca worker (`orchestration`/`orca-cli`) khi người dùng muốn xem hoặc trả lời giữa chừng, hoặc việc dài có điểm cần quyết. Không dùng harness theo mục 8. Các kênh CLI khác trong bảng cần xác nhận trước khi dùng tại Nhi Y4.
- Khi giao qua `agy`, theo giới hạn `--mode accept-edits` ở mục 8. Nếu agy thoát mã 3 thì dừng job, báo và chờ người dùng quyết.

- Giao bước dựng hoặc chụp QA cho agent chạy được công cụ cần thiết (Typst, `mmdc`, Edge, markmap). Có thể giao đọc ảnh hoặc tài liệu dài, soạn nội dung dài cho Antigravity qua người dùng khi còn quota Google.
- Khi hết quota, lỗi 402/403/429, mã thoát 3 hoặc thiếu RAM, dừng phần việc liên quan, bàn giao và báo; không tự nhận thay vai người khác.

Khi chạy `codex exec`, dùng brief qua stdin, tối đa hai luồng cùng lúc; không để hai agent sửa cùng file. Với Orca worker hoặc harness, theo đúng brief và giới hạn trong mục này.

| Tình huống hết quota | Ai đề xuất làm tiếp | Chỉ làm gì trước khi người dùng đồng ý |
|---|---|---|
| Người làm hoặc Người kiểm hết | Chỉ huy đề xuất người thay | Ghi bàn giao, soạn brief và lệnh |
| Chỉ huy hết | Agent còn quota đề xuất để người dùng chọn Chỉ huy mới | Ghi thông tin bàn giao, soạn brief và lệnh |
| Cả ba hết | Người dùng quyết khi nào làm tiếp | Lưu trạng thái nếu còn thời gian |
- Cách gọi Codex: brief để trong file và truyền qua stdin, vd `codex.cmd exec -C <worktree> -s workspace-write -o <báo-cáo.md> < brief.md`. Không truyền brief nhiều dòng qua tham số, vì `codex.cmd` (cmd.exe) cắt ở dòng đầu. Chạy nền thì luôn có stdin (không có sẽ treo ở "Reading additional input from stdin"). Ngay sau khi chạy, kiểm log thấy đủ brief (vd có mục "Kiểm").
- Để Codex commit trong worktree liên kết trên Windows, cấp bốn đường dẫn (lab thử với codex-cli 0.170.0): `--add-dir <repo>/.git/worktrees/<tên-worktree> --add-dir <repo>/.git/objects --add-dir <repo>/.git/refs --add-dir <repo>/.git/logs`. Nếu sandbox vẫn chặn Git, Chỉ huy hoặc người dùng có quyền có thể chạy `scripts/after-codex.cmd <worktree> "<lệnh kiểm>" ["<thông điệp commit>"]` để kiểm và commit trên nhánh việc.
- Việc nhỏ (≤ 3 lượt gọi công cụ) thì tự làm, không giao.
- Mỗi việc một worktree + nhánh: `codex/<việc>`, `agy/<việc>`, `claude/<việc>`. Hai agent không sửa cùng file cùng lúc. Bị chê hoặc hết quota thì làm lại từ nhánh chính, không vá chồng.
- Brief theo `docs/briefs/_TEMPLATE.md`: mục tiêu, bối cảnh đã xác minh, file được sửa, file không được sửa, lệnh kiểm, báo cáo cần có. Brief chỉ dẫn đường dẫn, không dán nội dung dài.
- Ghi `git rev-parse main` trước khi giao. Khi nghiệm thu, đối chiếu `main`, xem diff, chạy lại lệnh kiểm và đối chiếu ảnh QA nếu có.
- **Biến thể Nhi Y4:** khi nghiệm thu sau Codex, đối chiếu `git diff --stat`, lệnh kiểm chạy lại và 1–2 ảnh khi có QA. Đọc từng file khi có lỗi. Cảnh báo `packed-refs.lock` từng xuất hiện mà commit vẫn thành công. Bốn đường dẫn cấp cho Codex cho phép ghi refs chung, vì vậy việc kiểm `main` trước và sau khi giao là bắt buộc. Theo mục 8 để chọn người chạy dựng hoặc QA khi sandbox chặn headless.

## 4. Pipeline mặc định

1. **Hỏi và chốt**. Chỉ huy chốt mục tiêu và phạm vi với người dùng, ghi quyết định kèm ngày vào `PROGRESS.md`.
2. **Thiết kế** (nếu có giao diện). Người làm dựng bản vẽ, Người kiểm rà soát, người dùng duyệt trước khi code.
3. **Spec**. Chỉ huy dùng mẫu `docs/specs/YYYY-MM-DD-<việc>.md`, ghi quyết định và ca kiểm dạng "Khi … thì … phải …", tối đa khoảng 1 trang / 10 ca. Trả lời hết "Câu hỏi mở" trước bước 4.
4. **Plan**. Người làm viết `docs/plans/YYYY-MM-DD-<việc>.md` từ spec. Chỉ huy duyệt mục lục và ca kiểm.
5. **Làm**. Người làm thực hiện trong worktree, mỗi đợt commit trên nhánh việc.
6. **Nghiệm thu**. Người kiểm xem diff, chạy lệnh kiểm, xem ảnh QA và điền từng ô "Chứng minh" (test, lệnh hoặc ảnh). Chỉ huy nghiệm thu khi đủ bằng chứng. Sửa nhỏ hoặc giao lại tối đa một lần.
7. **Merge, deploy** khi người dùng đồng ý; cập nhật `PROGRESS.md` (mã commit, mã deploy).

Việc nhỏ hoặc sửa lỗi được đi tắt (bỏ 2–4) nhưng vẫn phải qua 6 và 7.

**Dự án sống lâu** (bật bằng một dòng trong nhật ký mục 7): spec của tính năng được giữ và cập nhật. Sửa hành vi của tính năng đã có spec thì sửa spec (quyết định, ca kiểm) trong cùng nhánh; nghiệm thu thấy code đổi hành vi mà spec không đổi thì chưa xong. Không làm "spec là nguồn, không sửa code".

## 5. Bàn giao

- Khi người dùng yêu cầu, sắp hết quota hoặc phải dừng giữa chừng, mọi agent dùng cùng mẫu `docs/HANDOFF_TEMPLATE.md`. Việc trên nhánh riêng ghi `HANDOFF.md` ở gốc worktree; Chỉ huy ghi cùng 8 mục vào phần "Việc đang dở" trong `PROGRESS.md`.
- Bàn giao phải có 8 mục: (1) người giao → người nhận và lý do; (2) mục tiêu và quyết định người dùng đã chốt; (3) việc đã xong kèm mã commit; (4) việc kế theo thứ tự; (5) file được/không được sửa; (6) lệnh kiểm và kết quả gần nhất; (7) `git rev-parse main` lúc giao và trạng thái worktree; (8) việc người dùng cần làm, gồm lệnh dán nếu có.
- Tạo khung bằng `node scripts/handoff-new.mjs --from <agent> --to <agent> --reason "<lý do>"`. Điền mục còn trống rồi commit `wip:` trên nhánh việc trước khi dừng. Chạy `node scripts/handoff-check.mjs HANDOFF.md` để kiểm đủ mục và commit `wip:` gần nhất. Làm xong hẳn thì xóa `HANDOFF.md` trước khi báo xong.
- Người nhận đọc `HANDOFF.md` trước, kiểm `git status`/`git log` so với mục 7, chạy lại lệnh kiểm mục 6 rồi mới sửa; ghi "đã nhận" (agent, thời điểm) vào `PROGRESS.md` nếu là Chỉ huy mới, hoặc cuối `HANDOFF.md`. Chỉ huy mới cập nhật dòng đầu `PROGRESS.md`.
- Nếu Chỉ huy hết quota đột ngột, agent khác chỉ ghi thông tin bàn giao đến khi người dùng chỉ định Chỉ huy mới. Không đọc transcript cũ để tìm tiến độ.
- Skill `session-handoff` có nguồn chuẩn trong agent-kit; hướng dẫn agent riêng trỏ về quy tắc này và mục 5.

## 6. Tiết kiệm token

- Grep trước, đọc đúng đoạn cần; không đọc cả file > 300 dòng, không đọc lại file đã đọc.
- Kết quả lệnh dài: lọc lấy dòng cần (số test, lỗi). Ảnh: thu nhỏ ≤ 1000px, mỗi màn 1–2 ảnh.
- Tối đa 1–2 commit `docs` mỗi phiên, chỉ để chốt quyết định hoặc bàn giao; gộp ghi tiến độ vào commit việc khi được.
- Phiên agent khoảng 60 lượt gọi công cụ hoặc ~200k token ngữ cảnh thì bàn giao, mở phiên mới (người dùng chốt 2026-12-16; không thấy số thì tự ước lượng, ngả về bàn giao sớm). Một phiên một việc.

## 7. Tùy biến quy trình

Quy trình ở mục 3–6 là mặc định; agent được đề xuất đổi khi dự án cần. Mục 2 không được tùy biến.

- **Tự đổi được, chỉ cần ghi lại:** đi tắt pipeline cho việc nhỏ; đổi thứ tự bước trong một việc; thêm lệnh kiểm, script, mẫu brief, bước QA; chia nhỏ việc khác cách mặc định. Ghi một dòng vào "Nhật ký quy trình" bên dưới (ngày, ai, đổi gì, vì sao).
- **Phải hỏi người dùng trước:** đổi quy tắc phân vai, bỏ hẳn một bước pipeline (thiết kế, spec, nghiệm thu), tăng số luồng song song, đổi nơi ghi tiến độ, thêm agent hoặc công cụ mới. Ghi đề xuất vào `PROGRESS.md` mục "Chờ quyết" (đổi gì, vì sao, cái giá), chờ đồng ý rồi mới sửa trang này.
- Chỉ huy cập nhật mục liên quan và ghi nhật ký. Người làm và Người kiểm gửi đề xuất qua báo cáo hoặc `HANDOFF.md`.
- Quy tắc tốt, dùng được cho mọi dự án: đề xuất người dùng đưa ngược về agent-kit (`C:\Users\Admin\agent-kit`).

- Nâng cấp dự án tạo từ bản kit cũ: `node C:\Users\Admin\agent-kit\scripts\diff-project.mjs <dự án>` liệt kê mục lệch. Chỉ huy chép phần cần và ghi nhật ký.

### Nhật ký quy trình

- 2026-12-11: tạo từ agent-kit v1.0.0 (kit: 0d7f360).
- 2026-12-11 · Claude: chuyển từ starter kit cũ (`HANDOFF.md` → `PROGRESS.md`); giữ `toolbox/PLAYBOOK.md` làm quy định nội dung (script và prompt trỏ tới nó). Không dùng `--research` vì mã đã có ở `toolbox/hoctap`, KB ở repo `kb-y4`; quy tắc gói research chép tay vào mục 8.
- 2026-12-11 · người dùng: Claude tự giao Codex (`codex exec`) theo mục 3 (≤2 luồng, worktree + nhánh riêng).

- 2026-12-11 · người dùng: cho phép model local; tách phần riêng của Nhi trong toolbox ra hồ sơ bộ tài liệu để dùng cho Nội; chạy lại quy trình trên Nhi từ file gốc chưa sắp xếp để thử.
- 2026-12-11 · người dùng: model local = Mac mini (mục 8).
- 2026-12-15 · người dùng: mọi sản phẩm học tập phải có bảng viết tắt ở đầu (mục 8).
- 2026-12-12 · Codex: nâng lên agent-kit v1.3.0 (kit: 98e55cf); áp dụng vai trò linh hoạt và mẫu bàn giao 8 mục. Giữ biến thể Nhi Y4 ở mục 3 và quy tắc riêng ở mục 8.
- 2026-12-16 · người dùng: agent được tự gọi `agy`/`agy_run.py` (Google cập nhật điều khoản), tối đa 2 phiên agy cùng lúc, trần 3 (mục 3, 8; nguồn chuẩn `~/.claude/CLAUDE.md`).
- 2026-12-16 · người dùng: ngưỡng bàn giao phiên đổi từ 40 lượt / ~150k thành 60 lượt / ~200k token (mục 6), khớp quy tắc chung.

## 8. Quy tắc riêng Nhi Y4

- **agy:** từ 2026-12-16 agent được tự chạy `agy` và `toolbox/scripts/agy_run.py` (tối đa 2 phiên agy cùng lúc trên cả máy, trần 3; `agy_run.py` có khóa nên mỗi lúc một lệnh), rồi áp và kiểm; mã thoát 3 thì dừng mọi lệnh agy, báo, không làm thay. Đầu vào gửi agy vẫn che dữ liệu bệnh nhân. agy chỉ sửa tệp (`--mode accept-edits`), không chạy được lệnh shell.
- **Nội dung:** không thêm kiến thức ngoài nguồn, mâu thuẫn nguồn và trích dẫn theo `toolbox/PLAYBOOK.md` mục 2. Mọi ý có mã nguồn cuối ý (`[G1:p203]`, `[S85:p3]`), không có thì `[?]`, không bịa mã hay trang. Máy khớp từ khóa (`match_sources.py`) chỉ là gợi ý; gắn nguồn bằng model đọc hiểu theo mục, rồi model mạnh hơn (Opus) kiểm lại.
- **KB (`kb-y4`):** quan hệ không có trong nguồn thì không tạo, ghi `gaps.csv`; mọi danh sách cạnh gửi duyệt phải kèm link bấm được (`kb_review.py`); trang lấy theo dấu `<<pN>>` ghi trong `ghi_chu` và duyệt riêng.
- **Cheatsheet (người dùng chốt 2026-12-02):** bắt buộc đúng mẫu `toolbox/hoctap` (`CONTRACT.md`, hộp `{hop: ...}`, `{rong}`, kiểu `warm`, PDF), mỗi phần một hộp có tiêu đề riêng, mặc định không ghi mã nguồn; không tự thiết kế trang web mới; mở PDF xem trước khi báo. Chi tiết: `toolbox/PLAYBOOK.md` mục 7.6.
- **Bảng viết tắt (người dùng chốt 2026-12-15):** mọi sản phẩm học tập (bài học, cheatsheet, hướng dẫn kỹ thuật, ngân hàng câu hỏi, đề) có bảng viết tắt ở đầu, liệt kê mọi chữ viết tắt dùng trong bài (kể cả đơn vị, ký hiệu như ‰, µg). Cheatsheet: hộp `## Viết tắt` + `{hop: khai-niem}` + `{rong}` ngay sau dòng chú thích màu.
- **Kiểm trước khi báo xong sản phẩm học tập:** test `toolbox/hoctap`, `check_roundtrip.py` (nếu có bản gốc), `check_fonts.py <pdf> --allow ...`, `check_sources.py`, lưu đồ thì `check_diagram.py`. Bài học: chạy checklist `toolbox/docs/checklist.md`, `check_lesson.py` trả về rỗng.
- **Git:** nội dung giáo trình (`toolbox/hoctap/content/`, `out/`, `toolbox/kho/`) không vào git vì repo công khai. Không ghi chi tiết bệnh án hay dữ liệu cá nhân của người dùng vào repo. ID tệp Drive trong `toolbox/data/drive_links.csv` sẽ lộ khi commit: hỏi trước.
- **Công cụ:** không dùng skill `pdf-extract` và subagent `pdf-vision-reader` (dùng công cụ trong `toolbox`). Codex bị sandbox chặn chạy exe (Typst, `mmdc`, Edge, markmap): Claude tự chạy bước dựng; test do Codex viết luôn chạy lại thật. Không dùng harness (worker không thấy `toolbox/kho/` bị gitignore). Model local được dùng từ 2026-12-11; "local" nghĩa là gate Mac mini (người dùng chốt 2026-12-11), model trên máy Windows chỉ khi người dùng nói "local win" (gate có người dùng công khai nên xem `/gate/state` trước, `personal:false` thì 1 việc mỗi lúc). Gửi tài liệu ra dịch vụ ngoài vẫn phải hỏi.
