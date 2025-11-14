import { copy } from 'fs-extra';
import path from 'node:path';
import url from 'node:url';

const rootDir = path.dirname(url.fileURLToPath(import.meta.url));
const serverDir = path.resolve(rootDir, '..');

async function run() {
  const tasks = [
    {
      source: path.join(serverDir, 'src', 'config'),
      target: path.join(serverDir, 'dist', 'config'),
    },
    {
      source: path.join(serverDir, 'src', 'column_mappings'),
      target: path.join(serverDir, 'dist', 'column_mappings'),
    },
    {
      source: path.join(serverDir, 'schema'),
      target: path.join(serverDir, 'dist', 'schema'),
    },
  ];

  for (const task of tasks) {
    await copy(task.source, task.target, { overwrite: true });
  }
}

run().catch((error) => {
  console.error('Failed to copy build assets', error);
  process.exitCode = 1;
});






