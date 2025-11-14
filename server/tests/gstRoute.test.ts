import request from 'supertest';

import app from '../src/index';

const csvContent = `Invoice Number,Invoice Date,Transaction Type,Order ID,Quantity,Item Description,HSN,SKU,Total Item Value,CGST Amount,SGST Amount,IGST Amount,UTGST Amount,Compensatory Cess,Total Tax Amount,Ship-To State,Bill-From State,Shipping Amount,Promo Discounts,Credit Note Number,Credit Note Date,Seller GSTIN
INV-1001,2025-07-01,Invoice,ORD-1,1,Sample Item,1234,SKU-1,1000,90,90,0,0,0,180,Karnataka,Karnataka,50,10,,,27ABCDE1234F1Z5
`;

describe('GST routes', () => {
  it('processes uploaded CSV and returns GST payload', async () => {
    const response = await request(app)
      .post('/api/gst/process')
      .field('platform', 'amazon')
      .attach('files', Buffer.from(csvContent, 'utf-8'), 'sample.csv');

    expect(response.status).toBe(200);
    expect(response.body.output).toBeDefined();
    expect(response.body.output.b2cs).toBeInstanceOf(Array);
    expect(response.body.sellerGstin).toBe('27ABCDE1234F1Z5');
    expect(response.body.previewRows).toHaveLength(1);
    expect(response.body.platforms).toEqual(['amazon']);
  });
});

