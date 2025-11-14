import { combinePlatformResults, runPlatformProcessors } from './dataAggregator.js';
import { buildProcessedPayload } from './gstMapper.js';
export async function processGstPlatforms(groups) {
    const platformResults = await runPlatformProcessors(groups);
    const { normalization, rawRows } = combinePlatformResults(platformResults);
    const processed = buildProcessedPayload(platformResults, normalization, rawRows);
    return {
        ...processed,
        platformBreakdown: platformResults,
    };
}
//# sourceMappingURL=gstProcessor.js.map