import type { GstPayload, NormalizationResult, PlatformProcessResult, ProcessedPayload } from '../types.js';
export declare function buildGstPayload(platformResults: PlatformProcessResult[], normalization: NormalizationResult): GstPayload;
export declare function buildProcessedPayload(platformResults: PlatformProcessResult[], normalization: NormalizationResult, rawInputs: Record<string, unknown>[]): ProcessedPayload;
//# sourceMappingURL=gstMapper.d.ts.map