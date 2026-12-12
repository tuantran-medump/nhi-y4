import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const script = fileURLToPath(new URL('./pick-commander.mjs', import.meta.url));

function run(...args) {
  const result = spawnSync(process.execPath, [script, ...args], { encoding: 'utf8' });
  if (result.error) throw result.error;
  return result;
}

const selections = [
  ['chọn theo người dùng dù quota thấp hơn', { claude: 0.05, codex: 0.6 }, 'claude', 'claude'],
  ['chọn theo người dùng khi chưa có quota', {}, 'antigravity', 'antigravity'],
  ['chọn quota cao nhất', { claude: 0.05, codex: 0.6, antigravity: 0.4 }, undefined, 'codex'],
  ['ưu tiên Codex khi cả ba hòa', { claude: 0.5, antigravity: 0.5, codex: 0.5 }, undefined, 'codex'],
  ['ưu tiên Antigravity khi hòa với Claude', { claude: 0.5, antigravity: 0.5, codex: 0 }, undefined, 'antigravity'],
  ['chấp nhận quota bằng 0', { claude: 1, antigravity: 0, codex: 0 }, undefined, 'claude'],
];

for (const [name, quota, userPick, expected] of selections) {
  test(name, () => {
    const args = ['--quota', JSON.stringify(quota)];
    if (userPick) args.push('--user-pick', userPick);
    const result = run(...args);
    assert.equal(result.status, 0, result.stderr);
    assert.equal(result.stdout.trim(), expected);
  });
}

for (const quota of [{}, { claude: 1 }]) {
  test(`hỏi người dùng khi thiếu quota: ${JSON.stringify(quota)}`, () => {
    const result = run('--quota', JSON.stringify(quota));
    assert.equal(result.status, 2);
    assert.match(result.stderr, /cần người dùng chỉ định/u);
  });
}
