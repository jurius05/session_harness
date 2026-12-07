import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parents[1]  # prosjektroten
DATA_DIR = BASE_DIR / "data"

# Les config.yaml
with open(BASE_DIR / "config.yaml", encoding="utf-8") as f:
    _config = yaml.safe_load(f)

_whoop = _config["whoop"]

AUTH_URL = _whoop["urls"]["auth_url"]
TOKEN_URL = _whoop["urls"]["token_url"]
BASE_URL = _whoop["urls"]["base_url"]
REDIRECT_URI = _whoop["urls"]["redirect_url"]
SCOPES = " ".join(_whoop["scopes"].values())


# Les SECRETS.env
load_dotenv(BASE_DIR / "SECRETS.env")
CLIENT_ID = os.getenv("Client_id")
CLIENT_SECRET = os.getenv("Client_secret")

if not CLIENT_ID or not CLIENT_SECRET:
    raise RuntimeError("Fant ikke Client_id/Client_secret i SECRETS.env")