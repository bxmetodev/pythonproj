"""
Strava OAuth 2 handler for Discord bot.
"""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

STRAVA_CLIENT_ID = os.getenv('STRAVA_CLIENT_ID')
STRAVA_CLIENT_SECRET = os.getenv('STRAVA_CLIENT_SECRET')
STRAVA_REDIRECT_URI = os.getenv('STRAVA_REDIRECT_URI', 'http://localhost:8000/strava/callback')

TOKENS_FILE = 'strava_tokens.json'

def get_authorization_url():
    """Generate the Strava OAuth authorization URL."""
    return (
        f"https://www.strava.com/oauth/authorize?"
        f"client_id={STRAVA_CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={STRAVA_REDIRECT_URI}"
        f"&approval_prompt=force"
        f"&scope=profile:read_all,activity:read_all"
    )

def exchange_code_for_token(code):
    """Exchange authorization code for access and refresh tokens."""
    payload = {
        'client_id': STRAVA_CLIENT_ID,
        'client_secret': STRAVA_CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code'
    }
    
    response = requests.post('https://www.strava.com/oauth/token', data=payload)
    
    if response.status_code == 200:
        data = response.json()
        save_tokens(data)
        return data
    else:
        return None

def save_tokens(token_data):
    """Save access and refresh tokens to file."""
    with open(TOKENS_FILE, 'w') as f:
        json.dump(token_data, f)

def load_tokens():
    """Load saved tokens from file."""
    if os.path.exists(TOKENS_FILE):
        with open(TOKENS_FILE, 'r') as f:
            return json.load(f)
    return None

def get_access_token():
    """Get valid access token, refreshing if needed."""
    tokens = load_tokens()
    if not tokens:
        return None
    
    # Check if token is expired
    import time
    if time.time() > tokens.get('expires_at', 0):
        # Refresh the token
        refresh_token = tokens.get('refresh_token')
        payload = {
            'client_id': STRAVA_CLIENT_ID,
            'client_secret': STRAVA_CLIENT_SECRET,
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token
        }
        
        response = requests.post('https://www.strava.com/oauth/token', data=payload)
        if response.status_code == 200:
            tokens = response.json()
            save_tokens(tokens)
            return tokens.get('access_token')
    
    return tokens.get('access_token')

def make_strava_request(endpoint):
    """Make authenticated request to Strava API."""
    access_token = get_access_token()
    if not access_token:
        return None
    
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(f'https://www.strava.com/api/v3{endpoint}', headers=headers)
    
    if response.status_code == 200:
        return response.json()
    return None
