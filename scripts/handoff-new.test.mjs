import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import {
  copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

const cli = new URL('./handoff-new.mjs', import.meta.url);
const template = new URL('../docs/HANDOFF_TEMPLATE.md', import.meta.url);
const required = { from: 'Codex', to: 'Antigravity', reason: 'Hết quota giả lập' };
const validArgs = Object.entries(required).flatMap(([key, value]) => [`--${key}`, value]);

function fixture(t) {
  const cwd = mkdtempSync(join(tmpdir(), 'handoff-new-'));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  const git = (...args) => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim();
  git('init', '-q', '-b', 'main');
  git('config', 'user.name', 'Handoff Test');
  git('config', 'user.email', 'handoff@example.invalid');
  git('config', 'commit.gpgsign', 'false');
  mkdirSync(join(cwd, 'docs'));
  mkdirSync(join(cwd, 'scripts'));
  const templatePath = join(cwd, 'docs', 'HANDOFF_TEMPLATE.md');
  const cliPath = join(cwd, 'scripts', 'handoff-new.mjs');
  copyFileSync(template, templatePath);
  copyFileSync(cli, cliPath);
  git('add', '.');
  git('commit', '-qm', 'base commit');
  git('checkout', '-qb', 'codex/test-handoff');
  git('commit', '--allow-empty', '-qm', 'wip: first change');
  git('commit', '--allow-empty', '-qm', 'wip: second change');

  function run(args = validArgs) {
    const result = spawnSync(process.execPath, [cliPath, ...args], { cwd, encoding: 'utf8' });
    if (result.error) throw result.error;
    return result;
  }

  return { cwd, git, run, templatePath, output: join(cwd, 'HANDOFF.md') };
}

function sections(content) {
  const matches = [...content.matchAll(/^## ([^\r\n]+)\r?$/gm)];
  return matches.map((match, index) => ({
    heading: match[1],
    body: content.slice(match.index + match[0].length, matches[index + 1]?.index)
      .replace(/<!--[^]*?-->/g, '').trim(),
  }));
}

function generate(repo, args, output = repo.output) {
  const result = repo.run(args);
  assert.equal(result.status, 0, result.stderr);
  assert.ok(existsSync(output), 'CLI phải tạo file bàn giao');
  return readFileSync(output, 'utf8');
}

test('tạo HANDOFF.md mặc định trong thư mục hiện tại và điền mục 1', (t) => {
  const repo = fixture(t);
  const [first] = sections(generate(repo));
  for (const value of Object.values(required)) assert.ok(first.body.includes(value), value);
});

test('--out chọn tên file có dấu cách và chỉ tạo file được yêu cầu', (t) => {
  const repo = fixture(t);
  const name = 'bàn giao riêng.md';
  generate(repo, [...validArgs, '--out', name], join(repo.cwd, name));
  assert.equal(existsSync(repo.output), false);
});

test('đọc đủ 8 tiêu đề theo đúng thứ tự từ mẫu đã sửa', (t) => {
  const repo = fixture(t);
  const changed = readFileSync(repo.templatePath, 'utf8').replace(/^## 4\. .+$/m, '## 4. Kế hoạch phiên sau');
  writeFileSync(repo.templatePath, changed);
  const expected = sections(changed).map(({ heading }) => heading);
  assert.equal(expected.length, 8);
  assert.deepEqual(sections(generate(repo)).map(({ heading }) => heading), expected);
});

test('mục 3 chứa git log main..HEAD theo thứ tự mới nhất trước', (t) => {
  const repo = fixture(t);
  const expected = repo.git('log', 'main..HEAD', '--oneline').split(/\r?\n/);
  const body = sections(generate(repo))[2].body;
  assert.ok(body.includes(expected[0]), expected[0]);
  assert.ok(body.indexOf(expected[1]) > body.indexOf(expected[0]), expected[1]);
  assert.doesNotMatch(body, /base commit/);
});

test('mục 7 ghi nhánh, SHA của main và trạng thái Git', (t) => {
  const repo = fixture(t);
  writeFileSync(join(repo.cwd, 'note.txt'), 'chưa theo dõi');
  const branch = repo.git('branch', '--show-current');
  const main = repo.git('rev-parse', 'main');
  const status = repo.git('status', '--short');
  const body = sections(generate(repo))[6].body;
  for (const value of [branch, main, status]) assert.ok(body.includes(value), value);
});

test('tạo khung trong repo mới khi main chưa có commit', (t) => {
  const cwd = mkdtempSync(join(tmpdir(), 'handoff-new-unborn-'));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  execFileSync('git', ['init', '-q', '-b', 'main'], { cwd });
  const cliPath = join(cwd, 'handoff-new.mjs');
  copyFileSync(cli, cliPath);
  mkdirSync(join(cwd, 'docs'));
  copyFileSync(template, join(cwd, 'docs', 'HANDOFF_TEMPLATE.md'));
  const result = spawnSync(process.execPath, [cliPath, ...validArgs], { cwd, encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  assert.match(sections(readFileSync(join(cwd, 'HANDOFF.md'), 'utf8'))[6].body, /chưa có commit/u);
});

test('mục 2, 4, 5, 6 và 8 chứa chỗ điền tay', (t) => {
  const repo = fixture(t);
  const parsed = sections(generate(repo));
  for (const number of [2, 4, 5, 6, 8]) {
    assert.equal(parsed[number - 1].body, '(điền tay)', `mục ${number}`);
  }
});

for (const missing of Object.keys(required)) {
  test(`thiếu --${missing} thì thoát 1, báo tên cờ và không tạo file`, (t) => {
    const repo = fixture(t);
    const args = Object.entries(required)
      .filter(([key]) => key !== missing)
      .flatMap(([key, value]) => [`--${key}`, value]);
    const result = repo.run(args);
    assert.equal(result.status, 1, result.stderr);
    assert.match(result.stderr + result.stdout, new RegExp(`--${missing}\\b`));
    assert.equal(existsSync(repo.output), false);
  });
}

test('giữ nguyên file có sẵn khi thiếu --force', (t) => {
  const repo = fixture(t);
  writeFileSync(repo.output, 'nội dung cũ\n');
  const result = repo.run();
  assert.notEqual(result.status, 0);
  assert.equal(readFileSync(repo.output, 'utf8'), 'nội dung cũ\n');
});

test('--force ghi đè file đã có ở đường dẫn --out', (t) => {
  const repo = fixture(t);
  const name = 'bàn giao riêng.md';
  const output = join(repo.cwd, name);
  writeFileSync(output, 'nội dung cũ\n');
  const content = generate(repo, [...validArgs, '--out', name, '--force'], output);
  assert.doesNotMatch(content, /nội dung cũ/);
  assert.equal(sections(content).length, 8);
});
