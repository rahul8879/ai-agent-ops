FROM python:3.11-slim AS builder

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

FROM python:3.11-slim

# Create user first
RUN useradd -m -u 1000 appuser

# Copy Python packages to user's local directory
COPY --from=builder --chown=appuser:appuser /root/.local /home/appuser/.local

WORKDIR /app

# Copy application files
COPY --chown=appuser:appuser . .

# Update PATH to use user's local bin
ENV PATH=/home/appuser/.local/bin:$PATH \
    PYTHONPATH=/app

# Switch to non-root user
USER appuser

EXPOSE 8000

# Run uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]