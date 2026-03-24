"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useGameStore } from "@/store/gameStore";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function Home() {
  const router = useRouter();
  const { setRoomId, setPlayerId } = useGameStore();
  const [playerName, setPlayerName] = useState("");
  const [roomName, setRoomName] = useState("");
  const [joinRoomId, setJoinRoomId] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleCreate = async () => {
    if (!playerName.trim() || !roomName.trim()) {
      setError("Enter your name and room name");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/rooms`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ room_name: roomName, host_name: playerName }),
      });
      if (!res.ok) throw new Error("Failed to create room");
      const data = await res.json();
      setRoomId(data.room_id);
      setPlayerId(data.player_id);
      router.push(`/room/${data.room_id}?name=${encodeURIComponent(playerName)}`);
    } catch (e) {
      setError("Failed to create room");
    } finally {
      setLoading(false);
    }
  };

  const handleJoin = () => {
    if (!playerName.trim() || !joinRoomId.trim()) {
      setError("Enter your name and room ID");
      return;
    }
    setRoomId(joinRoomId);
    router.push(`/room/${joinRoomId}?name=${encodeURIComponent(playerName)}`);
  };

  return (
    <main className="min-h-screen flex items-center justify-center bg-gradient-to-b from-slate-900 to-slate-800">
      <div className="w-full max-w-md space-y-8 p-8">
        <div className="text-center">
          <h1 className="text-5xl font-bold text-yellow-400 mb-2">MONOPOLY</h1>
          <p className="text-slate-400">Play online with friends</p>
        </div>

        <div className="bg-slate-700 rounded-xl p-6 space-y-4">
          <input
            type="text"
            placeholder="Your name"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
            className="w-full px-4 py-2 rounded-lg bg-slate-600 text-white placeholder-slate-400 border border-slate-500 focus:outline-none focus:border-yellow-400"
          />

          <div className="border-t border-slate-500 pt-4">
            <h2 className="text-lg font-semibold text-white mb-3">Create Room</h2>
            <input
              type="text"
              placeholder="Room name"
              value={roomName}
              onChange={(e) => setRoomName(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-slate-600 text-white placeholder-slate-400 border border-slate-500 focus:outline-none focus:border-yellow-400 mb-2"
            />
            <button
              onClick={handleCreate}
              disabled={loading}
              className="w-full py-2 bg-yellow-500 hover:bg-yellow-400 text-black font-bold rounded-lg transition disabled:opacity-50"
            >
              {loading ? "Creating..." : "Create Room"}
            </button>
          </div>

          <div className="border-t border-slate-500 pt-4">
            <h2 className="text-lg font-semibold text-white mb-3">Join Room</h2>
            <input
              type="text"
              placeholder="Room ID"
              value={joinRoomId}
              onChange={(e) => setJoinRoomId(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-slate-600 text-white placeholder-slate-400 border border-slate-500 focus:outline-none focus:border-yellow-400 mb-2"
            />
            <button
              onClick={handleJoin}
              className="w-full py-2 bg-green-600 hover:bg-green-500 text-white font-bold rounded-lg transition"
            >
              Join Room
            </button>
          </div>

          {error && <p className="text-red-400 text-sm text-center">{error}</p>}
        </div>
      </div>
    </main>
  );
}
