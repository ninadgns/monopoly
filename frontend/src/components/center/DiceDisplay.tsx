interface Props {
  dice: [number, number];
  rolling?: boolean;
}

function Die({ value, rolling }: { value: number; rolling?: boolean }) {
  return (
    <div
      className={`w-12 h-12 bg-white rounded-lg border-2 border-gray-800 flex items-center justify-center shadow-md ${
        rolling ? "animate-bounce" : ""
      }`}
    >
      <span className="text-2xl font-bold text-black">{value || "?"}</span>
    </div>
  );
}

export function DiceDisplay({ dice, rolling }: Props) {
  return (
    <div className="flex gap-3 justify-center">
      <Die value={dice[0]} rolling={rolling} />
      <Die value={dice[1]} rolling={rolling} />
    </div>
  );
}
