FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir flask==3.1.0

RUN useradd --create-home --uid 10001 ctf
WORKDIR /app
COPY --chown=ctf:ctf src/ .

RUN gcc -O0 -fno-stack-protector -no-pie -o /app/vuln /app/vuln.c \
    && chown ctf:ctf /app/vuln && chmod 755 /app/vuln

USER ctf

EXPOSE 8095

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8095/').status==200 else 1)"

CMD ["python", "app.py"]
