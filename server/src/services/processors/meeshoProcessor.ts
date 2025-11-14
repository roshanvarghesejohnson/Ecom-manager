import type { PlatformProcessResult } from '../../types.js';

import { processWithMapping } from './baseProcessor.js';

export async function processMeesho(
  files: Express.Multer.File[],
): Promise<PlatformProcessResult> {
  return processWithMapping('meesho', files);
}

