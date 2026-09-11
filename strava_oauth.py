import json
import os
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

TOKEN_FILE = "strava_tokens.json"
API_BASE = "https://www.strava.com/api/v3"
OAUTH_BASE = "https://www.strava.com/oauth"


def _load_tokens() -> Dict[str, Any]:
    if not os.path.exists(TOKEN_FILE):
        return {}
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_tokens(tokens: Dict[str, Any]) -> None:
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(tokens, f, indent=2)


def get_authorization_url() -> str:
    client_id = os.getenv("STRAVA_CLIENT_ID")
    redirect_uri = os.getenv("STRAVA_REDIRECT_URI", "http://localhost/exchange_token")

    if not client_id:
        return "Set STRAVA_CLIENT_ID in your .env file first."

    query = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "approval_prompt": "auto",
            "scope": "read,activity:read_all",
        }
    )
    return f"{OAUTH_BASE}/authorize?{query}"


def _refresh_access_token(refresh_token: str) -> Optional[Dict[str, Any]]:
    client_id = os.getenv("STRAVA_CLIENT_ID")
    client_secret = os.getenv("STRAVA_CLIENT_SECRET")

    if not client_id or not client_secret:
        return None

    response = requests.post(
        f"{OAUTH_BASE}/token",
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
        timeout=20,
    )

    if response.status_code != 200:
        return None

    token_data = response.json()
    _save_tokens(token_data)
    return token_data


def _get_valid_access_token() -> Optional[str]:
    tokens = _load_tokens()
    if not tokens:
        return None

    access_token = tokens.get("access_token")
    refresh_token = tokens.get("refresh_token")
    expires_at = tokens.get("expires_at", 0)

    if access_token and int(expires_at) > int(time.time()) + 30:
        return access_token

    if not refresh_token:
        return None

    new_tokens = _refresh_access_token(refresh_token)
    if not new_tokens:
        return None

    return new_tokens.get("access_token")


def make_strava_request(endpoint: str, method: str = "GET", params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    access_token = _get_valid_access_token()
    if not access_token:
        return None

    url = f"{API_BASE}/{endpoint.lstrip('/')}"
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.request(
        method=method.upper(),
        url=url,
        headers=headers,
        params=params,
        timeout=20,
    )

    if response.status_code >= 400:
        return None

    try:
        return response.json()
    except Exception:
        return None
