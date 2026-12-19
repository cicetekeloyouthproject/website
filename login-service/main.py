"""Login bridge between the editor at cicetekelo.org/admin (Decap CMS) and GitHub.

GitHub sign-in needs a secret that cannot sit in the website, so this small service
keeps it and hands the editor a GitHub token after the person signs in.
Runs on Google Cloud Run in the Cicetekelo Google Cloud project.

Settings (environment variables):
  GITHUB_CLIENT_ID      from the GitHub OAuth App of the cicetekeloyouthproject organisation
  GITHUB_CLIENT_SECRET  same app (store it in Secret Manager)
  ALLOWED_ORIGIN        https://cicetekelo.org
"""
import json
import os
import secrets
import urllib.parse
import urllib.request

from flask import Flask, make_response, redirect, request

app = Flask(__name__)
CLIENT_ID = os.environ["GITHUB_CLIENT_ID"]
CLIENT_SECRET = os.environ["GITHUB_CLIENT_SECRET"]
ORIGIN = os.environ.get("ALLOWED_ORIGIN", "https://cicetekelo.org")


@app.get("/auth")
def auth():
    state = secrets.token_urlsafe(24)
    url = "https://github.com/login/oauth/authorize?" + urllib.parse.urlencode(
        {"client_id": CLIENT_ID, "scope": "repo,user", "state": state}
    )
    resp = redirect(url)
    resp.set_cookie("oauth_state", state, max_age=600, secure=True, httponly=True, samesite="Lax")
    return resp


@app.get("/callback")
def callback():
    if not request.args.get("state") or request.args.get("state") != request.cookies.get("oauth_state"):
        return _reply("error", {"message": "Sign-in expired. Close this window and try again."})
    body = urllib.parse.urlencode(
        {"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET, "code": request.args.get("code", "")}
    ).encode()
    req = urllib.request.Request(
        "https://github.com/login/oauth/access_token", data=body, headers={"Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    if "access_token" not in data:
        return _reply("error", {"message": data.get("error_description", "GitHub refused the sign-in.")})
    return _reply("success", {"token": data["access_token"], "provider": "github"})


def _reply(status, content):
    # Decap listens for this message from the sign-in window, then the window closes.
    msg = json.dumps(f"authorization:github:{status}:{json.dumps(content)}")
    origin = json.dumps(ORIGIN)
    html = f"""<!doctype html><meta charset="utf-8"><title>Cicetekelo editor</title>
<script>
(function () {{
  function receive(e) {{
    if (e.origin !== {origin}) return;
    window.opener.postMessage({msg}, e.origin);
    window.removeEventListener("message", receive);
  }}
  window.addEventListener("message", receive);
  window.opener.postMessage("authorizing:github", {origin});
}})();
</script>"""
    resp = make_response(html)
    resp.delete_cookie("oauth_state")
    return resp


@app.get("/")
def health():
    return "ok"
