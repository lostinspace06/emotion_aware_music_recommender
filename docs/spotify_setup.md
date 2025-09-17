# Spotify Developer Setup

## App Info
- Client ID: [kept secret]
- Client Secret: [kept secret]
- Redirect URI: http://localhost:3000/callback

## Auth Flow
- Using Client Credentials for server-to-server music recommendations.
- Will implement Authorization Code Flow later for user playback.

## Token Management
- Access tokens expire in 1 hour.
- Refresh by requesting a new token using Client Credentials.
- Rotate secrets in Spotify Dashboard if compromised.

## Typical Scopes for later
- user-read-playback-state
- user-modify-playback-state
- user-read-private