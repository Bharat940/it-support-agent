# Stage 1: Build the React frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Final Runtime Image
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    # Tell Playwright exactly where browsers live — avoids re-download checks
    PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers \
    # Skip downloading browsers during `pip install playwright`
    PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 \
    # Run Playwright in headless mode (required for Docker/Render)
    HEADLESS=true

WORKDIR /app

COPY requirements.txt .

# Single RUN layer: install only what's needed, then aggressively clean
RUN pip install --no-cache-dir -r requirements.txt \
    # Install only Chromium (no Firefox/WebKit) to a fixed path
    && PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers playwright install --with-deps chromium \
    # Remove Playwright's bundled ffmpeg (not needed for scraping/automation)
    && find /opt/pw-browsers -name 'ffmpeg*' -delete \
    # Remove debug symbols and test data from Chromium
    && find /opt/pw-browsers -name '*.map' -delete \
    && find /opt/pw-browsers -name 'headless_shell' -delete 2>/dev/null || true \
    # Purge build-only apt packages
    && apt-get purge -y --auto-remove \
        libdrm-dev \
    && apt-get clean \
    && rm -rf \
        /var/lib/apt/lists/* \
        /tmp/* \
        /root/.cache \
        # Remove pip cache (redundant with --no-cache-dir but belt+suspenders)
        /root/.local \
    && find /usr/local/lib/python3.12 -name '*.pyc' -delete \
    && find /usr/local/lib/python3.12 -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

# Copy built frontend assets
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Copy application code LAST (most frequently changed = cache busts last)
COPY backend ./backend
COPY agent ./agent
COPY .env.example .env

EXPOSE 8000

# Use exec form, not shell form — avoids a wrapper /bin/sh process
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]