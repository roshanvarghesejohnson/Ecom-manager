import type { NormalizationResult, Platform, PlatformProcessResult } from '../types.js';
export interface PlatformFileGroup {
    platform: Platform;
    files: Express.Multer.File[];
}
export declare function runPlatformProcessors(groups: PlatformFileGroup[]): Promise<PlatformProcessResult[]>;
export declare function combinePlatformResults(results: PlatformProcessResult[]): {
    normalization: NormalizationResult;
    rawRows: Record<string, unknown>[];
};
//# sourceMappingURL=dataAggregator.d.ts.map