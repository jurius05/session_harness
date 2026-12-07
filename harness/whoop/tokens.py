import json, time, urllib.parse, urllib.request
from harness import settings

TOKEN_FILE = settings.DATA_DIR / "tokens.json"

def save(tokens: dict):
    # Lagre når tokenet utløper, ikke bare hvor lenge det varer
    tokens["expires_at"] = time.time() + tokens["expires_in"]
    TOKEN_FILE.parent.mkdir(exist_ok=True)
    TOKEN_FILE.write_text(json.dumps(tokens, indent=2))

def load() -> dict:
    if not TOKEN_FILE.exists():
        raise RuntimeError("Ingen tokens.json, kjør python -m harness.whoop.auth først")
    return json.loads(TOKEN_FILE.read_text())

#derosm koden har utløpt
def refresh(tokens: dict) -> dict:
    data = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": tokens["refresh_token"],
        "client_id": settings.CLIENT_ID,
        "client_secret": settings.CLIENT_SECRET,
        "scope": "offline",
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(settings.TOKEN_URL, data=data)) as r:
        new_tokens = json.load(r)
    save(new_tokens)
    return new_tokens

#hoved funksjon
def get_access_token() -> str:
    tokens = load()
    if time.time() > tokens["expires_at"] - 60:   # forny 1 minutt før utløp
        tokens = refresh(tokens)
    return tokens["access_token"]