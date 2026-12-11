FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY examples/data /seed
RUN pip install --no-cache-dir ".[mqtt]"
ENV WIZARD4ALL_DATA=/data WIZARD4ALL_PORT=8099 WIZARD4ALL_SEED=/seed
VOLUME /data
EXPOSE 8099
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8099/healthz')" || exit 1
CMD ["wizard4all", "serve"]
