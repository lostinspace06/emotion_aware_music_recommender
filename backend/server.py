# backend/app.py
from flask import Flask, jsonify
from flask_cors import CORS
import requests
import random
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
CORS(app)

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

# Function to get Spotify token
def get_spotify_token():
    auth = (SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET)
    data = {"grant_type": "client_credentials"}
    res = requests.post("https://accounts.spotify.com/api/token", data=data, auth=auth)
    return res.json().get("access_token")

# Map emotions to search queries
EMO_QUERIES = {
    "Happy": "upbeat party",
    "Sad": "acoustic sad",
    "Neutral": "chill",
    "Excited": "energetic pop"
}

emotions = list(EMO_QUERIES.keys())

@app.route("/spotify-token")
def spotify_token():
    token = get_spotify_token()
    return jsonify({"access_token": token})

@app.route("/latest")
def latest_track():
    emotion = random.choice(emotions)
    token = get_spotify_token()
    query = EMO_QUERIES[emotion]

    headers = {"Authorization": f"Bearer {token}"}
    params = {"q": query, "type": "track", "limit": 1}

    res = requests.get("https://api.spotify.com/v1/search", headers=headers, params=params)
    data = res.json()

    if data.get("tracks") and data["tracks"]["items"]:
        track = data["tracks"]["items"][0]
        return jsonify({"emotion": emotion, "track": track})
    else:
        # fallback mock if API fails
        return jsonify({
            "emotion": emotion,
            "track": {
                "name": "Fallback Track",
                "artists": [{"name": "Unknown"}],
                "album": {"images": [{"url": "/placeholder.png"}]},
                "external_urls": {"spotify": "#"}
            }
        })

if __name__ == "__main__":
    app.run(port=5000, debug=True)
