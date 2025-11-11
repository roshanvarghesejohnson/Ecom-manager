import type { GstPayload, NormalizationResult, Platform, ProcessedPayload } from '../types.js';
export declare function buildGstPayload(platform: Platform, normalization: NormalizationResult): GstPayload;
export declare function buildProcessedPayload(platform: Platform, normalization: NormalizationResult, rawInputs: Record<string, unknown>[]): ProcessedPayload;
//# sourceMappingURL=gstMapper.d.ts.map