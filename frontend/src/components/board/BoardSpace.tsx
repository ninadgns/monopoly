import React from "react";
import type { BoardSpace as BoardSpaceType } from "@/types/game";
import { COLOR_GROUP_COLORS } from "@/lib/boardData";
import type { ColorGroup } from "@/types/game";
import { useUIStore } from "@/store/uiStore";

interface Owner {
  initials: string;
  color: string;
}

interface Props {
  space: BoardSpaceType;
  owner?: Owner | null;
}

/**
 * Renders space content always in its natural upright orientation
 * (color band at top, name in middle, price at bottom).
 * The parent wrapper in Board.tsx handles rotation and sizing.
 * Player tokens are rendered separately in AnimatedTokensLayer.
 */
export function BoardSpace({ space, owner }: Props) {
  const color = space.color_group ? COLOR_GROUP_COLORS[space.color_group as ColorGroup] : null;
  const houses = space.houses ?? 0;
  const { inspectSpace } = useUIStore();

  return (
    <div
      className="w-full h-full flex flex-col bg-white border border-black relative overflow-hidden cursor-pointer hover:brightness-95 active:brightness-90"
      onClick={() => inspectSpace(space.position)}
    >
      {/* Color band with optional owner badge */}
      {color && (
        <div className="flex-shrink-0 w-full relative" style={{ height: 11, backgroundColor: color }}>
          {owner && !space.mortgaged && (
            <div
              className="absolute right-0.5 top-0.5 rounded-sm flex items-center justify-center font-bold text-white leading-none"
              style={{ backgroundColor: owner.color, fontSize: 6, padding: "1px 2px", minWidth: 10 }}
            >
              {owner.initials}
            </div>
          )}
        </div>
      )}

      {/* Owner badge for spaces without a color band (railroad, utility) */}
      {!color && owner && !space.mortgaged && (
        <div
          className="absolute top-0.5 right-0.5 rounded-sm flex items-center justify-center font-bold text-white leading-none"
          style={{ backgroundColor: owner.color, fontSize: 6, padding: "1px 2px", minWidth: 10, zIndex: 1 }}
        >
          {owner.initials}
        </div>
      )}

      {/* Space name */}
      <div className="flex-1 flex items-center justify-center px-0.5 py-0.5 overflow-hidden">
        <span
          className="text-black text-center font-semibold w-full"
          style={{ fontSize: 8, lineHeight: 1.1, wordBreak: "break-word", hyphens: "auto" } as React.CSSProperties}
        >
          {space.name}
        </span>
      </div>


      {/* Houses / hotel */}
      {houses > 0 && (
        <div className="absolute top-3 left-0 right-0 flex justify-center gap-px pointer-events-none">
          {houses === 5 ? (
            <div className="bg-red-600 rounded-sm" style={{ width: 10, height: 6 }} />
          ) : (
            Array.from({ length: houses }).map((_, i) => (
              <div key={i} className="bg-green-600 rounded-sm" style={{ width: 5, height: 6 }} />
            ))
          )}
        </div>
      )}

      {/* Mortgaged overlay */}
      {space.mortgaged && (
        <div className="absolute inset-0 bg-gray-400/60 flex items-center justify-center">
          <span className="text-white font-bold" style={{ fontSize: 9 }}>M</span>
        </div>
      )}

    </div>
  );
}
