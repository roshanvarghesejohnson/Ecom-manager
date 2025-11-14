import type { ProcessedPayload } from '../types.js';

const store = new Map<string, ProcessedPayload>();

export function saveProcessedPayload(payload: ProcessedPayload): void {
  store.set(payload.fileId, payload);
}

export function getProcessedPayload(fileId: string): ProcessedPayload | undefined {
  return store.get(fileId);
}

export function listProcessedPayloads(): ProcessedPayload[] {
  return Array.from(store.values());
}






