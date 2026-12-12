import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const checker = fileURLToPath(new URL('./handoff-check.mjs', import.meta.url));
const headings = [
  '1. Người giao → người nhận và lý do',
  '2. Mục tiêu và điều người dùng đã chốt',
  '3. Đã xong',
  '4. Việc kế tiếp',
  '5. File được sửa / không được sửa',
  '6. Lệnh kiểm và kết quả lần cuối',
  '7. Trạng thái Git lúc giao',
  '8. Người dùng cần làm gì',
];

function setupRepo() {
  const dir = mkdtempSync(join(tmpdir(), 'handoff-check-'));
  execFileSync('git', ['init', '-q'], { cwd: dir });
  execFileSync('git', ['config', 'user.email', 'test@example.invalid'], { cwd: dir });
  execFileSync('git', ['config', 'user.name', 'Test'], { cwd: dir });
  writeFileSync(join(dir, 'seed.txt'), 'seed\n');
  execFileSync('git', ['add', 'seed.txt'], { cwd: dir });
  execFileSync('git', ['-c', 'commit.gpgsign=false', 'commit', '-qm', 'wip: handoff fixture'], { cwd: dir });
  return dir;
}

function run(file) {
  return spawnSync(process.execPath, [checker, file], { encoding: 'utf8' });
}

test('đủ mục và commit wip gần nhất thì mã thoát 0', (t) => {
  const dir = setupRepo();
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const file = join(dir, 'HANDOFF.md');
  writeFileSync(file, headings.map((heading) => `## ${heading}\nNội dung đã ghi.`).join('\n\n'));
  const result = run(file);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /đủ 8 mục/u);
});

test('thiếu mục thì mã thoát 1 và nêu tên mục', (t) => {
  const dir = setupRepo();
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const file = join(dir, 'HANDOFF.md');
  writeFileSync(file, headings.slice(0, 7).map((heading) => `## ${heading}\nNội dung.`).join('\n\n'));
  const result = run(file);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /8\. Người dùng cần làm gì/u);
});

test('file không tồn tại thì mã thoát khác 0 và báo rõ', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'handoff-check-missing-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const result = run(join(dir, 'HANDOFF.md'));
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /Không tìm thấy file HANDOFF/u);
});

test('chỗ điền tay chưa phải nội dung bàn giao', (t) => {
  const dir = setupRepo();
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const file = join(dir, 'HANDOFF.md');
  writeFileSync(file, headings.map((heading) => `## ${heading}\n(điền tay)`).join('\n\n'));
  const result = run(file);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Mục thiếu nội dung/u);
});
