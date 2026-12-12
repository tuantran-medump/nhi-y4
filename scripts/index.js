// Directory entry point for `node --test scripts`.
import('./handoff-check.test.mjs')
  .then(() => import('./handoff-new.test.mjs'))
  .then(() => import('./pick-commander.test.mjs'))
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
