# SnapLink — Python URL Shortener

A Flask URL shortener with a visual browser interface and JSON API. No database is used; links are kept in a Python dictionary in memory.

## Build

```bash
docker build -t url-shortener .
```

## Run

```bash
docker run -d --name url-shortener -p 8080:8000 url-shortener
```

Open `http://localhost:8080` in your browser. From another device on the same network, use the Docker host's LAN IP, such as `http://192.168.1.20:8080` (replace with your actual IP). Allow TCP port 8080 through the host firewall if needed.

The app listens on port 8000 inside the container. Docker maps host port 8080 to it. Avoid host port 6000 because Firefox blocks that port.

## Use the interface

1. Paste a full `http://` or `https://` URL.
2. Optionally enter a custom alias (4–32 letters, numbers, hyphens or underscores).
3. Click **Shorten URL**.
4. Click the generated link to test the redirect, or use **Copy link**.

The app also offers `POST /api/shorten`:

```bash
curl -X POST http://localhost:8080/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.example.com/a/long/path"}'
```

Health check:

```bash
curl http://localhost:8080/health
```

## Container commands

```bash
docker logs -f url-shortener
docker stop url-shortener
docker rm url-shortener
```

## Important limitation

Short links exist only in application memory. They disappear when the container stops or restarts and are not shared across multiple app processes or replicas. This is suitable for demos and temporary use, not durable public hosting.
