#!/usr/bin/env node
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const template = fileURLToPath(new URL('../docs/HANDOFF_TEMPLATE.md', import.meta.url));

const file = process.argv[2] ? resolve(process.argv[2]) : template;
let content;
let headings;
try {
  content = readFileSync(file, 'utf8');
  headings = [...readFileSync(template, 'utf8').matchAll(/^## ([^\r\n]+)\r?$/gm)]
    .map((match) => match[1]);
} catch (error) {
  if (error.code === 'ENOENT') {
    console.error(`Không tìm thấy file HANDOFF: ${file}`);
    process.exit(2);
  }
  console.error(`Không đọc được file HANDOFF ${file}: ${error.message}`);
  process.exit(2);
}
if (headings.length !== 8) {
  console.error(`Mẫu bàn giao phải có đúng 8 mục, tìm thấy ${headings.length}.`);
  process.exit(2);
}

const sectionMatches = [...content.matchAll(/^##\s+(.+?)\s*$/gmu)];
const missing = headings.filter((heading) => {
  const index = sectionMatches.findIndex((match) => match[1] === heading);
  if (index < 0) return true;
  const start = sectionMatches[index].index + sectionMatches[index][0].length;
  const end = sectionMatches[index + 1]?.index ?? content.length;
  const body = content.slice(start, end).replace(/<!--[\s\S]*?-->/gu, '').trim();
  return body.length === 0 || body === '(điền tay)';
});

const git = spawnSync('git', ['log', '-1', '--format=%s'], { cwd: dirname(file), encoding: 'utf8' });
const latestSubject = git.status === 0 ? git.stdout.trim() : '';
const hasWipCommit = /^wip:/iu.test(latestSubject);

if (missing.length || !hasWipCommit) {
  if (missing.length) {
    console.error('Mục thiếu nội dung:');
    for (const heading of missing) console.error(`- ${heading}`);
  }
  if (!hasWipCommit) console.error('Thiếu commit wip: gần nhất trong Git repo chứa file.');
  if (git.status !== 0) console.error('Không đọc được lịch sử Git trong thư mục chứa file.');
  process.exit(1);
}

console.log('HANDOFF hợp lệ: đủ 8 mục và commit wip: gần nhất.');
