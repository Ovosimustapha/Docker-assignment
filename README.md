# SnapLink URL Shortener

A lightweight, Flask URL shortener with a visual browser interface and JSON API. All links are stored in memory—no database required.

**Docker Hub:** [https://hub.docker.com/r/ovosi/url-shortener](https://hub.docker.com/r/ovosi/url-shortener)

## Features

* **Web UI (`GET`/`POST /`)** – Responsive form to shorten `http://` or `https://` URLs with optional custom aliases (4–32 characters: letters, numbers, `-`, `_`) and one-click copy.
* **JSON API (`POST /api/shorten`)** – Programmatically shorten links by sending `{"url": "...", "custom_code": "..."}`. Returns `201` with `code`, `short_url`, and `original_url`.
* **Redirects (`GET /<code>`)** – Resolves valid short codes with a `302` redirect (or `404` if not found).
* **Health Check (`GET /health`)** – Returns `{"status": "ok"}`.

## Build & Run

### Using Docker Hub (Recommended)

```bash
docker pull ovosi/url-shortener:v1
docker run -d -p 8080:8000 --name url-shortener ovosi/url-shortener:v1
```

### Build Locally

```bash
docker build -t url-shortener:v1 .
docker run -d -p 8080:8000 --name url-shortener url-shortener:v1
```

Once running, open **http://localhost:8080** in your browser.

## Use the interface

1. Paste a full `http://` or `https://` URL.
2. Optionally enter a custom alias (4–32 letters, numbers, hyphens or underscores).
3. Click **Shorten URL**.
4. Click the generated link to test the redirect, or use **Copy link**.

## Quick API Example

```bash
curl -X POST http://localhost:8080/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/long/link", "custom_code": "my-link"}'
```

## Note

Links are stored strictly in memory and are cleared whenever the container or application restarts.
