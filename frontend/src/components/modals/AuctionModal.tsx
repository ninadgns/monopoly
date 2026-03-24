"use client";
import { useState } from "react";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";
import { BOARD_SPACES } from "@/lib/boardData";
import type { ClientMessage } from "@/types/ws";

interface Props {
  send: (msg: ClientMessage) => void;
}

export function AuctionModal({ send }: Props) {
  const { auctionState, closeModal } = useUIStore();
  const { myPlayerId, state } = useGameStore();
  const [bidAmount, setBidAmount] = useState("");

  if (!auctionState) return null;

  const space = BOARD_SPACES.find((s) => s.position === auctionState.property_position);
  const myPlayer = state?.players.find((p) => p.player_id === myPlayerId);
  const isActive = auctionState.active_bidders.includes(myPlayerId ?? "");
  const minBid = auctionState.current_bid + 1;

  const handleBid = () => {
    const amount = parseInt(bidAmount);
    if (isNaN(amount)) return;
    send({ action: "auction_bid", amount });
    setBidAmount("");
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="bg-slate-800 rounded-xl p-6 w-80 shadow-2xl">
        <h2 className="text-xl font-bold text-yellow-400 mb-4">Auction</h2>
        <p className="text-white font-semibold">{space?.name}</p>
        <p className="text-slate-400 text-sm mb-4">Listed price: ${space?.price}</p>

        <div className="bg-slate-700 rounded-lg p-3 mb-4">
          <div className="flex justify-between text-sm">
            <span className="text-slate-400">Current bid:</span>
            <span className="text-green-400 font-bold">${auctionState.current_bid}</span>
          </div>
          {auctionState.current_bidder_id && (
            <div className="flex justify-between text-sm">
              <span className="text-slate-400">High bidder:</span>
              <span className="text-white">
                {state?.players.find((p) => p.player_id === auctionState.current_bidder_id)?.name}
              </span>
            </div>
          )}
          <div className="text-xs text-slate-400 mt-2">
            Active: {auctionState.active_bidders.length} | Passed: {auctionState.passed_bidders.length}
          </div>
        </div>

        {auctionState.finished ? (
          <div className="text-center">
            <p className="text-green-400 font-bold">
              {auctionState.winner_id
                ? `${state?.players.find((p) => p.player_id === auctionState.winner_id)?.name} wins for $${auctionState.current_bid}!`
                : "No winner — property remains with bank"}
            </p>
            <button onClick={closeModal} className="mt-3 px-4 py-2 bg-slate-600 rounded-lg text-white">
              Close
            </button>
          </div>
        ) : isActive ? (
          <div className="space-y-2">
            <input
              type="number"
              placeholder={`Min bid: $${minBid}`}
              value={bidAmount}
              onChange={(e) => setBidAmount(e.target.value)}
              min={minBid}
              max={myPlayer?.cash}
              className="w-full px-3 py-2 bg-slate-700 text-white rounded-lg border border-slate-500"
            />
            <div className="flex gap-2">
              <button
                onClick={handleBid}
                className="flex-1 py-2 bg-green-600 hover:bg-green-500 text-white font-bold rounded-lg"
              >
                Bid
              </button>
              <button
                onClick={() => send({ action: "auction_pass" })}
                className="flex-1 py-2 bg-red-600 hover:bg-red-500 text-white font-bold rounded-lg"
              >
                Pass
              </button>
            </div>
          </div>
        ) : (
          <p className="text-center text-slate-400">You have passed this auction.</p>
        )}
      </div>
    </div>
  );
}
