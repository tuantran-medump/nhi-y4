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

| Việc | Ai làm |
|---|---|
| Hỏi người dùng, chốt quyết định, spec ngắn, chia việc, review, merge (khi được đồng ý) | Claude (điều phối, ~10% token) |
| Code, test, build, sửa nhỏ, script, QA, plan chi tiết từng bước | Codex (~60%) |
| Bản vẽ giao diện, nội dung dài, art, việc sinh hàng loạt | Antigravity / agy (~30%) |

- Claude được tự chạy `codex exec` cho dự án này, **tối đa 2 luồng cùng lúc**, mỗi luồng một worktree + nhánh riêng, không trùng file.
- Thứ tự giao việc: mặc định Codex qua `codex exec`; dùng Orca worker (`orchestration`/`orca-cli`) khi người dùng muốn xem hoặc trả lời giữa chừng, hoặc việc dài có điểm cần quyết. Chưa dùng `harness run`.
- `agy` chỉ do người dùng tự chạy (từ 2026-11-30): agent soạn brief và lệnh, chờ người dùng báo xong rồi kiểm. Riêng Antigravity được gọi model Google làm subagent (2026-12-09).
- Gặp hết quota, lỗi 402/403/429, mã thoát 3 hoặc thiếu RAM thì dừng hết và báo người dùng; không tự làm thay khi chưa được đồng ý.

| Tình huống hết quota | Ai đề xuất làm tiếp | Chỉ làm gì trước khi người dùng đồng ý |
|---|---|---|
| Claude hết | Codex hoặc agy nêu lựa chọn để người dùng quyết | Chỉ ghi tiến độ, soạn brief/lệnh; không tự nhận việc thay Claude |
| Codex hết | Claude nêu lựa chọn để người dùng quyết | Chỉ ghi tiến độ, soạn brief/lệnh; không tự tiếp tục phần Codex |
| agy hết | Claude nêu lựa chọn để người dùng quyết | Chỉ ghi tiến độ, soạn brief/lệnh; không tự tiếp tục phần agy |
| Claude và Codex cùng hết | agy nêu lựa chọn; nếu agy cũng hết, người dùng quyết | Chỉ ghi tiến độ, soạn brief/lệnh; không tự nhận việc của agent khác |
- Cách gọi Codex: brief để trong file và truyền qua stdin, vd `codex.cmd exec -C <worktree> -s workspace-write -o <báo-cáo.md> < brief.md`. Không truyền brief nhiều dòng qua tham số, vì `codex.cmd` (cmd.exe) cắt ở dòng đầu. Chạy nền thì luôn có stdin (không có sẽ treo ở "Reading additional input from stdin"). Ngay sau khi chạy, kiểm log thấy đủ brief (vd có mục "Kiểm").
- Sandbox Codex trên Windows khóa mọi thư mục tên `.git` (kể cả khi cấp `--add-dir <repo>/.git`), nên mặc định không commit được (`index.lock`). Để Codex tự commit trên nhánh việc, thêm 4 cờ (lab thử 2026-12-11, codex-cli 0.170.0): `--add-dir <repo>/.git/worktrees/<tên-worktree> --add-dir <repo>/.git/objects --add-dir <repo>/.git/refs --add-dir <repo>/.git/logs`. Cảnh báo `packed-refs.lock` không chặn commit. Cái giá: Codex ghi được `refs` chung, nên **trước khi giao ghi lại `git rev-parse main`, nghiệm thu kiểm `main` không đổi**. Sandbox đọc được file ngoài worktree nhưng không mở được trình duyệt headless; nếu Codex vẫn không commit được thì Claude chạy `scripts/after-codex.cmd <worktree> "<lệnh kiểm>" ["<thông điệp commit>"]` để chạy kiểm, in diff và commit trên nhánh việc. Bỏ phần Codex ghi vào file tiến độ chỉ để báo "không commit được".
- Việc nhỏ (≤ 3 lượt gọi công cụ) thì tự làm, không giao.
- Mỗi việc một worktree + nhánh: `codex/<việc>`, `agy/<việc>`, `claude/<việc>`. Hai agent không sửa cùng file cùng lúc. Bị chê hoặc hết quota thì làm lại từ nhánh chính, không vá chồng.
- Brief theo `docs/briefs/_TEMPLATE.md`: mục tiêu, bối cảnh đã xác minh, file được sửa, file không được sửa, lệnh kiểm, báo cáo cần có. Brief chỉ dẫn đường dẫn, không dán nội dung dài.
- Nghiệm thu sau Codex: `main` không đổi so với lúc giao; chỉ tin `git diff --stat`, kết quả lệnh kiểm chạy lại và 1–2 ảnh; không tin lời báo cáo. Đọc từng file chỉ khi có lỗi.

## 4. Pipeline mặc định

1. **Hỏi và chốt** (Claude): mục tiêu, phạm vi, điều người dùng đã quyết, ghi vào `PROGRESS.md` kèm ngày.
2. **Thiết kế** (nếu có giao diện, agy vẽ, Claude chấm): người dùng duyệt trước khi code.
3. **Spec** (Claude): `docs/specs/YYYY-MM-DD-<việc>.md` theo mẫu: quyết định + ca kiểm dạng "Khi … thì … phải …", tối đa khoảng 1 trang / 10 ca. Còn "Câu hỏi mở" chưa trả lời thì chưa sang bước 4.
4. **Plan** (Codex viết từ spec, Claude duyệt mục lục và ca kiểm): `docs/plans/YYYY-MM-DD-<việc>.md`.
5. **Làm** (Codex/agy trong worktree), mỗi đợt commit trên nhánh việc.
6. **Nghiệm thu** (Claude): diff, lệnh kiểm, ảnh QA; **khớp spec**: điền cột "Chứng minh" cho từng ca kiểm (test, lệnh hoặc ảnh); ca nào chưa có chứng minh thì việc chưa xong. Sửa nhỏ hoặc giao lại tối đa một lần.
7. **Merge, deploy** khi người dùng đồng ý; cập nhật `PROGRESS.md` (mã commit, mã deploy).

Việc nhỏ hoặc sửa lỗi được đi tắt (bỏ 2–4) nhưng vẫn phải qua 6 và 7.

**Dự án sống lâu** (bật bằng một dòng trong nhật ký mục 7): spec của tính năng được giữ và cập nhật. Sửa hành vi của tính năng đã có spec thì sửa spec (quyết định, ca kiểm) trong cùng nhánh; nghiệm thu thấy code đổi hành vi mà spec không đổi thì chưa xong. Không làm "spec là nguồn, không sửa code".

## 5. Bàn giao

- Cuối phiên, khi người dùng nói "bàn giao", khi sắp hết quota hoặc phải dừng giữa chừng: dùng skill `session-handoff` của agent đó.
- Agent làm việc được giao trên nhánh riêng: ghi `HANDOFF.md` ở gốc worktree, commit `wip:` trên nhánh đó; không sửa `PROGRESS.md` (Claude cập nhật). Làm xong hẳn thì xóa `HANDOFF.md` khỏi nhánh trước khi báo xong.
- Agent điều phối hoặc làm trực tiếp với người dùng: ghi vào `PROGRESS.md`.
- Không đọc lại transcript phiên cũ để tìm tiến độ. Điều gì chưa ghi vào file thì coi như mất.

## 6. Tiết kiệm token

- Grep trước, đọc đúng đoạn cần; không đọc cả file > 300 dòng, không đọc lại file đã đọc.
- Kết quả lệnh dài: lọc lấy dòng cần (số test, lỗi). Ảnh: thu nhỏ ≤ 1000px, mỗi màn 1–2 ảnh.
- Tối đa 1–2 commit `docs` mỗi phiên, chỉ để chốt quyết định hoặc bàn giao; gộp ghi tiến độ vào commit việc khi được.
- Phiên Claude khoảng 40 lượt gọi hoặc ~150k ngữ cảnh thì bàn giao, mở phiên mới. Một phiên một việc.

## 7. Tùy biến quy trình

Quy trình ở mục 3–6 là mặc định; agent được đề xuất đổi khi dự án cần. Mục 2 không được tùy biến.

- **Tự đổi được, chỉ cần ghi lại:** đi tắt pipeline cho việc nhỏ; đổi thứ tự bước trong một việc; thêm lệnh kiểm, script, mẫu brief, bước QA; chia nhỏ việc khác cách mặc định. Ghi một dòng vào "Nhật ký quy trình" bên dưới (ngày, ai, đổi gì, vì sao).
- **Phải hỏi người dùng trước:** đổi phân vai hoặc tỉ lệ token; bỏ hẳn một bước pipeline (thiết kế, spec, nghiệm thu); tăng số luồng song song; đổi nơi ghi tiến độ; thêm agent hoặc công cụ mới. Ghi đề xuất vào `PROGRESS.md` mục "Chờ quyết" (đổi gì, vì sao, cái giá), chờ đồng ý rồi mới sửa trang này.
- Khi đổi: sửa đúng mục liên quan của trang này (không để hai quy tắc mâu thuẫn), rồi ghi nhật ký. Codex/agy đề xuất qua báo cáo hoặc `HANDOFF.md`; Claude là người sửa trang này.
- Quy tắc tốt, dùng được cho mọi dự án: đề xuất người dùng đưa ngược về agent-kit (`C:\Users\Admin\agent-kit`).

- Nâng cấp dự án tạo từ bản kit cũ: `node C:\Users\Admin\agent-kit\scripts\diff-project.mjs <dự án>` liệt kê mục lệch; Claude chép phần cần, ghi nhật ký.

### Nhật ký quy trình

- 2026-12-11: tạo từ agent-kit v1.0.0 (kit: 0d7f360).
- 2026-12-11 · Claude: chuyển từ starter kit cũ (`HANDOFF.md` → `PROGRESS.md`); giữ `toolbox/PLAYBOOK.md` làm quy định nội dung (script và prompt trỏ tới nó). Không dùng `--research` vì mã đã có ở `toolbox/hoctap`, KB ở repo `kb-y4`; quy tắc gói research chép tay vào mục 8.
- 2026-12-11 · người dùng: Claude tự giao Codex (`codex exec`) theo mục 3 (≤2 luồng, worktree + nhánh riêng).

- 2026-12-11 · người dùng: cho phép model local; tách phần riêng của Nhi trong toolbox ra hồ sơ bộ tài liệu để dùng cho Nội; chạy lại quy trình trên Nhi từ file gốc chưa sắp xếp để thử.
- 2026-12-11 · người dùng: model local = Mac mini (mục 8).

## 8. Quy tắc riêng Nhi Y4

- **agy:** agent không chạy `agy` hay `toolbox/scripts/agy_run.py`; Claude soạn lệnh, người dùng tự chạy từng lệnh, báo xong rồi Claude áp và kiểm (mã thoát 3 thì dừng, không làm thay). agy chỉ sửa tệp (`--mode accept-edits`), không chạy được lệnh shell.
- **Nội dung:** không thêm kiến thức ngoài nguồn, mâu thuẫn nguồn và trích dẫn theo `toolbox/PLAYBOOK.md` mục 2. Mọi ý có mã nguồn cuối ý (`[G1:p203]`, `[S85:p3]`), không có thì `[?]`, không bịa mã hay trang. Máy khớp từ khóa (`match_sources.py`) chỉ là gợi ý; gắn nguồn bằng model đọc hiểu theo mục, rồi model mạnh hơn (Opus) kiểm lại.
- **KB (`kb-y4`):** quan hệ không có trong nguồn thì không tạo, ghi `gaps.csv`; mọi danh sách cạnh gửi duyệt phải kèm link bấm được (`kb_review.py`); trang lấy theo dấu `<<pN>>` ghi trong `ghi_chu` và duyệt riêng.
- **Cheatsheet (người dùng chốt 2026-12-02):** bắt buộc đúng mẫu `toolbox/hoctap` (`CONTRACT.md`, hộp `{hop: ...}`, `{rong}`, kiểu `warm`, PDF), mỗi phần một hộp có tiêu đề riêng, mặc định không ghi mã nguồn; không tự thiết kế trang web mới; mở PDF xem trước khi báo. Chi tiết: `toolbox/PLAYBOOK.md` mục 7.6.
- **Kiểm trước khi báo xong sản phẩm học tập:** test `toolbox/hoctap`, `check_roundtrip.py` (nếu có bản gốc), `check_fonts.py <pdf> --allow ...`, `check_sources.py`, lưu đồ thì `check_diagram.py`. Bài học: chạy checklist `toolbox/docs/checklist.md`, `check_lesson.py` trả về rỗng.
- **Git:** nội dung giáo trình (`toolbox/hoctap/content/`, `out/`, `toolbox/kho/`) không vào git vì repo công khai. Không ghi chi tiết bệnh án hay dữ liệu cá nhân của người dùng vào repo. ID tệp Drive trong `toolbox/data/drive_links.csv` sẽ lộ khi commit: hỏi trước.
- **Công cụ:** không dùng skill `pdf-extract` và subagent `pdf-vision-reader` (dùng công cụ trong `toolbox`). Codex bị sandbox chặn chạy exe (Typst, `mmdc`, Edge, markmap): Claude tự chạy bước dựng; test do Codex viết luôn chạy lại thật. Không dùng harness (worker không thấy `toolbox/kho/` bị gitignore). Model local được dùng từ 2026-12-11; "local" nghĩa là gate Mac mini (người dùng chốt 2026-12-11), model trên máy Windows chỉ khi người dùng nói "local win" (gate có người dùng công khai nên xem `/gate/state` trước, `personal:false` thì 1 việc mỗi lúc). Gửi tài liệu ra dịch vụ ngoài vẫn phải hỏi.
