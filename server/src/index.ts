import 'dotenv/config';
import fs from 'node:fs';
import path from 'node:path';

import cors from 'cors';
import express from 'express';

import gstRouter from './routes/gst.js';
import { httpLogger, logger } from './utils/logger.js';

const app = express();

app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(httpLogger);

app.get('/health', (_req, res) => {
  res.json({ status: 'ok' });
});

app.use('/api/gst', gstRouter);

const clientDistPath = path.resolve(process.cwd(), '..', 'client', 'dist');
if (fs.existsSync(clientDistPath)) {
  app.use(express.static(clientDistPath));
  app.get('*', (_req, res) => {
    res.sendFile(path.join(clientDistPath, 'index.html'));
  });
}

app.use((err: Error, _req: express.Request, res: express.Response, _next: express.NextFunction) => {
  logger.error({ err }, 'Unhandled error occurred');
  res.status(500).json({
    message: 'An unexpected error occurred',
    details: err.message,
  });
});

if (process.env.NODE_ENV !== 'test') {
  const port = Number(process.env.PORT) || 4000;
  app.listen(port, () => {
    logger.info({ port }, 'GSTFlow Automator server is running');
    logger.info({ schemaPath: path.resolve(process.cwd(), 'schema', 'gst_schema.json') }, 'Schema path');
  });
}

export default app;

