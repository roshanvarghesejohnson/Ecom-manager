import fs from 'node:fs';
import path from 'node:path';
import { Validator } from 'jsonschema';
const validator = new Validator();
function resolveSchemaPath() {
    const candidates = [
        path.resolve(process.cwd(), 'schema', 'gst_schema.json'),
        path.resolve(process.cwd(), 'src', 'schema', 'gst_schema.json'),
        path.resolve(process.cwd(), 'dist', 'schema', 'gst_schema.json'),
    ];
    for (const candidate of candidates) {
        if (fs.existsSync(candidate)) {
            return candidate;
        }
    }
    throw new Error('GST schema file not found');
}
const schema = JSON.parse(fs.readFileSync(resolveSchemaPath(), 'utf-8'));
export function validateGstPayload(payload) {
    const result = validator.validate(payload, schema);
    if (!result.valid) {
        const messages = result.errors.map((err) => `${err.property}: ${err.message}`).join('; ');
        throw new Error(`GST payload validation failed: ${messages}`);
    }
}
//# sourceMappingURL=validation.js.map