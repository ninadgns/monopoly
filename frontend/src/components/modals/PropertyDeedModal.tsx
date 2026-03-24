"use client";
import { useUIStore } from "@/store/uiStore";
import { useGameStore } from "@/store/gameStore";
import { BOARD_SPACES, COLOR_GROUP_COLORS, TOKEN_COLORS } from "@/lib/boardData";
import type { ColorGroup } from "@/types/game";

export function PropertyDeedModal() {
  const { inspectedPosition, closeModal } = useUIStore();
  const { state } = useGameStore();

  if (inspectedPosition == null || !state) return null;

  const staticSpace = BOARD_SPACES.find((s) => s.position === inspectedPosition);
  const liveSpace   = state.board.find((s) => s.position === inspectedPosition);
  if (!staticSpace) return null;

  const owner = liveSpace?.owner_id
    ? state.players.find((p) => p.player_id === liveSpace.owner_id)
    : null;

  const colorHex  = staticSpace.color_group
    ? COLOR_GROUP_COLORS[staticSpace.color_group as ColorGroup]
    : null;

  const houses    = liveSpace?.houses ?? 0;
  const mortgaged = liveSpace?.mortgaged ?? false;

  // Count how many railroads / utilities this owner has (for rent display)
  const ownedRailroads = owner
    ? state.board.filter((s) => s.type === "railroad" && s.owner_id === owner.player_id && !s.mortgaged).length
    : 0;
  const ownedUtilities = owner
    ? state.board.filter((s) => s.type === "utility"  && s.owner_id === owner.player_id && !s.mortgaged).length
    : 0;

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      onClick={closeModal}
    >
      <div
        className="bg-white rounded-xl shadow-2xl w-72 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header band */}
        <div
          className="px-4 py-3 flex items-center justify-between"
          style={{ backgroundColor: colorHex ?? "#e2e8f0" }}
        >
          <h2
            className="font-bold text-base leading-tight text-center w-full"
            style={{ color: colorHex ? "#fff" : "#1e293b", textShadow: colorHex ? "0 1px 2px rgba(0,0,0,0.4)" : "none" }}
          >
            {staticSpace.name}
          </h2>
          <button
            onClick={closeModal}
            className="ml-2 text-white/80 hover:text-white font-bold text-lg leading-none flex-shrink-0"
            style={{ color: colorHex ? undefined : "#64748b" }}
          >
            ×
          </button>
        </div>

        <div className="p-4 space-y-3 text-sm text-slate-800">

          {/* ── PROPERTY ─────────────────────────────────────── */}
          {staticSpace.type === "property" && staticSpace.rents && (
            <>
              <div className="flex justify-between font-semibold border-b pb-1">
                <span>Price</span>
                <span>${staticSpace.price}</span>
              </div>

              {/* Rent table */}
              <div className="space-y-1">
                <p className="text-xs font-bold text-slate-500 uppercase tracking-wide">Rent</p>
                {[
                  ["Unimproved",  staticSpace.rents[0]],
                  ["1 House",     staticSpace.rents[1]],
                  ["2 Houses",    staticSpace.rents[2]],
                  ["3 Houses",    staticSpace.rents[3]],
                  ["4 Houses",    staticSpace.rents[4]],
                  ["Hotel",       staticSpace.rents[5]],
                ].map(([label, amount]) => (
                  <div
                    key={label as string}
                    className={`flex justify-between ${
                      (label === "Unimproved" && houses === 0 && !mortgaged) ||
                      (label === "1 House"    && houses === 1) ||
                      (label === "2 Houses"   && houses === 2) ||
                      (label === "3 Houses"   && houses === 3) ||
                      (label === "4 Houses"   && houses === 4) ||
                      (label === "Hotel"      && houses === 5)
                        ? "font-bold text-green-700"
                        : "text-slate-600"
                    }`}
                  >
                    <span>{label as string}</span>
                    <span>${amount}</span>
                  </div>
                ))}
                <p className="text-xs text-slate-400 mt-1">
                  * Unimproved rent doubled with color monopoly
                </p>
              </div>

              <div className="border-t pt-2 space-y-1">
                <div className="flex justify-between text-slate-600">
                  <span>House / Hotel cost</span>
                  <span>${staticSpace.house_cost} each</span>
                </div>
                <div className="flex justify-between text-slate-600">
                  <span>Mortgage value</span>
                  <span>${staticSpace.mortgage_value}</span>
                </div>
                <div className="flex justify-between text-slate-600">
                  <span>Unmortgage cost</span>
                  <span>${Math.floor((staticSpace.mortgage_value ?? 0) * 1.1)}</span>
                </div>
              </div>
            </>
          )}

          {/* ── RAILROAD ─────────────────────────────────────── */}
          {staticSpace.type === "railroad" && (
            <>
              <div className="flex justify-between font-semibold border-b pb-1">
                <span>Price</span>
                <span>$200</span>
              </div>
              <div className="space-y-1">
                <p className="text-xs font-bold text-slate-500 uppercase tracking-wide">Rent</p>
                {[
                  [1, 25], [2, 50], [3, 100], [4, 200],
                ].map(([n, rent]) => (
                  <div
                    key={n}
                    className={`flex justify-between ${
                      owner && ownedRailroads === n ? "font-bold text-green-700" : "text-slate-600"
                    }`}
                  >
                    <span>{n} railroad{n > 1 ? "s" : ""} owned</span>
                    <span>${rent}</span>
                  </div>
                ))}
              </div>
              <div className="border-t pt-2 space-y-1 text-slate-600">
                <div className="flex justify-between">
                  <span>Mortgage value</span>
                  <span>$100</span>
                </div>
                <div className="flex justify-between">
                  <span>Unmortgage cost</span>
                  <span>$110</span>
                </div>
              </div>
            </>
          )}

          {/* ── UTILITY ──────────────────────────────────────── */}
          {staticSpace.type === "utility" && (
            <>
              <div className="flex justify-between font-semibold border-b pb-1">
                <span>Price</span>
                <span>$150</span>
              </div>
              <div className="space-y-1">
                <p className="text-xs font-bold text-slate-500 uppercase tracking-wide">Rent</p>
                {[
                  [1, "4× dice roll"],
                  [2, "10× dice roll"],
                ].map(([n, label]) => (
                  <div
                    key={n as number}
                    className={`flex justify-between ${
                      owner && ownedUtilities === n ? "font-bold text-green-700" : "text-slate-600"
                    }`}
                  >
                    <span>{n} utilit{n === 1 ? "y" : "ies"} owned</span>
                    <span>{label as string}</span>
                  </div>
                ))}
              </div>
              <div className="border-t pt-2 space-y-1 text-slate-600">
                <div className="flex justify-between">
                  <span>Mortgage value</span>
                  <span>$75</span>
                </div>
                <div className="flex justify-between">
                  <span>Unmortgage cost</span>
                  <span>$83</span>
                </div>
              </div>
            </>
          )}

          {/* ── TAX ──────────────────────────────────────────── */}
          {staticSpace.type === "tax" && (
            <div className="text-slate-600">
              {staticSpace.position === 4 ? (
                <p>Pay <strong>$200</strong> flat <em>or</em> <strong>10%</strong> of total assets — your choice.</p>
              ) : (
                <p>Pay <strong>$100</strong> luxury tax.</p>
              )}
            </div>
          )}

          {/* ── CHANCE / COMMUNITY CHEST ─────────────────────── */}
          {(staticSpace.type === "chance" || staticSpace.type === "community_chest") && (
            <p className="text-slate-500 italic text-center">
              Draw a {staticSpace.type === "chance" ? "Chance" : "Community Chest"} card.
            </p>
          )}

          {/* ── GO ───────────────────────────────────────────── */}
          {staticSpace.type === "go" && (
            <p className="text-slate-600">Collect <strong>$200</strong> salary each time you pass or land here.</p>
          )}

          {/* ── JAIL ─────────────────────────────────────────── */}
          {staticSpace.type === "jail" && (
            <div className="text-slate-600 space-y-1">
              <p>Just visiting — no effect.</p>
              <p className="text-xs text-slate-400">Sent here on 3rd consecutive doubles or by Go To Jail space / card.</p>
              <p className="text-xs text-slate-400">Escape: roll doubles, pay $50, or use Get Out of Jail Free card.</p>
            </div>
          )}

          {/* ── GO TO JAIL ───────────────────────────────────── */}
          {staticSpace.type === "go_to_jail" && (
            <p className="text-slate-600">Go directly to Jail. Do not pass GO. Do not collect $200.</p>
          )}

          {/* ── FREE PARKING ─────────────────────────────────── */}
          {staticSpace.type === "free_parking" && (
            <p className="text-slate-600">Nothing happens — just a free rest stop.</p>
          )}

          {/* ── Ownership status ─────────────────────────────── */}
          {(staticSpace.type === "property" || staticSpace.type === "railroad" || staticSpace.type === "utility") && (
            <div className="border-t pt-3 space-y-1.5">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wide">Current status</p>
              {owner ? (
                <>
                  <div className="flex items-center gap-2">
                    <div
                      className="w-3 h-3 rounded-full flex-shrink-0"
                      style={{ backgroundColor: TOKEN_COLORS[owner.token] ?? "#888" }}
                    />
                    <span className="font-semibold">{owner.name}</span>
                  </div>
                  {mortgaged && (
                    <div className="flex items-center gap-1 text-orange-600 font-semibold">
                      <span>⚠</span><span>Mortgaged — no rent collected</span>
                    </div>
                  )}
                  {staticSpace.type === "property" && !mortgaged && (
                    <div className="text-slate-600">
                      {houses === 0 && "No buildings"}
                      {houses > 0 && houses < 5 && `${houses} house${houses > 1 ? "s" : ""}`}
                      {houses === 5 && "🏨 Hotel"}
                    </div>
                  )}
                </>
              ) : (
                <span className="text-slate-400 italic">Unowned — available to buy</span>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
