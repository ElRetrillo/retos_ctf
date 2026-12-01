FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir flask==3.1.0

RUN useradd --create-home --uid 10001 ctf
WORKDIR /app
COPY --chown=ctf:ctf src/ .
USER ctf

EXPOSE 8097

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8097/').status==200 else 1)"

CMD ["python", "app.py"]
