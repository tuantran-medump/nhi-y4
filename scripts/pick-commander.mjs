import { parseArgs } from 'node:util';

const { values } = parseArgs({
  options: {
    quota: { type: 'string', default: '{}' },
    'user-pick': { type: 'string' },
  },
});
const userPick = values['user-pick'];
const quota = userPick === undefined ? JSON.parse(values.quota) : {};
const agents = ['codex', 'antigravity', 'claude'];

let commander = userPick;
if (!commander && agents.every((agent) => Number.isFinite(quota?.[agent]) && quota[agent] >= 0)) {
  let highestQuota = -Infinity;
  for (const agent of agents) {
    const remaining = quota[agent];
    if (remaining > highestQuota) {
      commander = agent;
      highestQuota = remaining;
    }
  }
}

if (agents.includes(commander)) {
  console.log(commander);
} else {
  console.error('cần người dùng chỉ định hoặc báo đủ quota của ba agent');
  process.exitCode = 2;
}
