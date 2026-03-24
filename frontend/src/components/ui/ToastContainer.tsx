"use client";
import { useEffect } from "react";
import { useUIStore } from "@/store/uiStore";
import type { Toast } from "@/store/uiStore";

const ICONS: Record<Toast["type"], string> = {
  success: "✓",
  error: "✕",
  warning: "⚠",
  info: "ℹ",
};

const COLORS: Record<Toast["type"], string> = {
  success: "bg-green-700 border-green-500",
  error: "bg-red-700 border-red-500",
  warning: "bg-amber-700 border-amber-500",
  info: "bg-slate-700 border-slate-500",
};

const ICON_COLORS: Record<Toast["type"], string> = {
  success: "text-green-300",
  error: "text-red-300",
  warning: "text-amber-300",
  info: "text-slate-300",
};

const AUTO_DISMISS_MS = 4000;

function ToastItem({ toast }: { toast: Toast }) {
  const { removeToast } = useUIStore();

  useEffect(() => {
    const timer = setTimeout(() => removeToast(toast.id), AUTO_DISMISS_MS);
    return () => clearTimeout(timer);
  }, [toast.id, removeToast]);

  return (
    <div
      className={`flex items-start gap-3 px-4 py-3 rounded-lg border shadow-lg text-white text-sm max-w-xs w-full
        animate-slide-in ${COLORS[toast.type]}`}
      style={{ animation: "slideIn 0.2s ease-out" }}
    >
      <span className={`font-bold text-base leading-none flex-shrink-0 mt-0.5 ${ICON_COLORS[toast.type]}`}>
        {ICONS[toast.type]}
      </span>
      <span className="flex-1 leading-snug">{toast.message}</span>
      <button
        onClick={() => removeToast(toast.id)}
        className="flex-shrink-0 opacity-60 hover:opacity-100 font-bold text-lg leading-none"
      >
        ×
      </button>
    </div>
  );
}

export function ToastContainer() {
  const { toasts } = useUIStore();

  return (
    <>
      <style>{`
        @keyframes slideIn {
          from { transform: translateX(100%); opacity: 0; }
          to   { transform: translateX(0);    opacity: 1; }
        }
      `}</style>
      <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 items-end pointer-events-none">
        {toasts.map((t) => (
          <div key={t.id} className="pointer-events-auto">
            <ToastItem toast={t} />
          </div>
        ))}
      </div>
    </>
  );
}
