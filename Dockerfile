FROM node:20-slim AS client-build
WORKDIR /app/client
COPY client/package*.json ./
RUN npm install
COPY client/ .
RUN npm run build

FROM node:20-slim AS server-build
WORKDIR /app/server
COPY server/package*.json ./
RUN npm install
COPY server/ .
RUN npm run build
RUN npm prune --omit=dev

FROM node:20-slim AS production
WORKDIR /app
ENV NODE_ENV=production
COPY --from=server-build /app/server /app/server
COPY --from=client-build /app/client/dist /app/client/dist
EXPOSE 4000
CMD ["node", "./server/dist/index.js"]

