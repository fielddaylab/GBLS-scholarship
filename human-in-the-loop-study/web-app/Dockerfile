# GBLS review tool — self-hosted on fddatateam.
#
# Replaces the Render deployment (David, 2026-12-12: "Host it in a docker on
# fddatateam, not render. I'm going to decomission render.").
#
# node:20-bookworm-slim, NOT a newer Node: better-sqlite3@11 calls V8 APIs
# removed in Node 23+ (Object::GetPrototype, Context::GetIsolate,
# PropertyCallbackInfo::This). Pinning the base image is what keeps this
# buildable; see the web-app README.
#
# Build context is the REPOSITORY ROOT, because the app reads the corpus and
# metrics from sibling directories:
#   docker build -f human-in-the-loop-study/web-app/Dockerfile -t gbls-review .

FROM node:20-bookworm-slim

# better-sqlite3 compiles from source when no prebuild matches. Install the
# toolchain, build, then remove it in the same layer so it is not shipped.
WORKDIR /app/human-in-the-loop-study/web-app
COPY human-in-the-loop-study/web-app/package*.json ./
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 make g++ ca-certificates \
 && npm ci --omit=dev --foreground-scripts \
 && apt-get purge -y python3 make g++ \
 && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/*

# Application code.
COPY human-in-the-loop-study/web-app/ ./

# The corpus the app serves, and the metrics it charts. Read-only at runtime.
WORKDIR /app
COPY living-lit-review/sources/coded/ ./living-lit-review/sources/coded/
COPY human-in-the-loop-study/data/calculated-metrics/ ./human-in-the-loop-study/data/calculated-metrics/
COPY human-in-the-loop-study/data/validation/ ./human-in-the-loop-study/data/validation/
COPY living-lit-review/output/exclusion-screen.csv ./living-lit-review/output/exclusion-screen.csv

WORKDIR /app/human-in-the-loop-study/web-app

ENV NODE_ENV=production \
    PORT=8787 \
    DATA_DIR=/data \
    CORPUS_DIR=/app/living-lit-review/sources/coded \
    METRICS_DIR=/app/human-in-the-loop-study/data/calculated-metrics

# users.db and submissions live on a mounted volume, never in the image: the
# whole point of self-hosting is that rater accounts and verdicts survive a
# rebuild.
VOLUME ["/data"]

EXPOSE 8787

# Fails the container, not just a log line, if the app stops serving.
#
# MUST exit explicitly on success. The first version only called process.exit
# on an error or a 5xx, so a HEALTHY response left the process waiting on an
# open socket until the 5s timeout — the container sat in `health: starting`
# forever with "Health check exceeded timeout" while /health was answering
# instantly. node itself cold-starts in 0.1s here; the hang was the missing
# exit. /health is in authRoutes, so it answers without a session.
HEALTHCHECK --interval=30s --timeout=5s --start-period=25s --retries=3 \
  CMD node -e "require('http').get('http://127.0.0.1:8787/health',r=>process.exit(r.statusCode===200?0:1)).on('error',()=>process.exit(1))"

CMD ["node", "server.mjs"]
