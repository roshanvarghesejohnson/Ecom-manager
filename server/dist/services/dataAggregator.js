import { processAmazon } from './processors/amazonProcessor.js';
import { calculateAggregates } from './processors/baseProcessor.js';
import { processFlipkart } from './processors/flipkartProcessor.js';
import { processMeesho } from './processors/meeshoProcessor.js';
const processorRegistry = {
    amazon: processAmazon,
    flipkart: processFlipkart,
    meesho: processMeesho,
};
export async function runPlatformProcessors(groups) {
    const results = [];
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
function mergeArrays(arrays) {
    return arrays.reduce((acc, curr) => acc.concat(curr), []);
}
export function combinePlatformResults(results) {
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
    const anomalies = mergeArrays(results.map((result) => result.normalization.anomalies));
    const sellerSet = new Set(results.map((result) => result.normalization.sellerGstin).filter((value) => value));
    let sellerGstin = '';
    if (sellerSet.size === 1) {
        sellerGstin = sellerSet.values().next().value ?? '';
    }
    else if (sellerSet.size > 1) {
        sellerGstin = sellerSet.values().next().value ?? '';
        anomalies.push(`Multiple seller GSTINs detected across platforms: ${Array.from(sellerSet).join(', ')}`);
    }
    const aggregates = calculateAggregates(combinedRows);
    aggregates.b2cs.sort((a, b) => a.pos.localeCompare(b.pos) || a.rt - b.rt);
    aggregates.supeco.sort((a, b) => a.supgstin.localeCompare(b.supgstin));
    aggregates.docIssue.sort((a, b) => a.doc_typ.localeCompare(b.doc_typ));
    const normalization = {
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
//# sourceMappingURL=dataAggregator.js.map