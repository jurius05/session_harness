import threading
import unittest
import urllib.request
from http.server import HTTPServer

from harness.whoop import auth


class TestCallback(unittest.TestCase):
    def setUp(self):
        auth.result.clear()
        # Port 0 = la OS-et velge en ledig port, så testen ikke krasjer med en ekte innlogging på 8080
        self.server = HTTPServer(("localhost", 0), auth.Callback)
        self.port = self.server.server_address[1]
        # Serveren venter på én forespørsel i bakgrunnen, akkurat som i auth.main()
        self.thread = threading.Thread(target=self.server.handle_request)
        self.thread.start()

    def tearDown(self):
        self.thread.join(timeout=5)
        self.server.server_close()

    def simulate_redirect(self, query: str) -> str:
        """Gjør det nettleseren gjør når WHOOP sender den tilbake til redirect_uri."""
        url = f"http://localhost:{self.port}/callback?{query}"
        with urllib.request.urlopen(url, timeout=5) as r:
            self.assertEqual(r.status, 200)
            return r.read().decode()

    def test_henter_code_og_state(self):
        body = self.simulate_redirect("code=abc123&state=xyz98765")
        self.thread.join(timeout=5)

        self.assertEqual(auth.result["code"], "abc123")
        self.assertEqual(auth.result["state"], "xyz98765")
        self.assertIn("Innlogget", body)

    def test_spesialtegn_i_code_blir_dekodet(self):
        # %2F er en URL-kodet "/", som parse_qs skal gjøre om tilbake
        self.simulate_redirect("code=ab%2Fc%2B1&state=s")
        self.thread.join(timeout=5)

        self.assertEqual(auth.result["code"], "ab/c+1")

    def test_mangler_code(self):
        # F.eks. hvis brukeren trykker "Avbryt" hos WHOOP: da kommer error i stedet for code
        self.simulate_redirect("error=access_denied&state=s")
        self.thread.join(timeout=5)

        self.assertIsNone(auth.result["code"])


if __name__ == "__main__":
    unittest.main()
