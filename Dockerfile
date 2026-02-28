# Copilot Ontology Firewall - Production Container
# Python 3.11 slim image for minimal footprint

FROM python:3.11-slim

WORKDIR /app

# Install runtime deps for healthcheck
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY ontology/ ./ontology/
COPY firewall/ ./firewall/
COPY api/ ./api/

# Non-root user for security
RUN useradd --create-home --shell /bin/bash appuser
USER appuser

# Ontology path override via env
ENV ONTOLOGY_PATH=/app/ontology/enterprise_contracts.ttl
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
