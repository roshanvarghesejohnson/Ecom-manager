import pino from 'pino';
import pinoHttp from 'pino-http';
const isTest = process.env.NODE_ENV === 'test';
export const logger = pino({
    level: process.env.LOG_LEVEL || (isTest ? 'silent' : 'info'),
    transport: process.env.NODE_ENV === 'development'
        ? {
            target: 'pino-pretty',
            options: {
                colorize: true,
            },
        }
        : undefined,
});
export const httpLogger = pinoHttp({
    logger,
    customProps: () => ({
        application: 'gstflow-automator',
    }),
});
//# sourceMappingURL=logger.js.map