import type { PlatformProcessResult } from '../../types.js';

import { processWithMapping } from './baseProcessor.js';

export async function processFlipkart(
  files: Express.Multer.File[],
): Promise<PlatformProcessResult> {
  return processWithMapping('flipkart', files);
}

