import React from "react";
import type { GameState, BoardSpace as BoardSpaceType } from "@/types/game";
import { BoardSpace } from "./BoardSpace";
import { Corner } from "./Corner";
import { AnimatedTokensLayer } from "./AnimatedTokensLayer";
import { BOARD_SPACES, TOKEN_COLORS } from "@/lib/boardData";

// Dimensions (px)
const CORNER = 88;   // corner cell side
const SHORT  = 56;   // narrow dimension of a regular cell
const LONG   = 88;   // long dimension  (= CORNER, so math works out for rotations)

interface Props {
  state: GameState;
}

/**
 * Merge static space definitions (names, prices, colors) with live server state
 * (owner, houses, mortgaged). Static data always wins for display fields so that
 * enum serialization quirks from the server never break the board layout.
 */
function mergeSpaces(
  staticSpaces: BoardSpaceType[],
  dynamicSpaces: BoardSpaceType[],
): BoardSpaceType[] {
  const dyn = new Map(dynamicSpaces.map((s) => [s.position, s]));
  return staticSpaces.map((s) => {
    const d = dyn.get(s.position);
    if (!d) return s;
    // Only pull mutable game state from the server; keep all display fields static.
    return {
      ...s,
      owner_id:  d.owner_id  ?? null,
      houses:    d.houses    ?? 0,
      mortgaged: d.mortgaged ?? false,
    };
  });
}

type Orientation = "bottom" | "top" | "left" | "right" | "corner";

interface GridCell {
  type: "space";
  position: number;
  orientation: Orientation;
}
interface CenterCell {
  type: "center";
  key: string;
}
type Cell = GridCell | CenterCell;

/** Build the 11×11 grid row-by-row (left→right, top→bottom). */
function buildGrid(): Cell[] {
  const cells: Cell[] = [];

  // Row 0 – top row: pos 20…30 left to right
  const topRow = [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30];
  topRow.forEach((pos) => {
    const isCorner = pos === 20 || pos === 30;
    cells.push({ type: "space", position: pos, orientation: isCorner ? "corner" : "top" });
  });

  // Rows 1–9 – middle: left col | 9 center | right col
  // Left column goes top→bottom: 19, 18, 17 … 11
  // Right column goes top→bottom: 31, 32, 33 … 39
  for (let row = 0; row < 9; row++) {
    const leftPos  = 19 - row;  // 19 → 11
    const rightPos = 31 + row;  // 31 → 39
    cells.push({ type: "space", position: leftPos,  orientation: "left"  });
    for (let col = 0; col < 9; col++) {
      cells.push({ type: "center", key: `c-${row}-${col}` });
    }
    cells.push({ type: "space", position: rightPos, orientation: "right" });
  }

  // Row 10 – bottom row: pos 10…0 left to right
  const bottomRow = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0];
  bottomRow.forEach((pos) => {
    const isCorner = pos === 10 || pos === 0;
    cells.push({ type: "space", position: pos, orientation: isCorner ? "corner" : "bottom" });
  });

  return cells;
}

const GRID_CELLS = buildGrid();

/**
 * Wrap a space's content in a cell that has the correct grid dimensions.
 *
 * Bottom / top cells  → SHORT × LONG  (56 × 88)
 * Left  / right cells → LONG  × SHORT (88 × 56) with inner 56×88 div rotated
 * Corner cells        → LONG  × LONG  (88 × 88)
 *
 * The rotate trick: a 56×88 element rotated ±90° occupies a visual 88×56 box,
 * which matches the grid cell exactly when LONG === CORNER.
 */
function SpaceCell({
  orientation,
  children,
}: {
  orientation: Orientation;
  children: React.ReactNode;
}) {
  if (orientation === "corner") {
    return (
      <div style={{ width: CORNER, height: CORNER }}>
        {children}
      </div>
    );
  }

  if (orientation === "bottom") {
    return (
      <div style={{ width: SHORT, height: LONG }}>
        {children}
      </div>
    );
  }

  if (orientation === "top") {
    return (
      <div style={{ width: SHORT, height: LONG, position: "relative", overflow: "hidden" }}>
        <div
          style={{
            width: SHORT,
            height: LONG,
            position: "absolute",
            top: "50%",
            left: "50%",
            transform: "translate(-50%, -50%) rotate(180deg)",
          }}
        >
          {children}
        </div>
      </div>
    );
  }

  // left or right — grid cell is LONG × SHORT; inner content is SHORT × LONG rotated
  const deg = orientation === "left" ? 90 : -90;
  return (
    <div style={{ width: LONG, height: SHORT, position: "relative", overflow: "hidden" }}>
      <div
        style={{
          width: SHORT,
          height: LONG,
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: `translate(-50%, -50%) rotate(${deg}deg)`,
        }}
      >
        {children}
      </div>
    </div>
  );
}

export function Board({ state }: Props) {
  const spaces = mergeSpaces(BOARD_SPACES, state.board as BoardSpaceType[]);
  const spaceMap = new Map(spaces.map((s) => [s.position, s]));

  // Map owner_id → { initials, color } for the ownership badge
  const ownerInfo = new Map(
    state.players.map((p) => [
      p.player_id,
      { initials: p.name.slice(0, 2).toUpperCase(), color: TOKEN_COLORS[p.token] ?? "#888" },
    ])
  );

  return (
    <div className="relative inline-block border-2 border-black">
      <div
        className="inline-grid bg-green-100"
        style={{
          gridTemplateColumns: `${CORNER}px repeat(9, ${SHORT}px) ${CORNER}px`,
          gridTemplateRows:    `${CORNER}px repeat(9, ${SHORT}px) ${CORNER}px`,
        }}
      >
        {GRID_CELLS.map((cell) => {
          if (cell.type === "center") {
            return <div key={cell.key} className="bg-green-100" />;
          }

          const space = spaceMap.get(cell.position);
          if (!space) return <div key={cell.position} />;

          return (
            <SpaceCell key={cell.position} orientation={cell.orientation}>
              {cell.orientation === "corner" ? (
                <Corner space={space} />
              ) : (
                <BoardSpace
                  space={space}
                  owner={space.owner_id ? (ownerInfo.get(space.owner_id) ?? null) : null}
                />
              )}
            </SpaceCell>
          );
        })}
      </div>

      {/* Animated player tokens rendered as an absolute overlay */}
      <AnimatedTokensLayer players={state.players} />
    </div>
  );
}
