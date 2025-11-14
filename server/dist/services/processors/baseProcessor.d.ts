import type { Aggregates, Platform, PlatformProcessResult, UploadedRow } from '../../types.js';
export declare function calculateAggregates(rows: UploadedRow[]): Aggregates;
export declare function processWithMapping(platform: Platform, files: Express.Multer.File[]): Promise<PlatformProcessResult>;
//# sourceMappingURL=baseProcessor.d.ts.map