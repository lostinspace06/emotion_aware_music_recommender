"use client";

import { useEffect, useRef, useState } from "react";
import Webcam from "react-webcam";

export default function HomePage() {
  const webcamRef = useRef<Webcam | null>(null);
  const [track, setTrack] = useState<any | null>(null);
  const [emotion, setEmotion] = useState<string>("No emotion detected");

  // Stars
  const [stars, setStars] = useState<
    { top: string; left: string; size: number; delay: string; duration: string }[]
  >([]);

  useEffect(() => {
    const newStars = Array.from({ length: 60 }).map(() => ({
      top: `${Math.random() * 100}%`,
      left: `${Math.random() * 100}%`,
      size: Math.random() * 2 + 1,
      delay: `${Math.random() * 5}s`,
      duration: `${Math.random() * 2 + 1}s`,
    }));
    setStars(newStars);
  }, []);

  // Fetch latest track every 5 seconds
  useEffect(() => {
    const fetchTrack = async () => {
      try {
        const res = await fetch("http://localhost:5000/latest");
        const data = await res.json();
        setEmotion(data.emotion);
        setTrack(data.track);
      } catch (err) {
        console.error(err);
      }
    };

    fetchTrack();
    const interval = setInterval(fetchTrack, 5000);
    return () => clearInterval(interval);
  }, []);

  const EMO_MAP: Record<string, { label: string; color: string; emoji: string }> = {
    Happy: { label: "Happy", color: "#FFD166", emoji: "😄" },
    Sad: { label: "Sad", color: "#4DA1FF", emoji: "😢" },
    Neutral: { label: "Neutral", color: "#90A4AE", emoji: "😐" },
    Excited: { label: "Excited", color: "#FF9F43", emoji: "🤩" },
    "No emotion detected": { label: "No detection", color: "#CAD5E2", emoji: "🤖" },
  };

  const emInfo = EMO_MAP[emotion] || EMO_MAP["No emotion detected"];

  return (
    <div className="relative h-screen w-screen flex items-center justify-center font-sans overflow-hidden text-white">
      {/* Animated blobs */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute w-[600px] h-[600px] bg-pink-500 rounded-full opacity-20 animate-blob top-[-100px] left-[-150px]"></div>
        <div className="absolute w-[500px] h-[500px] bg-purple-500 rounded-full opacity-20 animate-blob animation-delay-2000 top-[50px] right-[-100px]"></div>
        <div className="absolute w-[400px] h-[400px] bg-blue-400 rounded-full opacity-20 animate-blob animation-delay-4000 bottom-[-50px] left-[50px]"></div>
      </div>

      {/* Stars */}
      {stars.map((s, i) => (
        <div
          key={i}
          className="absolute bg-white rounded-full opacity-80 animate-pulse"
          style={{
            width: `${s.size}px`,
            height: `${s.size}px`,
            top: s.top,
            left: s.left,
            animationDelay: s.delay,
            animationDuration: s.duration,
          }}
        />
      ))}

      {/* Glass card */}
      <div className="relative z-10 flex flex-col md:flex-row bg-white/10 backdrop-blur-xl rounded-3xl shadow-2xl p-6 w-full max-w-4xl transition-all duration-500 hover:scale-105 animate-float">
        {/* Left: Webcam + emotion */}
        <div className="relative w-full md:w-1/2 rounded-2xl overflow-hidden border border-white/20 shadow-lg flex flex-col items-center">
          <Webcam
            audio={false}
            ref={webcamRef}
            screenshotFormat="image/jpeg"
            className="w-full h-64 md:h-full object-cover"
          />
          <div
            className="absolute inset-0 rounded-2xl pointer-events-none"
            style={{
              boxShadow: `0 0 50px 10px ${emInfo.color}50`,
              transition: "box-shadow 0.5s ease",
            }}
          />
          <div className="mt-2 mb-4 flex items-center justify-center">
            <h2 className="text-xl font-bold text-white">
              {emInfo.emoji} <span className="text-pink-400 animate-pulse">{emInfo.label}</span>
            </h2>
          </div>
        </div>

        {/* Right: Track info */}
        <div className="flex flex-col items-center justify-center w-full md:w-1/2 mt-4 md:mt-0 md:ml-6">
          {track ? (
            <div className="flex flex-col items-center">
              <img
                src={track.album.images[0]?.url || "/placeholder.png"}
                className="w-36 h-36 rounded-2xl shadow-2xl transition-transform duration-500 hover:scale-110"
              />
              <h3 className="text-lg font-bold mt-3">{track.name}</h3>
              <p className="text-gray-300">{track.artists.map((a: any) => a.name).join(", ")}</p>
              <a
                href={track.external_urls.spotify}
                target="_blank"
                rel="noreferrer"
                className="mt-3 px-4 py-2 rounded-xl font-bold text-black transition-all duration-300 hover:brightness-110"
                style={{ backgroundColor: emInfo.color }}
              >
                ▶ Play on Spotify
              </a>
            </div>
          ) : (
            <p className="text-gray-300">Waiting for emotion → fetching track...</p>
          )}
        </div>
      </div>

      {/* Tailwind Animations */}
      <style>
        {`
          @keyframes blob {
            0%, 100% { transform: translate(0px, 0px) scale(1); }
            33% { transform: translate(30px, -50px) scale(1.1); }
            66% { transform: translate(-20px, 20px) scale(0.9); }
          }
          .animate-blob { animation: blob 15s infinite; }
          .animation-delay-2000 { animation-delay: 2s; }
          .animation-delay-4000 { animation-delay: 4s; }

          @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
          }
          .animate-float { animation: float 6s ease-in-out infinite; }
        `}
      </style>
    </div>
  );
}
