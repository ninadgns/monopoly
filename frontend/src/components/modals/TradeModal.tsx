"use client";
import { useState } from "react";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";
import { BOARD_SPACES, COLOR_GROUP_COLORS } from "@/lib/boardData";
import type { ClientMessage } from "@/types/ws";
import type { ColorGroup } from "@/types/game";

interface Props {
  send: (msg: ClientMessage) => void;
}

function PropertyCheckbox({
  position,
  checked,
  onChange,
}: {
  position: number;
  checked: boolean;
  onChange: (pos: number, checked: boolean) => void;
}) {
  const space = BOARD_SPACES.find((s) => s.position === position);
  if (!space) return null;
  const color = space.color_group ? COLOR_GROUP_COLORS[space.color_group as ColorGroup] : null;

  return (
    <label className="flex items-center gap-2 cursor-pointer hover:bg-slate-600 rounded px-2 py-1">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(position, e.target.checked)}
        className="accent-purple-500"
      />
      {color && <div className="w-2 h-2 rounded-full flex-shrink-0" style={{ backgroundColor: color }} />}
      <span className="text-white text-xs truncate">{space.name}</span>
    </label>
  );
}

export function TradeModal({ send }: Props) {
  const { pendingTrade, closeModal } = useUIStore();
  const { myPlayerId, state } = useGameStore();

  const [targetId, setTargetId] = useState("");
  const [offerCash, setOfferCash] = useState(0);
  const [requestCash, setRequestCash] = useState(0);
  const [offerProperties, setOfferProperties] = useState<number[]>([]);
  const [requestProperties, setRequestProperties] = useState<number[]>([]);

  if (!state) return null;

  const me = state.players.find((p) => p.player_id === myPlayerId);
  const otherPlayers = state.players.filter((p) => p.player_id !== myPlayerId && !p.is_bankrupt);
  const target = state.players.find((p) => p.player_id === targetId);

  const toggleOffer = (pos: number, checked: boolean) =>
    setOfferProperties((prev) => checked ? [...prev, pos] : prev.filter((p) => p !== pos));

  const toggleRequest = (pos: number, checked: boolean) =>
    setRequestProperties((prev) => checked ? [...prev, pos] : prev.filter((p) => p !== pos));

  const handleTargetChange = (id: string) => {
    setTargetId(id);
    setRequestProperties([]); // clear requested props when target changes
  };

  // ── Incoming trade offer directed at me ──────────────────────────────────
  if (pendingTrade && pendingTrade.target_id === myPlayerId) {
    const proposer = state.players.find((p) => p.player_id === pendingTrade.proposer_id);
    return (
      <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
        <div className="bg-slate-800 rounded-xl p-6 w-80 shadow-2xl">
          <h2 className="text-xl font-bold text-purple-400 mb-4">Trade Offer</h2>
          <p className="text-slate-300 text-sm mb-4">
            From: <strong>{proposer?.name}</strong>
          </p>
          <div className="bg-slate-700 rounded-lg p-3 mb-4 space-y-3 text-sm">
            <div>
              <p className="text-slate-400 font-semibold mb-1">They offer:</p>
              {pendingTrade.offer_cash > 0 && (
                <p className="text-green-400 ml-2">${pendingTrade.offer_cash} cash</p>
              )}
              {pendingTrade.offer_properties.map((pos) => {
                const sp = BOARD_SPACES.find((s) => s.position === pos);
                const col = sp?.color_group ? COLOR_GROUP_COLORS[sp.color_group as ColorGroup] : null;
                return (
                  <div key={pos} className="flex items-center gap-2 ml-2">
                    {col && <div className="w-2 h-2 rounded-full" style={{ backgroundColor: col }} />}
                    <span className="text-white">{sp?.name}</span>
                  </div>
                );
              })}
              {pendingTrade.offer_cash === 0 && pendingTrade.offer_properties.length === 0 && (
                <p className="text-slate-500 ml-2 italic">Nothing</p>
              )}
            </div>
            <div>
              <p className="text-slate-400 font-semibold mb-1">In exchange for:</p>
              {pendingTrade.request_cash > 0 && (
                <p className="text-yellow-400 ml-2">${pendingTrade.request_cash} cash</p>
              )}
              {pendingTrade.request_properties.map((pos) => {
                const sp = BOARD_SPACES.find((s) => s.position === pos);
                const col = sp?.color_group ? COLOR_GROUP_COLORS[sp.color_group as ColorGroup] : null;
                return (
                  <div key={pos} className="flex items-center gap-2 ml-2">
                    {col && <div className="w-2 h-2 rounded-full" style={{ backgroundColor: col }} />}
                    <span className="text-white">{sp?.name}</span>
                  </div>
                );
              })}
              {pendingTrade.request_cash === 0 && pendingTrade.request_properties.length === 0 && (
                <p className="text-slate-500 ml-2 italic">Nothing</p>
              )}
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => {
                send({ action: "accept_trade", trade_id: pendingTrade.trade_id });
                closeModal();
              }}
              className="flex-1 py-2 bg-green-600 hover:bg-green-500 text-white font-bold rounded-lg"
            >
              Accept
            </button>
            <button
              onClick={() => {
                send({ action: "reject_trade", trade_id: pendingTrade.trade_id });
                closeModal();
              }}
              className="flex-1 py-2 bg-red-600 hover:bg-red-500 text-white font-bold rounded-lg"
            >
              Reject
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ── Propose a new trade ──────────────────────────────────────────────────
  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 overflow-y-auto py-4">
      <div className="bg-slate-800 rounded-xl p-6 w-96 shadow-2xl mx-auto">
        <h2 className="text-xl font-bold text-purple-400 mb-4">Propose Trade</h2>

        {/* Target player */}
        <label className="text-xs text-slate-400 mb-1 block">Trade with</label>
        <select
          value={targetId}
          onChange={(e) => handleTargetChange(e.target.value)}
          className="w-full px-3 py-2 bg-slate-700 text-white rounded-lg border border-slate-500 mb-4"
        >
          <option value="">Select player…</option>
          {otherPlayers.map((p) => (
            <option key={p.player_id} value={p.player_id}>{p.name}</option>
          ))}
        </select>

        <div className="grid grid-cols-2 gap-4 mb-4">
          {/* ── Left: what I offer ── */}
          <div>
            <p className="text-xs font-semibold text-green-400 mb-2">You offer</p>
            <div className="mb-2">
              <label className="text-xs text-slate-400">Cash ($)</label>
              <input
                type="number"
                min={0}
                max={me?.cash ?? 0}
                value={offerCash}
                onChange={(e) => setOfferCash(Math.max(0, parseInt(e.target.value) || 0))}
                className="w-full px-2 py-1 bg-slate-700 text-white rounded border border-slate-500 text-sm"
              />
              {me && offerCash > me.cash && (
                <p className="text-red-400 text-xs mt-0.5">Exceeds your cash (${me.cash})</p>
              )}
            </div>
            <p className="text-xs text-slate-400 mb-1">Properties</p>
            <div className="space-y-0.5 max-h-40 overflow-y-auto">
              {(me?.properties ?? []).length === 0 && (
                <p className="text-xs text-slate-500 italic">None owned</p>
              )}
              {(me?.properties ?? []).map((pos) => (
                <PropertyCheckbox
                  key={pos}
                  position={pos}
                  checked={offerProperties.includes(pos)}
                  onChange={toggleOffer}
                />
              ))}
            </div>
          </div>

          {/* ── Right: what I request ── */}
          <div>
            <p className="text-xs font-semibold text-yellow-400 mb-2">You request</p>
            <div className="mb-2">
              <label className="text-xs text-slate-400">Cash ($)</label>
              <input
                type="number"
                min={0}
                max={target?.cash ?? 0}
                value={requestCash}
                onChange={(e) => setRequestCash(Math.max(0, parseInt(e.target.value) || 0))}
                className="w-full px-2 py-1 bg-slate-700 text-white rounded border border-slate-500 text-sm"
              />
              {target && requestCash > target.cash && (
                <p className="text-red-400 text-xs mt-0.5">Exceeds their cash (${target.cash})</p>
              )}
            </div>
            <p className="text-xs text-slate-400 mb-1">Properties</p>
            <div className="space-y-0.5 max-h-40 overflow-y-auto">
              {!targetId && <p className="text-xs text-slate-500 italic">Select player first</p>}
              {targetId && (target?.properties ?? []).length === 0 && (
                <p className="text-xs text-slate-500 italic">They own nothing</p>
              )}
              {(target?.properties ?? []).map((pos) => (
                <PropertyCheckbox
                  key={pos}
                  position={pos}
                  checked={requestProperties.includes(pos)}
                  onChange={toggleRequest}
                />
              ))}
            </div>
          </div>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => {
              if (!targetId) return;
              send({
                action: "propose_trade",
                target_player_id: targetId,
                offer_cash: offerCash,
                offer_properties: offerProperties,
                request_cash: requestCash,
                request_properties: requestProperties,
              });
              closeModal();
            }}
            disabled={
              !targetId ||
              (offerCash === 0 && offerProperties.length === 0 &&
               requestCash === 0 && requestProperties.length === 0) ||
              (!!me && offerCash > me.cash) ||
              (!!target && requestCash > target.cash)
            }
            className="flex-1 py-2 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-lg disabled:opacity-40"
          >
            Propose
          </button>
          <button onClick={closeModal} className="flex-1 py-2 bg-slate-600 text-white rounded-lg">
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}
