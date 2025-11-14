import type { NormalizationResult, Platform, PlatformProcessResult } from '../types.js';

import { processAmazon } from './processors/amazonProcessor.js';
import { calculateAggregates } from './processors/baseProcessor.js';
import { processFlipkart } from './processors/flipkartProcessor.js';
import { processMeesho } from './processors/meeshoProcessor.js';

type ProcessorFn = (files: Express.Multer.File[]) => Promise<PlatformProcessResult>;

export interface PlatformFileGroup {
  platform: Platform;
  files: Express.Multer.File[];
}

const processorRegistry: Record<Platform, ProcessorFn> = {
  amazon: processAmazon,
  flipkart: processFlipkart,
  meesho: processMeesho,
};

export async function runPlatformProcessors(
  groups: PlatformFileGroup[],
): Promise<PlatformProcessResult[]> {
  const results: PlatformProcessResult[] = [];
  for (const group of groups) {
    const processor = processorRegistry[group.platform];
    if (!processor) {
      throw new Error(`No processor registered for platform: ${group.platform}`);
    }
    const outcome = await processor(group.files);
    results.push(outcome);
  }
  return results;
}

function mergeArrays<T>(arrays: T[][]): T[] {
  return arrays.reduce<T[]>((acc, curr) => acc.concat(curr), []);
}

export function combinePlatformResults(
  results: PlatformProcessResult[],
): { normalization: NormalizationResult; rawRows: Record<string, unknown>[] } {
  if (results.length === 0) {
    return {
      normalization: {
        rows: [],
        sellerGstin: '',
        anomalies: [],
        aggregates: {
          totalInvoices: 0,
          totalTaxableValue: 0,
          totalTax: 0,
          totalInvoiceValue: 0,
          b2cs: [],
          supeco: [],
          docIssue: [],
        },
      },
      rawRows: [],
    };
  }

  const combinedRows = mergeArrays(results.map((result) => result.normalization.rows));
  const combinedRawRows = mergeArrays(results.map((result) => result.rawRows));
  const anomalies: string[] = mergeArrays(results.map((result) => result.normalization.anomalies));

  const sellerSet = new Set<string>(
    results.map((result) => result.normalization.sellerGstin).filter((value) => value),
  );

  let sellerGstin = '';
  if (sellerSet.size === 1) {
    sellerGstin = sellerSet.values().next().value ?? '';
  } else if (sellerSet.size > 1) {
    sellerGstin = sellerSet.values().next().value ?? '';
    anomalies.push(
      `Multiple seller GSTINs detected across platforms: ${Array.from(sellerSet).join(', ')}`,
    );
  }

  const aggregates = calculateAggregates(combinedRows);
  aggregates.b2cs.sort((a, b) => a.pos.localeCompare(b.pos) || a.rt - b.rt);
  aggregates.supeco.sort((a, b) => a.supgstin.localeCompare(b.supgstin));
  aggregates.docIssue.sort((a, b) => a.doc_typ.localeCompare(b.doc_typ));

  const normalization: NormalizationResult = {
    rows: combinedRows,
    sellerGstin,
    anomalies,
    aggregates,
  };

  return {
    normalization,
    rawRows: combinedRawRows,
  };
}

