# --- Étape de build : installe les dépendances dans un venv isolé ---
FROM python:3.12-slim AS build
WORKDIR /app
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# --- Image finale : légère, utilisateur non root ---
FROM python:3.12-slim AS api
RUN useradd --create-home --uid 1000 app
COPY --from=build /venv /venv
ENV PATH="/venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
WORKDIR /home/app
COPY --chown=app:app content ./content
COPY --chown=app:app eval ./eval
RUN mkdir -p data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
# Port publié sur 127.0.0.1 uniquement (seul Apache y accède) : l'en-tête X-Forwarded-For
# posé par Apache est fiable, quelle que soit l'IP du pont Docker.
CMD ["uvicorn", "academie.api.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*"]
