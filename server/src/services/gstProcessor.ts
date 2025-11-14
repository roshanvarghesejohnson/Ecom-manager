import type { PlatformProcessResult, ProcessedPayload } from '../types.js';

import type { PlatformFileGroup } from './dataAggregator.js';
import { combinePlatformResults, runPlatformProcessors } from './dataAggregator.js';
import { buildProcessedPayload } from './gstMapper.js';

export interface GstProcessingOutcome extends ProcessedPayload {
  platformBreakdown: PlatformProcessResult[];
}

export async function processGstPlatforms(
  groups: PlatformFileGroup[],
): Promise<GstProcessingOutcome> {
  const platformResults = await runPlatformProcessors(groups);
  const { normalization, rawRows } = combinePlatformResults(platformResults);
  const processed = buildProcessedPayload(platformResults, normalization, rawRows);
  return {
    ...processed,
    platformBreakdown: platformResults,
  };
}

