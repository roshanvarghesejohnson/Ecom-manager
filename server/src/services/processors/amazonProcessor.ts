import type { PlatformProcessResult } from '../../types.js';

import { processWithMapping } from './baseProcessor.js';

export async function processAmazon(files: Express.Multer.File[]): Promise<PlatformProcessResult> {
  return processWithMapping('amazon', files);
}

