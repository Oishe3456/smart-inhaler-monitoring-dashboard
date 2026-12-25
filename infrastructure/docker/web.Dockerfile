# Build context: repository root (see docker-compose.yml)
FROM node:22.22.2-alpine AS build

WORKDIR /srv
ENV NEXT_TELEMETRY_DISABLED=1

COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY apps/web ./
# Compiled into the browser bundle, so it must be known at build time
ARG NEXT_PUBLIC_API_BASE_URL
RUN npm run build

FROM node:22.22.2-alpine

WORKDIR /srv
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0 PORT=3000

COPY --from=build --chown=node:node /srv/.next/standalone ./
COPY --from=build --chown=node:node /srv/.next/static ./.next/static

USER node
EXPOSE 3000
CMD ["node", "server.js"]
