import secrets, webbrowser, urllib.parse, urllib.request, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from harness import settings
from harness.whoop.tokens import save

result = {}
state = secrets.token_urlsafe(6) #sikkerhetsskyld

class Callback(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        result["code"] = q.get("code", [None])[0]
        result["state"] = q.get("state", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("Innlogget! Du kan lukke denne fanen.".encode())
    def log_message(self, *a): pass

def main():
    # 1) Åpne nettleseren på innloggingssiden
    params = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": settings.CLIENT_ID,
        "redirect_uri": settings.REDIRECT_URI,
        "scope": settings.SCOPES,
        "state": state,
    })
    webbrowser.open(f"{settings.AUTH_URL}?{params}")

    # 2) Vent på at nettleseren sendes tilbake til localhost
    HTTPServer(("localhost", 8080), Callback).handle_request() #server som lytter på port 8080
    assert result["state"] == state, "state stemmer ikke, avbryter"

    # 3) Bytt koden mot en token
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": result["code"],
        "client_id": settings.CLIENT_ID,
        "client_secret": settings.CLIENT_SECRET,
        "redirect_uri": settings.REDIRECT_URI,
    }).encode()

    with urllib.request.urlopen(urllib.request.Request(settings.TOKEN_URL, data=data)) as r:
        tokens = json.load(r)
    save(tokens)


if __name__ == "__main__":
    main()
