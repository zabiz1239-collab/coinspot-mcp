# Read-only CoinSpot MCP over Streamable HTTP. Dependencies come from uv.lock (pinned).
FROM ghcr.io/astral-sh/uv:0.9.5 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
RUN uv sync --frozen --no-dev && useradd --uid 10001 --no-create-home app
ENV PATH="/app/.venv/bin:$PATH" \
    COINSPOT_ALLOW_TRADING=false \
    COINSPOT_ALLOW_WITHDRAWALS=false \
    COINSPOT_MCP_HOST=0.0.0.0 \
    COINSPOT_MCP_PORT=8000
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys;sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz',timeout=4).status==200 else 1)"
CMD ["coinspot-mcp-http"]
