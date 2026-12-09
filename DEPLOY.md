# Read-only deployment (zabiz fork)

Pinned upstream: ellermanj/coinspot-mcp @ b77e5ba090bcee8a19c88855b26e8d7cbd69190f (v0.1.1, MIT).
Dependencies pinned by uv.lock (mcp 2.2.0). Image runs `coinspot-mcp-http`.

## Safety
- Trading and withdrawal tools are only registered upstream when COINSPOT_ALLOW_TRADING /
  COINSPOT_ALLOW_WITHDRAWALS are true (server.py `apply_tool_exposure_policy`), and each
  privileged function re-checks the flag at call time.
- This fork adds `http.py`, which refuses to start if either flag is true or if any
  trading/withdrawal tool is registered. compose.yaml forces both flags to "false".
- Use a CoinSpot READ-ONLY API key. The key lives only in the server `.env` (never Git).
- Container binds 127.0.0.1 only, runs as non-root, read-only filesystem, all caps dropped.
- Public access only via Cloudflare Tunnel + Cloudflare Access (Managed OAuth, owner email only).

## Run on the server
    cp .env.example .env   # fill COINSPOT_API_KEY/SECRET (read-only key), HOST_PORT, COINSPOT_MCP_ALLOWED_HOSTS
    chmod 600 .env
    IMAGE_TAG=$(git rev-parse --short HEAD) docker compose up -d --build
    curl -s http://127.0.0.1:$HOST_PORT/healthz

## Undo
    docker compose down    # then remove the tunnel hostname and Access app in Cloudflare
