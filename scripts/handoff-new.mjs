#!/usr/bin/env node
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

function parseOptions(args) {
  const { values } = parseArgs({
    args,
    options: {
      from: { type: 'string' },
      to: { type: 'string' },
      reason: { type: 'string' },
      out: { type: 'string', default: 'HANDOFF.md' },
      force: { type: 'boolean', default: false },
    },
  });

  for (const name of ['from', 'to', 'reason']) {
    if (!values[name]?.trim()) throw new Error(`Thiếu tham số --${name}`);
  }

  return values;
}

function runGit(args) {
  return execFileSync('git', args, { encoding: 'utf8' }).trimEnd();
}

function readTemplateHeadings() {
  const localTemplate = resolve('docs', 'HANDOFF_TEMPLATE.md');
  const fallbackTemplate = fileURLToPath(new URL('../docs/HANDOFF_TEMPLATE.md', import.meta.url));
  const templatePath = existsSync(localTemplate) ? localTemplate : fallbackTemplate;
  const content = readFileSync(templatePath, 'utf8');
  const titleMatch = content.match(/^# [^\r\n]+/m);
  const title = titleMatch ? titleMatch[0] : '# Bàn giao';
  const headings = [...content.matchAll(/^## ([^\r\n]+)\r?$/gm)].map((match) => match[1]);
  if (headings.length !== 8) {
    throw new Error(`Mẫu bàn giao phải có đúng 8 mục, tìm thấy ${headings.length}.`);
  }
  return { title, headings };
}

function buildHandoff(options) {
  const { title, headings } = readTemplateHeadings();
  const branch = runGit(['branch', '--show-current']).trim() || '(detached HEAD)';
  const main = spawnSync('git', ['rev-parse', '--verify', '--quiet', 'refs/heads/main'], { encoding: 'utf8' });
  if (main.error) throw main.error;
  const head = spawnSync('git', ['rev-parse', '--verify', '--quiet', 'HEAD'], { encoding: 'utf8' });
  if (head.error) throw head.error;
  const unbornMain = branch === 'main' && main.status === 1 && head.status === 1;
  if (!unbornMain && main.status !== 0) throw new Error('Không đọc được nhánh main.');
  const mainCommit = unbornMain ? '(chưa có commit)' : `\`${main.stdout.trim()}\``;
  const commits = unbornMain ? '' : runGit(['log', 'main..HEAD', '--oneline']);
  const status = runGit(['status', '--short']);

  const section3 = commits
    ? commits.split(/\r?\n/).map((line) => `- ${line}`).join('\n')
    : '(chưa có commit mới so với main)';

  const section7 = [
    `- Nhánh hiện tại: \`${branch}\``,
    `- \`git rev-parse main\`: ${mainCommit}`,
    '- `git status --short`:',
    '```text',
    status || '(sạch)',
    '```',
  ].join('\n');

  const bodies = [
    `${options.from.trim()} → ${options.to.trim()}. Lý do: ${options.reason.trim()}.`,
    '(điền tay)',
    section3,
    '(điền tay)',
    '(điền tay)',
    '(điền tay)',
    section7,
    '(điền tay)',
  ];

  const blocks = headings.map((heading, index) => `## ${heading}\n\n${bodies[index]}`);
  return `${title}\n\n${blocks.join('\n\n')}\n`;
}

try {
  const options = parseOptions(process.argv.slice(2));
  const outPath = resolve(options.out);
  if (!options.force && existsSync(outPath)) {
    throw new Error(`File đã tồn tại: ${options.out} (dùng --force để ghi đè)`);
  }
  const content = buildHandoff(options);
  mkdirSync(dirname(outPath), { recursive: true });
  writeFileSync(outPath, content, { encoding: 'utf8', flag: options.force ? 'w' : 'wx' });
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
