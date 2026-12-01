FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir flask==3.1.0 && \
    useradd --create-home --shell /bin/bash ctf

COPY src/ /app/src/
RUN chown -R ctf:ctf /app

USER ctf

EXPOSE 8099

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8099/health', timeout=2)"

CMD ["python3", "/app/src/app.py"]
