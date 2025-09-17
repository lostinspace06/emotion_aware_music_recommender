# Emotion Aware Music Recommender System

An AI-powered web application that detects a user's facial emotion via webcam and recommends Spotify tracks based on the detected emotion. The project uses a **Next.js frontend**, a **Python backend**, and an optional **ML module** for emotion recognition.

## Features

- **Live Emotion Detection:** Captures your face via webcam and detects emotions.  
- **Spotify Integration:** Fetches recommended tracks based on the detected emotion.  
- **Dynamic UI:** Animated backgrounds with sparkly stars and color-coded emotion feedback.  
- **Optional ML Module:** You can plug in your own trained models for 6-class emotion recognition.

## Installation

1. **Backend Setup**  
   - Navigate to backend folder: `cd backend`  
   - Create and activate a virtual environment:  
     - Windows: `python -m venv venv` → `venv\Scripts\activate`  
     - macOS/Linux: `python -m venv venv` → `source venv/bin/activate`  
   - Install dependencies: `pip install -r ../requirements.txt`  
   - Run the server: `python server.py`

2. **Frontend Setup**  
   - Navigate to frontend folder: `cd frontend/my-app`  
   - Install Node.js dependencies: `npm install`  
   - Start Next.js dev server: `npm run dev`  
   - Open your browser at `http://localhost:3000`

## Usage

1. Allow webcam access.  
2. The app detects your emotion (mocked every 5 seconds if ML is not integrated).  
3. Spotify track recommendations update automatically based on the detected emotion.  
4. Click "Play on Spotify" to listen to the recommended track.

## Notes

- **Trained Models:** Models are not included. You can add your own in `ml/models/`.  
- **Environment Variables:** Add Spotify API credentials (`SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`) in a `.env` file inside the backend folder.  
- **Mock Emotions:** The frontend currently cycles through `Happy`, `Sad`, `Neutral`, and `Excited` every 5 seconds.

## License

MIT License