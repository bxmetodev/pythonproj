"""
Simple Flask web server to handle Strava OAuth callback.
Run this in a separate terminal: python3 strava_server.py
"""
from flask import Flask, request
from strava_oauth import exchange_code_for_token
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/strava/callback')
def strava_callback():
    """Handle OAuth callback from Strava."""
    code = request.args.get('code')
    
    if not code:
        return "Error: No authorization code received", 400
    
    print(f"DEBUG: Received code: {code}")
    tokens = exchange_code_for_token(code)
    
    if tokens:
        print(f"DEBUG: Tokens saved successfully: {tokens.keys()}")
        return (
            f"<h1>Authorization Successful!</h1>"
            f"<p>Your Strava tokens have been saved.</p>"
            f"<p>You can close this window and use <code>$strava</code> in Discord.</p>"
        )
    else:
        print("DEBUG: Token exchange failed")
        return "Error: Failed to exchange code for token", 400

@app.route('/')
def home():
    return "Strava OAuth Server Running"

if __name__ == '__main__':
    app.run(host='localhost', port=8000, debug=False)
