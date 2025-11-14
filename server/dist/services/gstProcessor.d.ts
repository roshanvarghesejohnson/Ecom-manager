import type { PlatformProcessResult, ProcessedPayload } from '../types.js';
import type { PlatformFileGroup } from './dataAggregator.js';
export interface GstProcessingOutcome extends ProcessedPayload {
    platformBreakdown: PlatformProcessResult[];
}
export declare function processGstPlatforms(groups: PlatformFileGroup[]): Promise<GstProcessingOutcome>;
//# sourceMappingURL=gstProcessor.d.ts.map