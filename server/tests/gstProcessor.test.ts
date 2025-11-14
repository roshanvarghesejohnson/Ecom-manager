import fs from 'node:fs';
import path from 'node:path';

import type { Express } from 'express';

import { processGstPlatforms } from '../src/services/gstProcessor';
import type { PlatformFileGroup } from '../src/services/dataAggregator';

function readFixture(relativePath: string): Buffer {
  return fs.readFileSync(path.resolve(__dirname, 'fixtures', relativePath));
}

function createMockFile(filename: string, buffer: Buffer, mimetype = 'text/csv'): Express.Multer.File {
  return {
    fieldname: 'files',
    originalname: filename,
    encoding: '7bit',
    mimetype,
    size: buffer.byteLength,
    stream: undefined as never,
    destination: '',
    filename,
    path: '',
    buffer,
  };
}

describe('processGstPlatforms', () => {
  it('produces GSTR1 JSON matching the reference structure', async () => {
    const csvBuffer = readFixture('amazon_oct.csv');
    const jsonFixture = JSON.parse(readFixture('gstr1_amazon_oct.json').toString('utf-8'));

    const groups: PlatformFileGroup[] = [
      {
        platform: 'amazon',
        files: [createMockFile('AMAZON_OCT.csv', csvBuffer)],
      },
    ];

    const result = await processGstPlatforms(groups);

    expect(result.gstPayload).toEqual(jsonFixture);
    expect(result.platforms).toEqual(['amazon']);
    expect(result.normalization.rows).toHaveLength(2);
    expect(result.normalization.aggregates.totalInvoices).toBe(2);
  });
});

