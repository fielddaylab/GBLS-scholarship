# GBLS Literature Reviewer
# Unified application for corpus exploration, summary review, and article classification

FROM node:20-alpine

WORKDIR /app

# Copy entire project
COPY . .

# Install dependencies for unified reviewer
RUN cd human-in-the-loop-study/web-app && npm ci --only=production

# Create the persistent data root (database + submissions live here).
RUN mkdir -p /mnt/persistent

# Ensure public data directory exists (for PDFs)
RUN mkdir -p /app/human-in-the-loop-study/web-app/public/data/articles

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD node -e "require('http').get('http://localhost:8787/health', (r) => {if (r.statusCode !== 200) throw new Error(r.statusCode)})"

# Environment variables
ENV NODE_ENV=production \
    PORT=8787 \
    DATA_DIR=/mnt/persistent \
    CORPUS_DIR=../../living-lit-review/sources/coded \
    METRICS_DIR=../data/calculated-metrics \
    DEBUG_MODE=true

# Expose port
EXPOSE 8787

# Run server from the web app
WORKDIR /app/human-in-the-loop-study/web-app
CMD ["node", "server.mjs"]
