import type { Aggregates, NormalizationResult, Platform, UploadedRow } from '../types.js';
type RawRow = Record<string, unknown>;
export declare function calculateAggregates(rows: UploadedRow[]): Aggregates;
export declare function parseAndNormalize(files: Express.Multer.File[], platform: Platform): Promise<{
    normalization: NormalizationResult;
    rawRows: RawRow[];
}>;
export {};
//# sourceMappingURL=parserService.d.ts.map