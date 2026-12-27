import re
import secrets
from urllib.parse import urlparse
from flask import Flask, jsonify, redirect, render_template_string, request

app = Flask(__name__)
links = {}  # In-memory only; no database.
CODE_RE = re.compile(r"^[A-Za-z0-9_-]{4,32}$")

HTML = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SnapLink URL Shortener</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:48px 18px;min-height:100vh;background:linear-gradient(135deg,#eff6ff,#f5f3ff);font-family:Arial,sans-serif;color:#172033;display:flex;justify-content:center}
main{width:min(650px,100%)}header{text-align:center;margin-bottom:28px}.logo{display:inline-grid;place-items:center;width:54px;height:54px;border-radius:16px;background:#4f46e5;color:white;font-size:28px}h1{font-size:36px;margin:14px 0 8px}.sub{color:#667085}
.card{background:white;padding:32px;border-radius:20px;box-shadow:0 16px 50px #17203318}
label{display:block;font-weight:bold;margin:18px 0 8px}input{width:100%;padding:14px;border:1px solid #cbd5e1;border-radius:10px;font-size:15px}input:focus{outline:2px solid #a5b4fc;border-color:#4f46e5}
small{color:#667085}.submit{width:100%;padding:15px;margin-top:24px;background:#4f46e5;color:white;border:0;border-radius:10px;font-size:16px;font-weight:bold;cursor:pointer}
.result,.error{margin-top:22px;padding:17px;border-radius:12px}.result{background:#ecfdf3;border:1px solid #abefc6}.error{background:#fef2f2;color:#b42318}
.linkrow{display:flex;gap:10px;align-items:center;margin-top:10px}.linkrow a{overflow-wrap:anywhere;flex:1;color:#175cd3;font-weight:bold}.copy{padding:11px 14px;border:0;border-radius:9px;background:#1570ef;color:white;cursor:pointer}.original{font-size:13px;color:#475467;margin-top:12px;overflow-wrap:anywhere}.foot{text-align:center;color:#667085;font-size:12px;margin-top:20px}
@media(max-width:440px){.card{padding:22px}.linkrow{flex-direction:column;align-items:stretch}.copy{width:100%}}
</style></head><body><main>
<header><div class="logo">↗</div><h1>Make your links shorter.</h1><div class="sub">A simple URL shortener. No account. No database.</div></header>
<section class="card"><form method="post" action="/">
<label for="url">Long URL</label><input id="url" name="url" type="url" required maxlength="4096" placeholder="https://example.com/long/link" value="{{ submitted }}">
<small>Enter a complete http:// or https:// address.</small>
<label for="alias">Custom alias (optional)</label><input id="alias" name="alias" maxlength="32" pattern="[A-Za-z0-9_-]{4,32}" placeholder="my-link" value="{{ alias }}">
<small>4–32 letters, numbers, hyphens or underscores.</small>
<button class="submit">Shorten URL →</button></form>
{% if short %}<div class="result"><b>Your short link is ready!</b><div class="linkrow"><a id="short" href="{{ short }}">{{ short }}</a><button class="copy" onclick="copyLink()">Copy link</button></div><div class="original">Redirects to: {{ original }}</div></div>{% endif %}
{% if error %}<div class="error">{{ error }}</div>{% endif %}</section>
<div class="foot">Links are temporary and disappear when the app restarts.</div>
</main><script>
function copyLink(){let v=document.getElementById('short').href,n=document.querySelector('.copy');if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(v).then(()=>{n.textContent='Copied!'}).catch(()=>fallback(v,n))}else fallback(v,n)}
function fallback(v,n){let t=document.createElement('textarea');t.value=v;document.body.appendChild(t);t.select();document.execCommand('copy');t.remove();n.textContent='Copied!'}
</script></body></html>
"""

def valid_url(value):
    if not isinstance(value, str) or len(value) > 4096:
        return False
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)

def new_code():
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(secrets.choice(alphabet) for _ in range(7))

def short_url(code):
    # Uses the host used by the visitor, including LAN IP/port where applicable.
    return request.host_url.rstrip("/") + "/" + code

@app.get("/")
def home():
    return render_template_string(HTML, submitted="", alias="", short=None, original=None, error=None)

@app.post("/")
def create_link():
    original = request.form.get("url", "").strip()
    alias = request.form.get("alias", "").strip()
    error = None
    code = None
    if not valid_url(original):
        error = "Enter a valid URL beginning with http:// or https://."
    elif alias:
        if not CODE_RE.fullmatch(alias):
            error = "Alias must be 4–32 letters, numbers, hyphens or underscores."
        elif alias in links:
            error = "That alias is already in use. Choose another."
        else:
            code = alias
    else:
        for _ in range(10):
            candidate = new_code()
            if candidate not in links:
                code = candidate
                break
        if code is None:
            error = "Could not generate a unique code. Please try again."
    short = None
    if code and not error:
        links[code] = original
        short = short_url(code)
    return render_template_string(HTML, submitted=original, alias=alias, short=short,
                                  original=original if short else None, error=error)

@app.post("/api/shorten")
def api_shorten():
    data = request.get_json(silent=True) or {}
    original = data.get("url")
    alias = data.get("custom_code")
    if not valid_url(original):
        return jsonify(error="Provide a valid http:// or https:// URL."), 400
    if alias is not None:
        if not isinstance(alias, str) or not CODE_RE.fullmatch(alias):
            return jsonify(error="custom_code must be 4–32 valid characters."), 400
        if alias in links:
            return jsonify(error="That custom code is already in use."), 409
        code = alias
    else:
        code = next((c for _ in range(10) if (c := new_code()) not in links), None)
        if code is None:
            return jsonify(error="Could not generate a code. Try again."), 503
    links[code] = original
    return jsonify(code=code, short_url=short_url(code), original_url=original), 201

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/<code>")
def follow(code):
    if not CODE_RE.fullmatch(code) or code not in links:
        return jsonify(error="Short link not found."), 404
    return redirect(links[code], code=302)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
