const store = new Map();
export function saveProcessedPayload(payload) {
    store.set(payload.fileId, payload);
}
export function getProcessedPayload(fileId) {
    return store.get(fileId);
}
export function listProcessedPayloads() {
    return Array.from(store.values());
}
//# sourceMappingURL=resultStore.js.map