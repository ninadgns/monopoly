import type { BoardSpace as BoardSpaceType } from "@/types/game";
import { useUIStore } from "@/store/uiStore";

interface Props {
  space: BoardSpaceType;
}

export function Corner({ space }: Props) {
  const { inspectSpace } = useUIStore();

  return (
    <div
      className="w-full h-full bg-white border border-black flex flex-col items-center justify-center relative overflow-hidden cursor-pointer hover:brightness-95"
      onClick={() => inspectSpace(space.position)}
    >
      <span
        className="text-black font-bold text-center leading-tight"
        style={{ fontSize: 9 }}
      >
        {space.name}
      </span>
    </div>
  );
}
