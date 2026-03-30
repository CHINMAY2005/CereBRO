# ── Stage 1: Build Next.js frontend ──────────────────────────────────────────
FROM node:20-slim AS frontend-builder

WORKDIR /app/web-ui
COPY web-ui/package*.json ./
RUN npm ci
COPY web-ui/ ./
RUN npm run build


# ── Stage 2: Python backend + serve everything ──────────────────────────────
FROM python:3.10-slim

WORKDIR /app

# System deps (for pdfplumber, etc.)
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY eval/ ./eval/
COPY tests/ ./tests/
COPY .env .env

# Copy built frontend
COPY --from=frontend-builder /app/web-ui/.next ./web-ui/.next
COPY --from=frontend-builder /app/web-ui/node_modules ./web-ui/node_modules
COPY --from=frontend-builder /app/web-ui/package.json ./web-ui/package.json
COPY --from=frontend-builder /app/web-ui/public ./web-ui/public

# Create persistent directories
RUN mkdir -p chroma_db documents chat_sessions logs

# Expose ports
EXPOSE 8000 3000

# Start both backend and frontend
CMD ["sh", "-c", "cd /app && python -m uvicorn app.backend.main:app --host 0.0.0.0 --port 8000 & cd /app/web-ui && npx next start -p 3000 & wait"]
